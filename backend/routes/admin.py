from flask import Blueprint, jsonify, request
from models.models import User, StudentProfile, CompanyProfile, PlacementDrive, Application, db
from flask_jwt_extended import jwt_required, get_jwt
from routes.auth import roles_required
from services.reporting import generate_monthly_report_html
from flask import request
from flask import make_response
from datetime import datetime, timezone, date
import services.tasks as tasks
from cache import cache, clear_admin_list_caches


# Prefix all routes here with /api/admin
admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')

@admin_bp.route('/students', methods=['GET'])
@roles_required('admin')
def get_students():
    try:
        student_id = request.args.get("user_id", type=int)
        full_name = request.args.get("full_name")
        status = request.args.get("status")
        department = request.args.get("department")
        limit = request.args.get("limit", type=int)

        result = get_students_cached(student_id, full_name, status, department, limit)

        if result is None:
            return jsonify({"message": "Student not found"}), 404

        return jsonify(result), 200

    except ValueError as e:
        return jsonify({"message": str(e)}), 400
    except Exception as e:
        return jsonify({
            "message": "An error occurred",
            "error": str(e)
        }), 500


@cache.memoize(timeout=300)
def get_students_cached(student_id, full_name, status, department, limit):
    # Return single student
    print("DATABASE QUERY EXECUTED")
    if student_id:
        student = StudentProfile.query.filter_by(user_id=student_id).first()
        if not student:
            return None

        return {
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
            "admin_remarks": student.admin_remarks
        }

    # Return list
    query = StudentProfile.query

    if full_name:
        query = query.filter(StudentProfile.full_name.ilike(f"%{full_name}%"))

    if status:
        query = query.filter_by(status=status)

    if department:
        query = query.filter_by(department=department)

    query = query.order_by(StudentProfile.user_id.desc())
    if limit is not None:
        if limit <= 0:
            raise ValueError("Invalid limit provided.")
        query = query.limit(limit)

    students = query.all()

    return {
        "results": [
            {
                "student_id": s.id,
                "user_id": s.user_id,
                "enrollment_no": s.enrollment_no,
                "username": s.user.username,
                "full_name": s.full_name,
                "department": s.department,
                "cgpa": s.cgpa,
                "graduation_year": s.graduation_year,
                "resume_file_path": s.resume_file_path,
                "resume_summary": s.resume_summary,
                "status": s.status,
                "admin_remarks": s.admin_remarks
            }
            for s in students
        ]
    }
    



@admin_bp.route('/companies', methods=['GET'])
@roles_required('admin')
def get_companies():
    try:
        company_id = request.args.get("user_id", type=int)
        company_name = request.args.get("company_name")
        status = request.args.get("status")
        limit = request.args.get("limit", type=int)

        result = get_companies_cached(company_id, company_name, status, limit)

        if result is None:
            return jsonify({"message": "Company not found"}), 404

        return jsonify(result), 200

    except ValueError as e:
        return jsonify({"message": str(e)}), 400
    except Exception as e:
        return jsonify({
            "message": "An error occurred while fetching companies",
            "error": str(e)
        }), 500


@cache.memoize(timeout=300)
def get_companies_cached(company_id, company_name, status, limit):
    # Return a single company
    print("DATABASE QUERY EXECUTED")
    if company_id:
        company = CompanyProfile.query.filter_by(user_id=company_id).first()
        if not company:
            return None

        return {
            "user_id": company.user_id,
            "company_id": company.id,
            "username": company.user.username,
            "company_name": company.company_name,
            "hr_contact": company.hr_contact,
            "website": company.website,
            "status": company.status,
            "admin_remarks": company.admin_remarks
        }

    # Return list of companies
    query = CompanyProfile.query

    if company_name:
        query = query.filter(CompanyProfile.company_name.ilike(f"%{company_name}%"))

    if status:
        query = query.filter_by(status=status)

    query = query.order_by(CompanyProfile.id.desc())
    if limit is not None:
        if limit <= 0:
            raise ValueError("Invalid limit provided.")
        query = query.limit(limit)

    companies = query.all()

    return {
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
    }


