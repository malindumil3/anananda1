// Global variables
let students = [];
let attendanceRecords = [];

// API base URL
const API_BASE_URL = '/api';

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    loadStudents();
    loadAttendanceRecords().then(updateDashboard);
    
    // Set up form submission
    document.getElementById('add-student-form').addEventListener('submit', handleAddStudent);
});

// Navigation functions
function showSection(sectionName) {
    // Hide all sections
    document.querySelectorAll('.section').forEach(section => {
        section.classList.add('hidden');
    });
    
    // Show selected section
    document.getElementById(sectionName).classList.remove('hidden');
    
    // Update data when switching sections
    if (sectionName === 'dashboard') {
        updateDashboard();
    } else if (sectionName === 'students') {
        loadStudents();
    } else if (sectionName === 'attendance') {
        loadAttendanceRecords();
    }
}

// Modal functions
function showAddStudentModal() {
    document.getElementById('add-student-modal').classList.add('show');
}

function hideAddStudentModal() {
    document.getElementById('add-student-modal').classList.remove('show');
    document.getElementById('add-student-form').reset();
}

function showQRModal(studentId) {
    const modal = document.getElementById('qr-modal');
    const content = document.getElementById('qr-content');
    
    // Show loading
    content.innerHTML = '<div class="text-center"><i class="fas fa-spinner fa-spin text-4xl text-blue-500 mb-4"></i><p>Generating QR Code...</p></div>';
    modal.classList.add('show');
    
    // Fetch QR code
    fetch(`${API_BASE_URL}/students/${studentId}/qr-code`)
        .then(response => response.json())
        .then(data => {
            content.innerHTML = `
                <div class="text-center">
                    <h4 class="font-semibold text-lg mb-4">${studentId}</h4>
                    <img src="${data.qr_code_image}" alt="QR Code" class="mx-auto mb-4 border rounded">
                    <p class="text-sm text-gray-600">QR Code Data: ${data.qr_code_data}</p>
                    <button onclick="downloadQRCode('${data.qr_code_image}', '${studentId}')" 
                            class="btn-primary text-white px-4 py-2 rounded-lg mt-4">
                        <i class="fas fa-download mr-2"></i>Download
                    </button>
                </div>
            `;
        })
        .catch(error => {
            content.innerHTML = `<div class="text-center text-red-500"><i class="fas fa-exclamation-triangle text-4xl mb-4"></i><p>Error loading QR code</p></div>`;
            console.error('Error:', error);
        });
}

function hideQRModal() {
    document.getElementById('qr-modal').classList.remove('show');
}

// Student management functions
async function loadStudents() {
    try {
        const response = await fetch(`${API_BASE_URL}/students`);
        students = await response.json();
        renderStudentsTable();
    } catch (error) {
        console.error('Error loading students:', error);
        showNotification('Error loading students', 'error');
    }
}

function renderStudentsTable() {
    const tbody = document.getElementById('students-table');
    
    if (students.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5" class="text-center py-8 text-gray-500">No students found</td></tr>';
        return;
    }
    
    tbody.innerHTML = students.map(student => `
        <tr class="hover:bg-gray-50">
            <td class="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">${student.student_id}</td>
            <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">${student.first_name} ${student.last_name}</td>
            <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">${student.grade}</td>
            <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">${student.phone_number}</td>
            <td class="px-6 py-4 whitespace-nowrap text-sm font-medium">
                <button onclick="showQRModal('${student.student_id}')" 
                        class="text-blue-600 hover:text-blue-900 mr-3">
                    <i class="fas fa-qrcode"></i> QR Code
                </button>
                <button onclick="deleteStudent('${student.student_id}')" 
                        class="text-red-600 hover:text-red-900">
                    <i class="fas fa-trash"></i> Delete
                </button>
            </td>
        </tr>
    `).join('');
}

