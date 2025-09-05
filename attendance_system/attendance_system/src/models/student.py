from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import uuid

db = SQLAlchemy()

class Student(db.Model):
    student_id = db.Column(db.String(20), primary_key=True)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    grade = db.Column(db.String(10), nullable=False)
    phone_number = db.Column(db.String(20), unique=True, nullable=False)
    qr_code_data = db.Column(db.Text, unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship with attendance records
    attendance_records = db.relationship('AttendanceRecord', backref='student', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Student {self.student_id}: {self.first_name} {self.last_name}>'

    def to_dict(self):
        return {
            'student_id': self.student_id,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'grade': self.grade,
            'phone_number': self.phone_number,
            'qr_code_data': self.qr_code_data,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

    @staticmethod
    def generate_student_id():
        """Generate a unique student ID"""
        return f"STU{str(uuid.uuid4().hex[:8]).upper()}"


class AttendanceRecord(db.Model):
    record_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    student_id = db.Column(db.String(20), db.ForeignKey('student.student_id'), nullable=False)
    timestamp = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    status = db.Column(db.String(20), nullable=False, default='Present')

    def __repr__(self):
        return f'<AttendanceRecord {self.record_id}: {self.student_id} at {self.timestamp}>'

    def to_dict(self):
        return {
            'record_id': self.record_id,
            'student_id': self.student_id,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'status': self.status
        }

