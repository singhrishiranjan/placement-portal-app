from celery.result import AsyncResult
from flask import Blueprint, jsonify, request, send_from_directory, current_app
from routes.auth import roles_required
from cache import clear_admin_list_caches
from models.models import db, PlacementDrive, Application, ApplicationHistory, StudentProfile, CompanyProfile, User
from flask_jwt_extended import jwt_required, get_jwt_identity


def _student_export_directory():
    import os

    return os.path.join(os.path.dirname(os.path.dirname(__file__)), 'uploads', 'exports')


def _get_celery_app():
    return current_app.extensions.get('celery')

# Prefix all routes here with /api/student
student_bp = Blueprint('student', __name__, url_prefix='/api/student')

# to show recent drives to student
@student_bp.route('/drives', methods=['GET'])
@roles_required('student')
def get_drives():
    try:
        student_user_id = get_jwt_identity()
        student = StudentProfile.query.filter_by(user_id=student_user_id).first()
        if not student:
            return jsonify({'error': 'Student profile not found'}), 404

        query = PlacementDrive.query.filter(PlacementDrive.status != 'pending')

        job_title = request.args.get('job_title')
        if job_title:
            query = query.filter(PlacementDrive.job_title.ilike(f"%{job_title}%"))

        company_name = request.args.get('company_name')
        if company_name:
            matching_company_ids = db.session.query(CompanyProfile.id).filter(
                CompanyProfile.company_name.ilike(f"%{company_name}%")
            )
            query = query.filter(PlacementDrive.company_id.in_(matching_company_ids))

        count = request.args.get('count', type=int)

        query = query.order_by(PlacementDrive.id.desc())
        if count is not None:
            if count <= 0:
                return jsonify({'message': 'Invalid count provided.'}), 400
            query = query.limit(count)

        drives = query.all()

        return jsonify([{
            'drive_id': drive.id,
            'company_id': drive.company_id,
            'company_name': drive.company.company_name,
            'email': drive.company.user.email,
            'job_title': drive.job_title,
            'job_description': drive.job_description,
            'eligibility_criteria': drive.eligibility_criteria,
            'application_deadline': drive.application_deadline.isoformat(),
            'status': drive.status
        } for drive in drives]), 200
    except Exception as e:
        return jsonify({'message': f'Failed to fetch drives: {str(e)}'}), 500  


