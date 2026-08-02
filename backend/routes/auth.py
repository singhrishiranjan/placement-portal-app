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


def _get_profile_login_state(user):
    if user.role == 'student':
        profile = StudentProfile.query.filter_by(user_id=user.id).first()
        if not profile:
            return False, "Your profile is not ready for login yet.", 403, None, None

        if profile.status == 'blacklisted':
            return False, "Your account is blocked. Please contact the admin for assistance.", 403, profile.status, profile.admin_remarks

        if profile.status == 'pending':
            return True, "Your profile is under review. You cannot access the portal yet.", 200, profile.status, profile.admin_remarks

        if profile.status == 'revision_requested':
            return True, "Your profile requires revision. Please review the feedback and update your profile.", 200, profile.status, profile.admin_remarks

        if profile.status == 'verified':
            return True, None, 200, profile.status, profile.admin_remarks

    elif user.role == 'company':
        profile = CompanyProfile.query.filter_by(user_id=user.id).first()
        if not profile:
            return False, "Your profile is not ready for login yet.", 403, None, None

        if profile.status == 'blacklisted':
            return False, "Your account is blocked. Please contact the admin for assistance.", 403, profile.status, profile.admin_remarks

        if profile.status == 'pending':
            return True, "Your profile is under review. You cannot access the portal yet.", 200, profile.status, profile.admin_remarks

        if profile.status == 'revision_requested':
            return True, "Your profile requires revision. Please review the feedback and update your profile.", 200, profile.status, profile.admin_remarks

        if profile.status == 'approved':
            return True, None, 200, profile.status, profile.admin_remarks

    return True, None, 200, None, None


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

    can_login, access_message, status_code, profile_status, admin_remarks = _get_profile_login_state(user)
    if not can_login:
        return jsonify({"message": access_message}), status_code or 403

    access_token = create_access_token(
        identity=str(user.id),
        additional_claims={"role": user.role}
    )
    response_payload = {
        "message": "Login successful",
        "role": user.role,
        "profile_status": profile_status,
        "admin_remarks": admin_remarks,
    }
    if access_message:
        response_payload["message"] = access_message
        response_payload["access"] = "restricted"

    response = jsonify(response_payload)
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