async function handleAddStudent(event) {
    event.preventDefault();
    
    const formData = new FormData(event.target);
    const studentData = {
        first_name: formData.get('first_name'),
        last_name: formData.get('last_name'),
        grade: formData.get('grade'),
        phone_number: formData.get('phone_number')
    };
    
    try {
        const response = await fetch(`${API_BASE_URL}/students`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(studentData)
        });
        
        if (response.ok) {
            hideAddStudentModal();
            loadStudents();
            updateDashboard();
            showNotification('Student added successfully!', 'success');
        } else {
            const error = await response.json();
            showNotification(`Error: ${error.error}`, 'error');
        }
    } catch (error) {
        console.error('Error adding student:', error);
        showNotification('Error adding student', 'error');
    }
}

async function deleteStudent(studentId) {
    if (!confirm('Are you sure you want to delete this student?')) {
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/students/${studentId}`, {
            method: 'DELETE'
        });
        
        if (response.ok) {
            loadStudents();
            updateDashboard();
            showNotification('Student deleted successfully!', 'success');
        } else {
            showNotification('Error deleting student', 'error');
        }
    } catch (error) {
        console.error('Error deleting student:', error);
        showNotification('Error deleting student', 'error');
    }
}

// Attendance functions
async function loadAttendanceRecords() {
    try {
        const response = await fetch(`${API_BASE_URL}/attendance`);
        attendanceRecords = await response.json();
        renderAttendanceTable();
    } catch (error) {
        console.error('Error loading attendance records:', error);
        showNotification('Error loading attendance records', 'error');
    }
}

function renderAttendanceTable() {
    const tbody = document.getElementById('attendance-table');
    
    if (attendanceRecords.length === 0) {
        tbody.innerHTML = '<tr><td colspan="4" class="text-center py-8 text-gray-500">No attendance records found</td></tr>';
        return;
    }
    
    tbody.innerHTML = attendanceRecords.map(record => {
        const student = students.find(s => s.student_id === record.student_id);
        const studentName = student ? `${student.first_name} ${student.last_name}` : 'Unknown';
        const timestamp = new Date(record.timestamp).toLocaleString();
        
        return `
            <tr class="hover:bg-gray-50">
                <td class="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">${record.student_id}</td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">${studentName}</td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">${timestamp}</td>
                <td class="px-6 py-4 whitespace-nowrap">
                    <span class="px-2 inline-flex text-xs leading-5 font-semibold rounded-full bg-green-100 text-green-800">
                        ${record.status}
                    </span>
                </td>
            </tr>
        `;
    }).join('');
}

// QR Code scanning functions
async function processQRCode() {
    const qrInput = document.getElementById('manual-qr-input');
    const qrData = qrInput.value.trim();
    
    if (!qrData) {
        showNotification('Please enter QR code data', 'error');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/attendance/mark`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ qr_code_data: qrData })
        });
        
        const result = await response.json();
        
        if (response.ok) {
            displayScanResult(result);
            loadAttendanceRecords();
            updateDashboard();
            qrInput.value = '';
            showNotification('Attendance marked successfully!', 'success');
        } else {
            document.getElementById('scan-result').innerHTML = `
                <div class="text-center text-red-500">
                    <i class="fas fa-exclamation-triangle text-4xl mb-4"></i>
                    <p class="font-semibold">Error</p>
                    <p class="text-sm">${result.error}</p>
                </div>
            `;
        }
    } catch (error) {
        console.error('Error processing QR code:', error);
        showNotification('Error processing QR code', 'error');
    }
}