@admin_bp.route('/studentProfile/<int:user_id>/status', methods=['PUT'])
@roles_required('admin')
def update_student_status(user_id):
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
        clear_admin_list_caches()
        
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
        clear_admin_list_caches()
        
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
                "company_name": drive.company.company_name,
                "job_title": drive.job_title,
                "job_description": drive.job_description,
                "eligibility_criteria": drive.eligibility_criteria,
                "application_deadline": drive.application_deadline.isoformat(),
                "status": drive.status,
                "admin_remarks": drive.admin_remarks
            }), 200

        status = request.args.get("status")
        company_id = request.args.get("company_id", type=int)
        limit = request.args.get("limit", type=int)

        valid_statuses = ['pending', 'revision_requested', 'ongoing', 'completed', 'cancelled']
        if status and status not in valid_statuses:
            return jsonify({"message": "Invalid status provided."}), 400

        if limit is not None and limit <= 0:
            return jsonify({"message": "Invalid limit provided."}), 400

        query = PlacementDrive.query
        if status:
            query = query.filter_by(status=status)
        if company_id:
            query = query.filter_by(company_id=company_id)

        query = query.order_by(PlacementDrive.id.desc())
        if limit is not None:
            query = query.limit(limit)

        drives = query.all()

        return jsonify({
            "results": [
                {
                    "drive_id": drive.id,
                    "company_id": drive.company_id,
                    "company_name": drive.company.company_name,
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
                "student_user_id": application.student.user_id,
                "student_enrollment_no": application.student.enrollment_no,
                "student_full_name": application.student.full_name,
                "student_department": application.student.department,
                "student_cgpa": application.student.cgpa,
                "student_graduation_year": application.student.graduation_year,
                "drive_id": application.drive_id,
                "status": application.status,
                "applied_on": application.applied_on.isoformat() if application.applied_on else None,
                "selected_at": application.selected_at.isoformat() if application.selected_at else None,
            }), 200

        status = request.args.get("status")
        drive_id = request.args.get("drive_id", type=int)
        limit = request.args.get("limit", type=int)

        valid_statuses = ['applied', 'shortlisted', 'rejected', 'selected', 'waiting']
        if status and status not in valid_statuses:
            return jsonify({"message": "Invalid status provided."}), 400

        if limit is not None and limit <= 0:
            return jsonify({"message": "Invalid limit provided."}), 400

        query = Application.query
        if status:
            query = query.filter_by(status=status)
        if drive_id:
            query = query.filter_by(drive_id=drive_id)

        query = query.order_by(Application.id.desc())
        if limit is not None:
            query = query.limit(limit)

        applications = query.all()

        return jsonify({
            "results": [
                {
                    "application_id": app.id,
                    "student_user_id": app.student.user_id,
                    "student_enrollment_no": app.student.enrollment_no,
                    "student_full_name": app.student.full_name,
                    "student_department": app.student.department,
                    "student_cgpa": app.student.cgpa,
                    "student_graduation_year": app.student.graduation_year,
                    "drive_id": app.drive_id,
                    "status": app.status,
                    "applied_on": app.applied_on.isoformat() if app.applied_on else None,
                    "selected_at": app.selected_at.isoformat() if app.selected_at else None,
                }
                for app in applications
            ]
        }), 200
    except Exception as e:
        return jsonify({
            "message": "An error occurred while fetching applications",
            "error": str(e)
        }), 500


@admin_bp.route('/report', methods=['GET'])
@roles_required('admin')
def get_report():
    try:
        to_str = request.args.get('to')
        from_str = request.args.get('from')
        send_flag = request.args.get('send', 'false').lower() in ('1', 'true', 'yes')
        download_flag = request.args.get('download', 'false').lower() in ('1', 'true', 'yes')

        try:
            today_utc = datetime.now(timezone.utc).date()

            if to_str:
                to_date = date.fromisoformat(to_str)
            else:
                to_date = today_utc

            if from_str:
                from_date = date.fromisoformat(from_str)
            else:
                from_date = to_date.replace(day=1)
        except ValueError:
            return jsonify({"message": "Invalid date format. Use YYYY-MM-DD for from and to."}), 400

        if from_date > to_date:
            return jsonify({"message": "Invalid date range. from cannot be later than to."}), 400

        if to_date > today_utc:
            return jsonify({"message": "Invalid date range. to cannot be later than today."}), 400

        start_dt = datetime.combine(from_date, datetime.min.time()).replace(tzinfo=timezone.utc)
        end_dt = datetime.combine(to_date, datetime.max.time()).replace(tzinfo=timezone.utc)

        html_bytes, filename = generate_monthly_report_html(start_dt, end_dt)
        email_status = None

        if send_flag:
            try:
                email_status = tasks.send_monthly_report_sync(
                    start_dt.date().isoformat(),
                    end_dt.date().isoformat(),
                )
            except Exception as email_error:
                email_status = 'failed'
                return jsonify({"message": "An error occurred while emailing the report", "error": str(email_error)}), 500

        response = make_response(html_bytes)
        response.headers['Content-Type'] = 'text/html; charset=utf-8'
        disposition = 'attachment' if download_flag else 'inline'
        response.headers['Content-Disposition'] = f'{disposition}; filename={filename}'
        if send_flag:
            response.headers['X-Email-Status'] = email_status or 'sent'
        return response

    except Exception as e:
        return jsonify({"message": "An error occurred while generating the report", "error": str(e)}), 500