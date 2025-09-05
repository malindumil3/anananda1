from flask import Blueprint, jsonify, request
from src.models.student import Student, AttendanceRecord, db
from src.services.sms_service import sms_service
import qrcode
import io
import base64
from datetime import datetime

student_bp = Blueprint('student', __name__)

@student_bp.route('/students', methods=['GET'])
def get_students():
    """Get all students"""
    students = Student.query.all()
    return jsonify([student.to_dict() for student in students])

@student_bp.route('/students', methods=['POST'])
def create_student():
    """Create a new student"""
    try:
        data = request.json
        
        # Generate unique student ID
        student_id = Student.generate_student_id()
        
        # Create QR code data (using student_id)
        qr_code_data = student_id
        
        student = Student(
            student_id=student_id,
            first_name=data['first_name'],
            last_name=data['last_name'],
            grade=data['grade'],
            phone_number=data['phone_number'],
            qr_code_data=qr_code_data
        )
        
        db.session.add(student)
        db.session.commit()
        
        return jsonify(student.to_dict()), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@student_bp.route('/students/<string:student_id>', methods=['GET'])
def get_student(student_id):
    """Get a specific student"""
    student = Student.query.get_or_404(student_id)
    return jsonify(student.to_dict())

@student_bp.route('/students/<string:student_id>', methods=['PUT'])
def update_student(student_id):
    """Update a student's information"""
    try:
        student = Student.query.get_or_404(student_id)
        data = request.json
        
        student.first_name = data.get('first_name', student.first_name)
        student.last_name = data.get('last_name', student.last_name)
        student.grade = data.get('grade', student.grade)
        student.phone_number = data.get('phone_number', student.phone_number)
        
        db.session.commit()
        return jsonify(student.to_dict())
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@student_bp.route('/students/<string:student_id>', methods=['DELETE'])
def delete_student(student_id):
    """Delete a student"""
    student = Student.query.get_or_404(student_id)
    db.session.delete(student)
    db.session.commit()
    return '', 204

@student_bp.route('/students/<string:student_id>/qr-code', methods=['GET'])
def get_student_qr_code(student_id):
    """Generate and return QR code for a student"""
    student = Student.query.get_or_404(student_id)
    
    # Generate QR code
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(student.qr_code_data)
    qr.make(fit=True)
    
    # Create QR code image
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Convert to base64 for JSON response
    buffer = io.BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    qr_code_base64 = base64.b64encode(buffer.getvalue()).decode()
    
    return jsonify({
        'student_id': student_id,
        'qr_code_data': student.qr_code_data,
        'qr_code_image': f'data:image/png;base64,{qr_code_base64}'
    })

@student_bp.route('/attendance/mark', methods=['POST'])
def mark_attendance():
    """Mark attendance by scanning QR code"""
    try:
        data = request.json
        qr_code_data = data.get('qr_code_data')
        
        if not qr_code_data:
            return jsonify({'error': 'QR code data is required'}), 400
        
        # Find student by QR code data
        student = Student.query.filter_by(qr_code_data=qr_code_data).first()
        if not student:
            return jsonify({'error': 'Student not found'}), 404
        
        # Create attendance record
        attendance_timestamp = datetime.utcnow()
        attendance_record = AttendanceRecord(
            student_id=student.student_id,
            timestamp=attendance_timestamp,
            status='Present'
        )
        
        db.session.add(attendance_record)
        db.session.commit()
        
        # Send SMS notification
        sms_result = sms_service.send_attendance_notification(
            student_name=f"{student.first_name} {student.last_name}",
            phone_number=student.phone_number,
            student_id=student.student_id,
            timestamp=attendance_timestamp
        )
        
        return jsonify({
            'message': 'Attendance marked successfully',
            'student': student.to_dict(),
            'attendance_record': attendance_record.to_dict(),
            'sms_notification': sms_result
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@student_bp.route('/attendance', methods=['GET'])
def get_attendance_records():
    """Get all attendance records"""
    records = AttendanceRecord.query.order_by(AttendanceRecord.timestamp.desc()).all()
    return jsonify([record.to_dict() for record in records])

@student_bp.route('/students/<string:student_id>/attendance', methods=['GET'])
def get_student_attendance(student_id):
    """Get attendance records for a specific student"""
    student = Student.query.get_or_404(student_id)
    records = AttendanceRecord.query.filter_by(student_id=student_id).order_by(AttendanceRecord.timestamp.desc()).all()
    return jsonify({
        'student': student.to_dict(),
        'attendance_records': [record.to_dict() for record in records]
    })



@student_bp.route('/sms/status', methods=['GET'])
def get_sms_status():
    """Get SMS service status and configuration"""
    status = sms_service.get_service_status()
    return jsonify(status)

@student_bp.route('/sms/test', methods=['POST'])
def test_sms():
    """Test SMS sending functionality"""
    try:
        data = request.json
        phone_number = data.get('phone_number')
        student_name = data.get('student_name', 'Test Student')
        student_id = data.get('student_id', 'TEST123')
        
        if not phone_number:
            return jsonify({'error': 'Phone number is required'}), 400
        
        if not sms_service.validate_phone_number(phone_number):
            return jsonify({'error': 'Invalid phone number format'}), 400
        
        # Send test SMS
        result = sms_service.send_attendance_notification(
            student_name=student_name,
            phone_number=phone_number,
            student_id=student_id
        )
        
        return jsonify({
            'message': 'Test SMS sent',
            'result': result
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 400