function displayScanResult(result) {
    const scanResultDiv = document.getElementById('scan-result');
    const student = result.student;
    const record = result.attendance_record;
    
    scanResultDiv.innerHTML = `
        <div class="text-center">
            <div class="mb-4">
                <i class="fas fa-check-circle text-6xl text-green-500 mb-4"></i>
                <h3 class="text-xl font-bold text-gray-800">Attendance Marked!</h3>
            </div>
            
            <div class="bg-white rounded-lg p-4 shadow-sm">
                <div class="grid grid-cols-2 gap-4 text-left">
                    <div>
                        <p class="text-sm font-medium text-gray-500">Student ID</p>
                        <p class="text-lg font-semibold text-gray-900">${student.student_id}</p>
                    </div>
                    <div>
                        <p class="text-sm font-medium text-gray-500">Name</p>
                        <p class="text-lg font-semibold text-gray-900">${student.first_name} ${student.last_name}</p>
                    </div>
                    <div>
                        <p class="text-sm font-medium text-gray-500">Grade</p>
                        <p class="text-lg font-semibold text-gray-900">${student.grade}</p>
                    </div>
                    <div>
                        <p class="text-sm font-medium text-gray-500">Time</p>
                        <p class="text-lg font-semibold text-gray-900">${new Date(record.timestamp).toLocaleTimeString()}</p>
                    </div>
                </div>
            </div>
            
            <div class="mt-4 p-3 bg-blue-50 rounded-lg">
                <p class="text-sm text-blue-700">
                    <i class="fas fa-sms mr-2"></i>SMS notification sent to ${student.phone_number}
                </p>
            </div>
        </div>
    `;
}

// Dashboard functions
function updateDashboard() {
    // Update total students
    document.getElementById('total-students').textContent = students.length;
    
    // Update present today (records from today)
    const today = new Date().toDateString();
    const todayRecords = attendanceRecords.filter(record => 
        new Date(record.timestamp).toDateString() === today
    );
    document.getElementById('present-today').textContent = todayRecords.length;
    
    // Update total scans
    document.getElementById('total-scans').textContent = attendanceRecords.length;
    
    // Update recent attendance
    renderRecentAttendance();
}

function renderRecentAttendance() {
    const recentDiv = document.getElementById('recent-attendance');
    const recentRecords = attendanceRecords.slice(0, 5); // Show last 5 records
    
    if (recentRecords.length === 0) {
        recentDiv.innerHTML = '<p class="text-gray-500 text-center py-4">No recent attendance records</p>';
        return;
    }
    
    recentDiv.innerHTML = recentRecords.map(record => {
        const student = students.find(s => s.student_id === record.student_id);
        const studentName = student ? `${student.first_name} ${student.last_name}` : 'Unknown';
        const timestamp = new Date(record.timestamp).toLocaleString();
        
        return `
            <div class="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <div class="flex items-center">
                    <div class="w-10 h-10 bg-green-100 rounded-full flex items-center justify-center mr-3">
                        <i class="fas fa-check text-green-600"></i>
                    </div>
                    <div>
                        <p class="font-medium text-gray-900">${studentName}</p>
                        <p class="text-sm text-gray-500">${record.student_id}</p>
                    </div>
                </div>
                <div class="text-right">
                    <p class="text-sm font-medium text-gray-900">${record.status}</p>
                    <p class="text-xs text-gray-500">${timestamp}</p>
                </div>
            </div>
        `;
    }).join('');
}

// Utility functions
function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `fixed top-4 right-4 z-50 p-4 rounded-lg shadow-lg transition-all duration-300 ${
        type === 'success' ? 'bg-green-500 text-white' :
        type === 'error' ? 'bg-red-500 text-white' :
        'bg-blue-500 text-white'
    }`;
    notification.innerHTML = `
        <div class="flex items-center">
            <i class="fas ${
                type === 'success' ? 'fa-check-circle' :
                type === 'error' ? 'fa-exclamation-circle' :
                'fa-info-circle'
            } mr-2"></i>
            <span>${message}</span>
        </div>
    `;
    
    document.body.appendChild(notification);
    
    // Remove notification after 3 seconds
    setTimeout(() => {
        notification.remove();
    }, 3000);
}

function downloadQRCode(dataUrl, studentId) {
    const link = document.createElement('a');
    link.download = `${studentId}_qr_code.png`;
    link.href = dataUrl;
    link.click();
}

