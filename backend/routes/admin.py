from flask import Blueprint, jsonify, request
from models.models import User, StudentProfile, CompanyProfile, PlacementDrive, Application, db
from flask_jwt_extended import jwt_required, get_jwt
from routes.auth import roles_required


# Prefix all routes here with /api/admin
admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')

@admin_bp.route('/students', methods=['GET'])
@roles_required('admin')
def get_students():
    try:
        student_id = request.args.get("user_id", type=int)

        # Return single student
        if student_id:
            student = StudentProfile.query.filter_by(user_id=student_id).first()

            if not student:
                return jsonify({"message": "Student not found"}), 404

            return jsonify({
                "student_id": student.id,
                "user_id": student.user_id,
                "username": student.user.username,
                "full_name": student.full_name,
                "department": student.department,
                "cgpa": student.cgpa,
                "graduation_year": student.graduation_year,
                "resume_file_path": student.resume_file_path,
                "status": student.status,
                "admin_remarks": student.admin_remarks
            }), 200

        # Return list
        query = StudentProfile.query

        full_name = request.args.get("full_name")
        if full_name:
            query = query.filter(StudentProfile.full_name.ilike(f"%{full_name}%"))

        status = request.args.get("status")
        if status:
            query = query.filter_by(status=status)

        department = request.args.get("department")
        if department:
            query = query.filter_by(department=department)

        limit = request.args.get("limit", default=5, type=int)

        students = (
            query.order_by(StudentProfile.user_id.desc())
                 .limit(limit)
                 .all()
        )

        return jsonify({
            "results": [
                {
                "student_id": s.id,
                "user_id": s.user_id,
                "username": s.user.username,
                "full_name": s.full_name,
                "department": s.department,
                "cgpa": s.cgpa,
                "graduation_year": s.graduation_year,
                "resume_file_path": s.resume_file_path,
                "status": s.status,
                "admin_remarks": s.admin_remarks
                }
            for s in students
            ]
            }), 200

    except Exception as e:
        return jsonify({
            "message": "An error occurred",
            "error": str(e)
        }), 500
    


from flask import request

@admin_bp.route('/companies', methods=['GET'])
@roles_required('admin')
def get_companies():
    try:
        company_id = request.args.get("user_id", type=int)

        # Return a single company
        if company_id:
            company = CompanyProfile.query.filter_by(user_id=company_id).first()

            if not company:
                return jsonify({"message": "Company not found"}), 404

            return jsonify({
                "user_id": company.user_id,
                "company_id": company.id,
                "username": company.user.username,
                "company_name": company.company_name,
                "hr_contact": company.hr_contact,
                "website": company.website,
                "status": company.status,
                "admin_remarks": company.admin_remarks
            }), 200

        # Return list of companies
        query = CompanyProfile.query

        company_name = request.args.get("company_name")
        if company_name:
            query = query.filter(CompanyProfile.company_name.ilike(f"%{company_name}%"))

        status = request.args.get("status")
        if status:
            query = query.filter_by(status=status)


        limit = request.args.get("limit", default=5, type=int)

        companies = (
            query.order_by(CompanyProfile.id.desc())
                 .limit(limit)
                 .all()
        )

        return jsonify({
            "results": [
                {
                    "user_id": company.user_id,
                    "company_id": company.id,
                    "username": company.user.username,
                    "company_name": company.company_name,
                    "hr_contact": company.hr_contact,
                    "website": company.website,
                    "status": company.status,
                    "admin_remarks": company.admin_remarks
                }
                for company in companies
            ]
        }), 200

    except Exception as e:
        return jsonify({
            "message": "An error occurred while fetching companies",
            "error": str(e)
        }), 500 


@admin_bp.route('/studentProfile/<int:user_id>/status', methods=['PUT'])
@roles_required('admin')
def update_student_status(user_id):
    """Updates the status and admin remarks for a specific student."""
    try:
        profile = StudentProfile.query.filter_by(user_id=user_id).first()
        
        if not profile:
            return jsonify({"message": "Student profile not found"}), 404
            
        data = request.get_json()
        
        new_status = data.get('status')
        admin_remarks = data.get('admin_remarks', '')
        
        valid_statuses = ['pending', 'verified', 'revision_requested', 'blacklisted']
        if new_status not in valid_statuses:
            return jsonify({"message": "Invalid status provided."}), 400
            
        # Update the State Machine
        profile.status = new_status
        profile.admin_remarks = admin_remarks
        
        db.session.commit()
        
        return jsonify({"message": f"Student status successfully updated to {new_status}"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "An error occurred while updating the status.", "error": str(e)}), 500


