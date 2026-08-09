from flask import Blueprint, jsonify, request
from models.models import db, CompanyProfile, PlacementDrive, Application, User, ApplicationHistory, StudentProfile
from routes.auth import roles_required
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime, timezone


company_bp = Blueprint('company', __name__, url_prefix='/api/company')



@company_bp.route('/students', methods=['GET'])
@roles_required('company')
def get_students():
    try:
        student_id = request.args.get("user_id", type=int)
        if not student_id:
            return jsonify({"message": "user_id query parameter is required"}), 400

        student = StudentProfile.query.filter_by(user_id=student_id).first()
        if not student:
            return jsonify({"message": "Student not found"}), 404

        return jsonify({
            "student_id": student.id,
            "user_id": student.user_id,
            "enrollment_no": student.enrollment_no,
            "username": student.user.username,
            "full_name": student.full_name,
            "department": student.department,
            "cgpa": student.cgpa,
            "graduation_year": student.graduation_year,
            "resume_file_path": student.resume_file_path,
            "resume_summary": student.resume_summary,
            "status": student.status,
            "email": student.user.email,
            "admin_remarks": student.admin_remarks,
        }), 200

    except Exception as e:
        return jsonify({
            "message": "An error occurred while fetching the student profile",
            "error": str(e),
        }), 500


@company_bp.route('/details', methods=['GET'])
@roles_required('company')
def get_company_details():
    try:
        company_user_id = get_jwt_identity()
        company = CompanyProfile.query.filter_by(user_id=company_user_id).first()
        if not company:
            return jsonify({'error': 'Company profile not found'}), 404
        return jsonify({
            'company_id': company.id,
            'user_id': company.user_id,
            'company_name': company.company_name,
            'email': company.user.email,
            'hr_contact': company.hr_contact,
            'website': company.website,
            'status': company.status,
            'admin_remarks': company.admin_remarks
        }), 200
        
    except Exception as e:
        return jsonify({'message': f'Failed to fetch company details: {str(e)}'}), 500


