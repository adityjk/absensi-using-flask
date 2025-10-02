from flask import request, jsonify, Blueprint
from .models import db, Employee, AttendanceRecord
from . import bcrypt
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity, verify_jwt_in_request
from datetime import datetime
from functools import wraps


auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register_employee():
    data = request.get_json()
    if not data or not all(k in data for k in ("employee_id_number", "full_name", "position", "password")):
        return jsonify({"msg": "Missing required fields"}), 400

    if Employee.query.filter_by(employee_id_number=data['employee_id_number']).first():
        return jsonify({"msg": "Employee ID number already exists"}), 400

    hashed_password = bcrypt.generate_password_hash(data.get('password')).decode('utf-8')
    new_employee = Employee(
        employee_id_number=data['employee_id_number'],
        full_name=data['full_name'],
        position=data['position'],
        password_hash=hashed_password
    )
    db.session.add(new_employee)
    db.session.commit()

    return jsonify({"msg": "Employee registered successfully"}), 201

@auth_bp.route('/login', methods=['POST'])
def login_employee():
    data = request.get_json()
    if not data or not all(k in data for k in ("employee_id_number", "password")):
        return jsonify({"msg": "Missing required fields"}), 400

    employee = Employee.query.filter_by(employee_id_number=data['employee_id_number']).first()
    if employee and bcrypt.check_password_hash(employee.password_hash, data['password']):
        additional_claims = {"role": getattr(employee, "role", None)}
        access_token = create_access_token(
            identity=str(employee.id),
            additional_claims=additional_claims
        )
        return jsonify(access_token=access_token), 200
    else:
        return jsonify({"msg": "Invalid employee ID number or password"}), 401


attendance_bp = Blueprint('attendance_bp', __name__)

@attendance_bp.route('/clock-in', methods=['POST'])
@jwt_required()
def clock_in():
    current_employee_id = get_jwt_identity()
    today = datetime.utcnow().date()
    existing_record = AttendanceRecord.query.filter(
        AttendanceRecord.employee_id == current_employee_id,
        db.func.date(AttendanceRecord.clock_in_time) == today
    ).first()
    
    if existing_record:
        return jsonify({"msg": "Anda sudah melakukan absen masuk hari ini"}), 400
    
    data = request.get_json()
    latitude = data.get('latitude')
    longitude = data.get('longitude')
    
    new_record = AttendanceRecord(
        employee_id=current_employee_id,
        clock_in_time=datetime.utcnow(),
        clock_in_latitude=latitude,
        clock_in_longitude=longitude,
        status='Hadir'
    )
    db.session.add(new_record)
    db.session.commit()
    
    return jsonify({"msg": f"Absen masuk berhasil pada {new_record.clock_in_time.strftime('%Y-%m-%d %H:%M:%S')} UTC"}), 201

@attendance_bp.route('/clock-out', methods=['PUT'])
@jwt_required()
def clock_out():
    current_employee_id = get_jwt_identity()
    today = datetime.utcnow().date()
    record_to_update = AttendanceRecord.query.filter(
        AttendanceRecord.employee_id == current_employee_id,
        db.func.date(AttendanceRecord.clock_in_time) == today,
        AttendanceRecord.clock_out_time == None
    ).first()
    
    if not record_to_update:
        return jsonify({"msg": "Tidak ditemukan catatan check-in yang valid untuk hari ini"}), 404
    
    data = request.get_json()
    latitude = data.get('latitude')
    longitude = data.get('longitude')
    
    record_to_update.clock_out_time = datetime.utcnow()
    
    db.session.commit()
    return jsonify({"msg": f"Absen pulang berhasil pada {record_to_update.clock_out_time.strftime('%Y-%m-%d %H:%M:%S')} UTC"}), 200

@attendance_bp.route('/history', methods=['GET'])
@jwt_required()
def get_history():
    current_employee_id = get_jwt_identity()
    records = AttendanceRecord.query.filter_by(employee_id=current_employee_id).order_by(AttendanceRecord.clock_in_time.desc()).all()
    
    history = []
    for record in records:
        history.append({
            "id": record.id,
            "employee_id": record.employee_id,
            "clock_in_time": record.clock_in_time.strftime('%Y-%m-%d %H:%M:%S') if record.clock_in_time else None,
            "clock_out_time": record.clock_out_time.strftime('%Y-%m-%d %H:%M:%S') if record.clock_out_time else None,
            "status": record.status,
            "clock_in_latitude": record.clock_in_latitude,
            "clock_in_longitude": record.clock_in_longitude,
        })
    
    return jsonify(history), 200