@student_bp.route('/organisations', methods=['GET'])
@roles_required('student')
def get_organisations():
    try:
        student_user_id = get_jwt_identity()
        student = StudentProfile.query.filter_by(user_id=student_user_id).first()
        if not student:
            return jsonify({'message': 'Student profile not found'}), 404

        count = request.args.get('count', type=int)
        company_name = request.args.get('company_name')

        query = CompanyProfile.query.filter_by(status='approved')
        if company_name:
            query = query.filter(CompanyProfile.company_name.ilike(f"%{company_name}%"))

        query = query.order_by(CompanyProfile.id.desc())
        if count is not None:
            if count <= 0:
                return jsonify({'message': 'Invalid count provided.'}), 400
            query = query.limit(count)

        organisations = query.all()

        return jsonify([
            {
                'company_id': organisation.id,
                'user_id': organisation.user_id,
                'company_name': organisation.company_name,
                'email': organisation.user.email,
                'hr_contact': organisation.hr_contact,
                'website': organisation.website,
                'status': organisation.status,
                'ongoing_drives_count': PlacementDrive.query.filter_by(company_id=organisation.id, status='ongoing').count(),
            }
            for organisation in organisations
        ]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@student_bp.route('/organisations/<int:company_id>', methods=['GET'])
@roles_required('student')
def get_organisation_details(company_id):
    try:
        student_user_id = get_jwt_identity()
        student = StudentProfile.query.filter_by(user_id=student_user_id).first()
        if not student:
            return jsonify({'message': 'Student profile not found'}), 404

        organisation = CompanyProfile.query.filter_by(id=company_id, status='approved').first()
        if not organisation:
            return jsonify({'message': 'Organisation not found'}), 404

        ongoing_drives = PlacementDrive.query.filter_by(company_id=organisation.id, status='ongoing').order_by(PlacementDrive.id.desc()).all()

        return jsonify({
            'company_id': organisation.id,
            'user_id': organisation.user_id,
            'company_name': organisation.company_name,
            'email': organisation.user.email,
            'hr_contact': organisation.hr_contact,
            'website': organisation.website,
            'status': organisation.status,
            'ongoing_drives': [{
                'drive_id': drive.id,
                'job_title': drive.job_title,
                'job_description': drive.job_description,
                'eligibility_criteria': drive.eligibility_criteria,
                'application_deadline': drive.application_deadline.isoformat(),
                'status': drive.status,
            } for drive in ongoing_drives]
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@student_bp.route('/applications', methods=['GET'])
@roles_required('student')
def get_applications():
    try:
        student_user_id = get_jwt_identity()
        student = StudentProfile.query.filter_by(user_id=student_user_id).first()
        if not student:
            return jsonify({'message': 'Student profile not found'}), 404

        applications = Application.query.filter_by(student_id=student.id).order_by(Application.applied_on.desc()).all()

        return jsonify([
            {
                'application_id': application.id,
                'drive_id': application.drive_id,
                'drive_title': application.drive.job_title,
                'company_name': application.drive.company.company_name,
                'drive_status': application.drive.status,
                'application_status': application.status,
                'applied_on': application.applied_on.isoformat() if application.applied_on else None,
                'selected_at': application.selected_at.isoformat() if application.selected_at else None,
            }
            for application in applications
        ]), 200
    except Exception as e:
        return jsonify({'message': f'Failed to fetch applications: {str(e)}'}), 500


@student_bp.route('/drives/<int:drive_id>', methods=['GET'])
@roles_required('student')
def get_drive_details(drive_id):
    try:
        student_user_id = get_jwt_identity()
        student = StudentProfile.query.filter_by(user_id=student_user_id).first()
        if not student:
            return jsonify({'message': 'Student profile not found'}), 404

        drive = PlacementDrive.query.get(drive_id)
        if not drive:
            return jsonify({'message': 'Placement drive not found'}), 404

        existing_application = Application.query.filter_by(student_id=student.id, drive_id=drive_id).first()

        return jsonify({
            'drive_id': drive.id,
            'company_id': drive.company_id,
            'company_name': drive.company.company_name,
            'job_title': drive.job_title,
            'job_description': drive.job_description,
            'eligibility_criteria': drive.eligibility_criteria,
            'application_deadline': drive.application_deadline.isoformat(),
            'status': drive.status,
            'application_status': existing_application.status if existing_application else None,
            'selected_at': existing_application.selected_at.isoformat() if existing_application and existing_application.selected_at else None,
            'has_applied': existing_application is not None,
        }), 200
    except Exception as e:
        return jsonify({'message': f'Failed to fetch drive details: {str(e)}'}), 500


@student_bp.route('/details', methods=['GET'])
@roles_required('student')
def get_student_details():
    try:
        student_user_id = get_jwt_identity()
        student = StudentProfile.query.filter_by(user_id=student_user_id).first()
        if not student:
            return jsonify({'message': 'Student profile not found'}), 404

        return jsonify({
            'student_id': student.id,
            'user_id': student.user_id,
            'enrollment_no': student.enrollment_no,
            'username': student.user.username,
            'full_name': student.full_name,
            'email': student.user.email,
            'department': student.department,
            'cgpa': student.cgpa,
            'graduation_year': student.graduation_year,
            'resume_file_path': student.resume_file_path,
            'resume_summary': student.resume_summary,
            'status': student.status,
            'admin_remarks': student.admin_remarks,
        }), 200
    except Exception as e:
        return jsonify({'message': f'Failed to fetch student details: {str(e)}'}), 500


@student_bp.route('/details', methods=['PUT'])
@roles_required('student')
def update_student_details():
    try:
        student_user_id = get_jwt_identity()
        student = StudentProfile.query.filter_by(user_id=student_user_id).first()
        if not student:
            return jsonify({'message': 'Student profile not found'}), 404

        data = request.get_json() or {}

        if 'enrollment_no' in data:
            enrollment_no = str(data.get('enrollment_no', '')).strip()
            if not enrollment_no:
                return jsonify({'message': 'Enrollment number is required'}), 400
            student.enrollment_no = enrollment_no

        if 'full_name' in data:
            full_name = str(data.get('full_name', '')).strip()
            if not full_name:
                return jsonify({'message': 'Full name is required'}), 400
            student.full_name = full_name

        if 'email' in data:
            email = str(data.get('email', '')).strip()
            student.user.email = email or None

        if 'department' in data:
            student.department = str(data.get('department', '')).strip() or None

        if 'cgpa' in data:
            cgpa_value = data.get('cgpa')
            if cgpa_value in (None, ''):
                student.cgpa = None
            else:
                try:
                    student.cgpa = float(cgpa_value)
                except (TypeError, ValueError):
                    return jsonify({'message': 'CGPA must be a number'}), 400

        if 'graduation_year' in data:
            graduation_year = data.get('graduation_year')
            if graduation_year in (None, ''):
                student.graduation_year = None
            else:
                try:
                    student.graduation_year = int(graduation_year)
                except (TypeError, ValueError):
                    return jsonify({'message': 'Graduation year must be a valid year'}), 400

        student.status = 'pending'
        db.session.commit()
        clear_admin_list_caches()

        return jsonify({'message': 'Profile update submitted for review'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Failed to update student details: {str(e)}'}), 500
    
@student_bp.route('/drives/<int:drive_id>/apply', methods=['POST'])
@roles_required('student')
def apply_to_drive(drive_id):
    try:
        student_user_id = get_jwt_identity()
        student = StudentProfile.query.filter_by(user_id=student_user_id).first()
        if not student:
            return jsonify({'message': 'Student profile not found'}), 404
        
        drive = PlacementDrive.query.get(drive_id)
        if not drive:
            return jsonify({'message': 'Placement drive not found'}), 404
        if drive.status != 'ongoing':
            return jsonify({'message': 'Cannot apply to a drive that is not ongoing'}), 400
        
        if student.status != 'verified':
            return jsonify({'message': 'Your profile is not verified. Cannot apply to drives.'}), 403
        
        existing_application = Application.query.filter_by(student_id=student.id, drive_id=drive_id).first()
        if existing_application:
            return jsonify({'message': 'You have already applied to this drive'}), 400

        new_application = Application(
            student_id=student.id,
            drive_id=drive_id
        )
        new_application.history.append(
            ApplicationHistory(
                student_id=student.id,
                previous_status=None,
                new_status='applied'
            )
        )
        db.session.add(new_application)
        db.session.commit()
        return jsonify({'message': 'Application submitted successfully'}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@student_bp.route('/application-history', methods = ['GET'])
@roles_required('student')
def get_application_history():
    try:
        student_user_id = get_jwt_identity()
        student = StudentProfile.query.filter_by(user_id=student_user_id).first()
        if not student:
            return jsonify({'message': 'Student profile not found'}), 404

        application_histories = ApplicationHistory.query.filter_by(student_id=student.id).order_by(ApplicationHistory.changed_at.desc()).all()

        return jsonify([
            {
                'history_id': history.id,
                'application_id': history.application_id,
                'drive_id': history.application.drive_id,
                'company_name': history.application.drive.company.company_name,
                'job_title': history.application.drive.job_title,
                'previous_status': history.previous_status,
                'new_status': history.new_status,
                'changed_at': history.changed_at.isoformat()
            }
            for history in application_histories
        ]), 200
    except Exception as e:
        return jsonify({'message': f'Failed to fetch application history: {str(e)}'}), 500


@student_bp.route('/application-history/export', methods=['POST'])
@roles_required('student')
def export_application_history():
    try:
        student_user_id = get_jwt_identity()
        celery_app = _get_celery_app()
        if celery_app is None:
            return jsonify({'message': 'Celery is not configured'}), 500

        task = celery_app.send_task('services.tasks.export_student_application_history', args=[student_user_id])
        return jsonify({
            'message': 'Application history export started',
            'task_id': task.id,
            'status_url': f'/student/application-history/export/{task.id}',
            'download_url': f'/student/application-history/export/{task.id}/download',
        }), 202
    except Exception as e:
        return jsonify({'message': f'Failed to start export: {str(e)}'}), 500


@student_bp.route('/application-history/export/<task_id>', methods=['GET'])
@roles_required('student')
def get_application_history_export_status(task_id):
    try:
        student_user_id = get_jwt_identity()
        export_filename = f'{student_user_id}_application_history.csv'
        celery_app = _get_celery_app()
        if celery_app is None:
            return jsonify({'message': 'Celery is not configured'}), 500

        async_result = AsyncResult(task_id, app=celery_app)
        payload = {'task_id': task_id, 'state': async_result.state}

        if async_result.state == 'SUCCESS':
            result = async_result.result or {}
            result_status = (result.get('status') if isinstance(result, dict) else None) or 'ready'
            filename = result.get('filename') if isinstance(result, dict) else None

            if result_status == 'ready' and filename:
                payload.update({
                    'ready': True,
                    'filename': export_filename,
                    'row_count': result.get('row_count', 0),
                    'download_url': f'/student/application-history/export/{task_id}/download',
                })
            else:
                payload.update({
                    'state': 'FAILURE',
                    'ready': False,
                    'error': (result.get('message') if isinstance(result, dict) else None) or 'Failed to generate export file.',
                })
        elif async_result.state == 'FAILURE':
            payload.update({
                'ready': False,
                'error': str(async_result.result),
            })
        else:
            payload['ready'] = False

        return jsonify(payload), 200
    except Exception as e:
        return jsonify({'message': f'Failed to fetch export status: {str(e)}'}), 500


@student_bp.route('/application-history/export/<task_id>/download', methods=['GET'])
@roles_required('student')
def download_application_history_export(task_id):
    try:
        student_user_id = get_jwt_identity()
        download_name = f'{student_user_id}_application_history.csv'
        celery_app = _get_celery_app()
        if celery_app is None:
            return jsonify({'message': 'Celery is not configured'}), 500

        async_result = AsyncResult(task_id, app=celery_app)
        if async_result.state != 'SUCCESS':
            return jsonify({'message': 'Export is not ready yet'}), 409

        result = async_result.result or {}
        result_status = (result.get('status') if isinstance(result, dict) else None) or 'ready'
        if result_status != 'ready':
            return jsonify({'message': (result.get('message') if isinstance(result, dict) else None) or 'Failed to generate export file'}), 422

        filename = result.get('filename') if isinstance(result, dict) else None
        if not filename:
            return jsonify({'message': 'Export file not found'}), 404

        export_dir = _student_export_directory()
        import os
        expected_path = os.path.join(export_dir, filename)
        if not os.path.exists(expected_path):
            return jsonify({'message': 'Export file not found on server'}), 404

        return send_from_directory(export_dir, filename, as_attachment=True, download_name=download_name)
    except Exception as e:
        return jsonify({'message': f'Failed to download export: {str(e)}'}), 500