@admin_bp.route('/companyProfile/<int:user_id>/status', methods=['PUT'])
@roles_required('admin')
def update_company_status(user_id):
    """Updates the status and admin remarks for a specific company."""
    try:            
        profile = CompanyProfile.query.filter_by(user_id=user_id).first()

        if not profile:
            return jsonify({"message": "Company profile not found"}), 404
        
        data = request.get_json()
        
        new_status = data.get('status')
        admin_remarks = data.get('admin_remarks', '')
        
        valid_statuses = ['pending', 'approved', 'revision_requested', 'blacklisted']
        if new_status not in valid_statuses:
            return jsonify({"message": "Invalid status provided."}), 400
            
        # Update the State Machine
        profile.status = new_status
        profile.admin_remarks = admin_remarks
        
        db.session.commit()
        
        return jsonify({"message": f"Company status successfully updated to {new_status}"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "An error occurred while updating the status.", "error": str(e)}), 500


@admin_bp.route('/drives', methods=['GET'])
@roles_required('admin')
def get_drives():
    try:
        drive_id = request.args.get("drive_id", type=int)

        # Return single drive by query param
        if drive_id:
            drive = PlacementDrive.query.get(drive_id)
            if not drive:
                return jsonify({"message": "Placement drive not found"}), 404

            return jsonify({
                "drive_id": drive.id,
                "company_id": drive.company_id,
                "job_title": drive.job_title,
                "job_description": drive.job_description,
                "eligibility_criteria": drive.eligibility_criteria,
                "application_deadline": drive.application_deadline.isoformat(),
                "status": drive.status
            }), 200

        status = request.args.get("status")
        limit = request.args.get("limit", default=5, type=int)

        valid_statuses = ['pending', 'revision_requested', 'ongoing', 'completed', 'cancelled']
        if status and status not in valid_statuses:
            return jsonify({"message": "Invalid status provided."}), 400

        if limit and limit <= 0:
            return jsonify({"message": "Invalid limit provided."}), 400

        query = PlacementDrive.query
        if status:
            query = query.filter_by(status=status)

        drives = query.order_by(PlacementDrive.id.desc()).limit(limit).all()

        return jsonify({
            "results": [
                {
                    "drive_id": drive.id,
                    "company_id": drive.company_id,
                    "job_title": drive.job_title,
                    "job_description": drive.job_description,
                    "eligibility_criteria": drive.eligibility_criteria,
                    "application_deadline": drive.application_deadline.isoformat(),
                    "status": drive.status
                }
                for drive in drives
            ]
        }), 200

    except Exception as e:
        return jsonify({
            "message": "An error occurred while fetching drives",
            "error": str(e)
        }), 500

@admin_bp.route('/driveDetails/<int:drive_id>/status', methods=['PUT'])
@roles_required('admin')
def update_drive_status(drive_id):
    """Updates the status of a specific placement drive."""
    try:
        drive = PlacementDrive.query.get(drive_id)
        
        if not drive:
            return jsonify({"message": "Placement drive not found"}), 404
            
        data = request.get_json()
        
        new_status = data.get('status')
        
        valid_statuses = ['pending', 'revision_requested', 'ongoing', 'completed', 'cancelled']
        if new_status not in valid_statuses:
            return jsonify({"message": "Invalid status provided."}), 400
            
        drive.status = new_status
        
        db.session.commit()
        
        return jsonify({"message": f"Placement drive status successfully updated to {new_status}"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "An error occurred while updating the status.", "error": str(e)}), 500
    

@admin_bp.route('/applications', methods=['GET'])
@roles_required('admin')
def get_applications():
    try:
        application_id = request.args.get("application_id", type=int)
        if application_id:
            application = Application.query.get(application_id)
            if not application:
                return jsonify({"message": "Application not found"}), 404

            return jsonify({
                "application_id": application.id,
                "student_id": application.student_id,
                "drive_id": application.drive_id,
                "status": application.status,
                "applied_on": application.applied_on.isoformat()
            }), 200

        status = request.args.get("status")
        limit = request.args.get("limit", default=5, type=int)

        valid_statuses = ['pending']
        if status and status not in valid_statuses:
            return jsonify({"message": "Invalid status provided."}), 400

        if limit and limit <= 0:
            return jsonify({"message": "Invalid limit provided."}), 400

        query = Application.query
        if status:
            query = query.filter_by(status=status)

        applications = query.order_by(Application.id.desc()).limit(limit).all()

        return jsonify({
            "results": [
                {
                    "application_id": app.id,
                    "student_user_id": app.student.user_id,
                    "drive_id": app.drive_id,
                    "status": app.status,
                    "applied_on": app.applied_on.isoformat()
                }
                for app in applications
            ]
        }), 200
    except Exception as e:
        return jsonify({
            "message": "An error occurred while fetching applications",
            "error": str(e)
        }), 500