@company_bp.route('/details', methods=['PUT'])
@roles_required('company')
def update_company_details():
    try:
        company_user_id = get_jwt_identity()
        company = CompanyProfile.query.filter_by(user_id=company_user_id).first()
        if not company:
            return jsonify({'message': 'Company profile not found'}), 404

        data = request.get_json() or {}

        if 'company_name' in data:
            company_name = str(data.get('company_name', '')).strip()
            if not company_name:
                return jsonify({'message': 'Company name is required'}), 400
            company.company_name = company_name

        if 'email' in data:
            email = str(data.get('email', '')).strip()
            company.user.email = email or None

        if 'hr_contact' in data:
            company.hr_contact = str(data.get('hr_contact', '')).strip() or None

        if 'website' in data:
            company.website = str(data.get('website', '')).strip() or None

        company.status = 'pending'
        db.session.commit()

        return jsonify({'message': 'Profile update submitted for review'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Failed to update company details: {str(e)}'}), 500
    
# endpoint to accept form for placement drives created by the company
@company_bp.route('/create_drive', methods=['POST'])
@roles_required('company')
def create_placement_drive():
    try:
        company_user_id = get_jwt_identity()
        company = CompanyProfile.query.filter_by(user_id=company_user_id).first()
        if not company:
            return jsonify({'error': 'Company profile not found'}), 404
        if company.status != 'approved':
            return jsonify({'message': 'Company profile is not approved to create placement drives'}), 403
        
        data = request.get_json()
        job_title = data.get('job_title')
        job_description = data.get('job_description')
        eligibility_criteria = data.get('eligibility_criteria')
        application_deadline = data.get('application_deadline')

        if not all([job_title, job_description, application_deadline]):
            return jsonify({'message': 'Missing required fields'}), 400

        
        new_drive = PlacementDrive()
        new_drive.company_id = company.id
        new_drive.job_title = job_title
        new_drive.job_description = job_description
        new_drive.eligibility_criteria = eligibility_criteria
        new_drive.application_deadline = datetime.fromisoformat(application_deadline)
        new_drive.status = 'pending'
        
        db.session.add(new_drive)
        db.session.commit()

        return jsonify({'message': 'Placement drive created successfully', 'drive_id': new_drive.id}), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Failed to create placement drive: {str(e)}'}), 500

# This is to make an endpoint that accepts query parameters for drive status and count to fetch placement drives
@company_bp.route('/drives', methods=['GET'])
@roles_required('company')
def get_ongoing_drives():
    try:
        company_user_id = get_jwt_identity()
        company = CompanyProfile.query.filter_by(user_id=company_user_id).first()
        if not company:
            return jsonify({'error': 'Company profile not found'}), 404
        
        status = request.args.get('status', 'ongoing')
        count = request.args.get('count', type=int)
        drive_id = request.args.get('drive_id', type=int)

        if drive_id:
            drive = PlacementDrive.query.filter_by(id=drive_id, company_id=company.id).first()
            if not drive:
                return jsonify({'message': 'Placement drive not found'}), 404
            
            drive_data = {
                'company_user_id': drive.company.user_id,
                'drive_id': drive.id,
                'job_title': drive.job_title,
                'job_description': drive.job_description,
                'eligibility_criteria': drive.eligibility_criteria,
                'application_deadline': drive.application_deadline.isoformat(),
                'status': drive.status
            }
            return jsonify(drive_data), 200

        query = PlacementDrive.query.filter_by(company_id=company.id, status=status)
        
        if count is not None:
            query = query.limit(count)
        
        drives = query.all()
        
        drives_data = [{
            'company_user_id': drive.company.user_id,
            'drive_id': drive.id,
            'job_title': drive.job_title,
            'job_description': drive.job_description,
            'eligibility_criteria': drive.eligibility_criteria,
            'application_deadline': drive.application_deadline.isoformat(),
            'status': drive.status
        } for drive in drives]

        return jsonify(drives_data), 200

    except Exception as e:
        return jsonify({'message': f'Failed to fetch drives: {str(e)}'}), 500    



@company_bp.route('/drives/<int:drive_id>/applications', methods=['GET'])
@roles_required('company')
def get_drive_applications(drive_id):
    try:
        company_user_id = get_jwt_identity()
        company = CompanyProfile.query.filter_by(user_id=company_user_id).first()
        if not company:
            return jsonify({'error': 'Company profile not found'}), 404
        
        drive = PlacementDrive.query.filter_by(id=drive_id, company_id=company.id).first()
        if not drive:
            return jsonify({'error': 'Placement drive not found'}), 404
        
        application_id = request.args.get('application_id', type=int)
        if application_id:
            application = Application.query.filter_by(id=application_id, drive_id=drive.id).first()
            if not application:
                return jsonify({'message': 'Application not found'}), 404

            application_data = {
                'application_id': application.id,
                'drive_id': application.drive_id,
                'student_id': application.student.id,
                'student_user_id': application.student.user_id,
                'student_enrollment_no': application.student.enrollment_no,
                'student_full_name': application.student.full_name,
                'student_email': application.student.user.email,
                'student_department': application.student.department,
                'student_cgpa': application.student.cgpa,
                'student_graduation_year': application.student.graduation_year,
                'student_resume_summary': application.student.resume_summary,
                'status': application.status,
                'selected_at': application.selected_at.isoformat() if application.selected_at else None,
                'resume_file_path': application.student.resume_file_path
            }
            return jsonify(application_data), 200
        
        applications = [
            {
                'application_id': application.id,
                'drive_id': application.drive_id,
                'student_id': application.student.id,
                'student_user_id': application.student.user_id,
                'student_enrollment_no': application.student.enrollment_no,
                'student_full_name': application.student.full_name,
                'student_email': application.student.user.email,
                'student_department': application.student.department,
                'student_cgpa': application.student.cgpa,
                'student_graduation_year': application.student.graduation_year,
                'student_resume_summary': application.student.resume_summary,
                'resume_file_path': application.student.resume_file_path,
                'status': application.status,
                'selected_at': application.selected_at.isoformat() if application.selected_at else None,
            }
            for application in drive.applications
        ]
        
        return jsonify(applications), 200

    except Exception as e:
        return jsonify({'message': f'Failed to fetch applicants: {str(e)}'}), 500
    

@company_bp.route('/drives/<int:drive_id>/applications/<int:application_id>/status', methods=['PUT'])
@roles_required('company')
def update_application_status(drive_id, application_id):
    try:
        company_user_id = get_jwt_identity()
        company = CompanyProfile.query.filter_by(user_id=company_user_id).first()
        if not company:
            return jsonify({'message': 'Company profile not found'}), 404
        
        drive = PlacementDrive.query.filter_by(id=drive_id, company_id=company.id).first()
        if not drive:
            return jsonify({'message': 'Placement drive not found'}), 404
        
        application = Application.query.filter_by(id=application_id, drive_id=drive.id).first()
        if not application:
            return jsonify({'message': 'Application not found'}), 404
        
        previous_status = application.status
        data = request.get_json()
        new_status = data.get('status')
        
        if new_status not in ['applied', 'shortlisted', 'rejected', 'selected', 'waiting']:
            return jsonify({'message': 'Invalid status value'}), 400
        
        application.status = new_status
        if new_status == 'selected':
            application.selected_at = datetime.now(timezone.utc)
        else:
            application.selected_at = None

        db.session.add(ApplicationHistory(
            student_id=application.student_id,
            application_id=application.id,
            previous_status=previous_status,
            new_status=new_status
        ))
        db.session.commit()

        return jsonify({'message': 'Application status updated successfully', 'status': application.status}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Failed to update application status: {str(e)}'}), 500
    


@company_bp.route('/drives/<int:drive_id>/status', methods=['PUT'])
@roles_required('company')
def update_drive_status(drive_id):
    try:
        company_user_id = get_jwt_identity()
        company = CompanyProfile.query.filter_by(user_id=company_user_id).first()
        if not company:
            return jsonify({'message': 'Company profile not found'}), 404
        
        drive = PlacementDrive.query.filter_by(id=drive_id, company_id=company.id).first()
        if not drive:
            return jsonify({'message': 'Placement drive not found'}), 404
        
        data = request.get_json()
        new_status = data.get('status')
        
        if new_status not in ['ongoing', 'completed']:
            return jsonify({'message': 'Invalid status value'}), 400
        
        drive.status = new_status
        db.session.commit()

        return jsonify({'message': 'Placement drive status updated successfully', 'status': drive.status}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Failed to update placement drive status: {str(e)}'}), 500