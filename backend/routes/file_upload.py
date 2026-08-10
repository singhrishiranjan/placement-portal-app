import os
import uuid
from flask import Blueprint, request, jsonify, send_from_directory, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from cache import clear_admin_list_caches
from models.models import db, StudentProfile
from services.parser import detect_file_type, extract_text
from routes.auth import roles_required



file_bp = Blueprint('file', __name__, url_prefix='/api/files')

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), '../uploads')
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

ALLOWED_EXTENSIONS = {'pdf', 'docx'}

@file_bp.route('/resume/upload', methods=['POST'])
@roles_required('student')
def upload_resume():
    student_user_id = int(get_jwt_identity())
    student = StudentProfile.query.filter_by(user_id=student_user_id).first()

    if student is None:
        return jsonify({"message": "Student profile not found"}), 404

    if 'file' not in request.files:
        return jsonify({"message": "No file part"}), 400
    
    file = request.files['file']
    if not file or not file.filename:
        return jsonify({"message": "No file selected"}), 400

    temp_filename = f"{uuid.uuid4()}.upload"
    temp_path = os.path.join(UPLOAD_FOLDER, temp_filename)
    final_path = None
    file.save(temp_path)

    try:
        detected_file_type = detect_file_type(temp_path)

        if detected_file_type not in ALLOWED_EXTENSIONS:
            os.remove(temp_path)
            return jsonify({"message": "Unsupported format. Only PDF and DOCX allowed."}), 400

        normalized_text = extract_text(temp_path, detected_file_type)

        filename = f"{student.id}_resume.{detected_file_type}"
        final_path = os.path.join(UPLOAD_FOLDER, filename)
        existing_filename = student.resume_file_path

        os.replace(temp_path, final_path)

        student.resume_file_path = filename
        student.resume_summary = None
        
        db.session.commit()
        clear_admin_list_caches()

        celery_app = current_app.extensions.get('celery')
        if celery_app is not None:
            celery_app.send_task(
                'services.tasks.generate_resume_summary',
                args=[student.id, normalized_text, filename],
            )

        if existing_filename and existing_filename != filename:
            existing_path = os.path.join(UPLOAD_FOLDER, existing_filename)
            if os.path.exists(existing_path):
                os.remove(existing_path)

        return jsonify({
            "message": "Resume uploaded successfully. Summary generation is in progress.",
            "resume_summary": None,
        }), 200
        
    except Exception as e:
        db.session.rollback()
        if os.path.exists(temp_path):
            os.remove(temp_path)
        if final_path and os.path.exists(final_path):
            os.remove(final_path)
        return jsonify({"message": "Failed to parse resume", "error": str(e)}), 500

@file_bp.route('/resume/download/<int:student_id>', methods=['GET'])
@jwt_required()
def download_resume(student_id):
    student = StudentProfile.query.get_or_404(student_id)
    if not student.resume_file_path:
        return jsonify({"message": "No resume found"}), 404
        
    return send_from_directory(UPLOAD_FOLDER, student.resume_file_path)