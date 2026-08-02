from functools import wraps
import re
from flask import Blueprint, jsonify, request
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token, set_access_cookies, unset_jwt_cookies, jwt_required, get_jwt_identity, get_jwt
from models.models import db, User, StudentProfile, CompanyProfile

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')


def _normalize_reminder_time(value):
    if not value:
        return None

    if not isinstance(value, str):
        value = str(value)

    value = value.strip()
    if not re.fullmatch(r"\d{1,2}:\d{2}", value):
        return None

    hour_str, minute_str = value.split(':')
    hour = int(hour_str)
    minute = int(minute_str)
    if hour < 0 or hour > 23 or minute < 0 or minute > 59:
        return None

    return f"{hour:02d}:{minute:02d}"


def roles_required(*roles):
    def decorator(fn):
        @wraps(fn)
        @jwt_required()
        def wrapper(*args, **kwargs):
            claims = get_jwt()
            if claims.get("role") not in roles:
                return jsonify({"message": "Forbidden. Insufficient permissions."}), 403
            return fn(*args, **kwargs)
        return wrapper
    return decorator



@auth_bp.route('/student/register', methods=['POST'])
def register_student():
    data = request.get_json() or {}
    
    username = data.get('username')
    password = data.get('password')
    full_name = data.get('full_name')
    enrollment_no = str(data.get('enrollment_no', '')).strip()

    if not username or not password or not full_name or not enrollment_no:
        return jsonify({"message": "Missing required fields (username, password, full_name, enrollment_no)"}), 400
    if not enrollment_no.isdigit() or len(enrollment_no) != 6:
        return jsonify({"message": "Enrollment number must be a six digit number."}), 400
    if not full_name.strip():
        return jsonify({"message": "Full name cannot be empty."}), 400
    if User.query.filter_by(username=username).first():
        return jsonify({"message": "Username already exists"}), 400

    if StudentProfile.query.filter_by(enrollment_no=enrollment_no).first():
        return jsonify({"message": "Enrollment number already exists"}), 400

    try:
        hashed_password = generate_password_hash(password)
        new_user = User(username=username, password_hash=hashed_password, role='student') # type: ignore
        db.session.add(new_user)
        db.session.flush()

        student_profile = StudentProfile()
        student_profile.user_id = new_user.id
        student_profile.enrollment_no = enrollment_no
        student_profile.full_name = full_name
        db.session.add(student_profile)
        
        db.session.commit()
        return jsonify({"message": "Student registered successfully!"}), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "An error occurred during registration", "error": str(e)}), 500



@auth_bp.route('/company/register', methods=['POST'])
def register_company():
    data = request.get_json()
    
    username = data.get('username')
    password = data.get('password')
    company_name = data.get('company_name')

    if not username or not password or not company_name:
        return jsonify({"message": "Missing required fields (username, password, company_name)"}), 400
    if not company_name.strip():
        return jsonify({"message": "Company name cannot be empty."}), 400
    if User.query.filter_by(username=username).first():
        return jsonify({"message": "Username already exists"}), 400

    try:
        hashed_password = generate_password_hash(password)
        new_user = User(username=username, password_hash=hashed_password, role='company') # type: ignore
        db.session.add(new_user)
        db.session.flush()

        company_profile = CompanyProfile(user_id=new_user.id, company_name=company_name) # type: ignore
        db.session.add(company_profile)
        
        db.session.commit()
        return jsonify({"message": "Company registered successfully! Please wait for admin approval."}), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "An error occurred during registration", "error": str(e)}), 500  

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({"message": "Missing username or password"}), 400

    user = User.query.filter_by(username=username).first()
    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({"message": "Invalid username or password"}), 401
        
    if not user.is_active:
        return jsonify({"message": "Account is deactivated. Please contact the admin."}), 403

    access_token = create_access_token(
        identity=str(user.id),
        additional_claims={"role": user.role}
    )
    response = jsonify({
        "message": "Login successful",
        "role": user.role
    })
    set_access_cookies(response, access_token)

    return response, 200

@auth_bp.route('/logout', methods=['POST'])
def logout():
    response = jsonify({"message": "Logout successful"})
    unset_jwt_cookies(response)
    return response, 200

@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    current_user_id = get_jwt_identity()
    claims = get_jwt()
    
    return jsonify({
        "user_id": current_user_id,
        "role": claims.get("role")
    }), 200


@auth_bp.route('/reminder-preferences', methods=['GET', 'PUT'])
@jwt_required()
def reminder_preferences():
    current_user_id = int(get_jwt_identity())
    user = User.query.get(current_user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404

    if request.method == 'GET':
        return jsonify({
            "reminder_enabled": bool(user.reminder_enabled),
            "reminder_time": user.reminder_time or '09:00',
        }), 200

    data = request.get_json() or {}
    if 'reminder_enabled' in data:
        user.reminder_enabled = bool(data.get('reminder_enabled'))

    if 'reminder_time' in data:
        normalized_time = _normalize_reminder_time(data.get('reminder_time'))
        if normalized_time is None and data.get('reminder_time') not in (None, ''):
            return jsonify({"error": "Reminder time must be in HH:MM format"}), 400
        user.reminder_time = normalized_time or '09:00'

    db.session.commit()
    return jsonify({
        "message": "Reminder preferences updated",
        "reminder_enabled": bool(user.reminder_enabled),
        "reminder_time": user.reminder_time or '09:00',
    }), 200

