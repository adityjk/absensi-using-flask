from flask import request, jsonify, Blueprint
from .models import db, Employee
from . import bcrypt
from flask_jwt_extended import create_access_token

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
    if not employee or not bcrypt.check_password_hash(employee.password_hash, data.get('password')):
        return jsonify({"msg": "Invalid credentials"}), 401

    access_token = create_access_token(identity=employee.id)
    return jsonify(access_token=access_token), 200