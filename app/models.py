from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Employee(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employee_id_number = db.Column(db.String(50), unique=True, nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    position = db.Column(db.String(120))
    password_hash = db.Column(db.String(120))
    is_active = db.Column(db.Boolean, default=True)
    attendance_record = db.relationship('AttendanceRecord', backref='employee', lazy=True)
    role = db.Column(db.String(50), nullable=False, server_default='employee')
    
class AttendanceRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.id'), nullable=False)
    clock_in_time = db.Column(db.DateTime, nullable=False)
    clock_in_latitude = db.Column(db.Float)
    clock_in_longitude = db.Column(db.Float)
    clock_in_image_url = db.Column(db.String(220))
    clock_out_time = db.Column(db.DateTime)
    status = db.Column(db.String(50), nullable=False, default='hadir')