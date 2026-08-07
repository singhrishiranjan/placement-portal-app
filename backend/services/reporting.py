from datetime import datetime, timezone, date, time
import csv
import io
import os
from email.message import EmailMessage
import smtplib

from models.models import Application, PlacementDrive, StudentProfile, User


def normalize_to_utc(value):
    if value is None:
        return None

    if isinstance(value, date) and not isinstance(value, datetime):
        value = datetime.combine(value, time.min)

    if isinstance(value, datetime) and value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)

    if isinstance(value, datetime):
        return value

    return None


def generate_monthly_csv(start_dt=None, end_dt=None):
    start_dt = normalize_to_utc(start_dt)
    end_dt = normalize_to_utc(end_dt)

    total_students = StudentProfile.query.count()
    total_companies = User.query.filter_by(role='company').count()
    total_drives = PlacementDrive.query.count()
    total_applications = Application.query.count()

    drives_in_range = None
    applications_in_range = None
    if start_dt and end_dt:
        drives_in_range = PlacementDrive.query.filter(
            PlacementDrive.created_at >= start_dt,
            PlacementDrive.created_at <= end_dt,
        ).count()
        applications_in_range = Application.query.filter(
            Application.applied_on >= start_dt,
            Application.applied_on <= end_dt,
        ).count()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['metric', 'value'])
    writer.writerow(['total_students', total_students])
    writer.writerow(['total_companies', total_companies])
    writer.writerow(['total_drives', total_drives])
    writer.writerow(['total_applications', total_applications])
    if drives_in_range is not None:
        writer.writerow(['drives_in_range', drives_in_range])
    if applications_in_range is not None:
        writer.writerow(['applications_in_range', applications_in_range])

    if start_dt and end_dt:
        fname = f"report_{start_dt.date().isoformat()}_to_{end_dt.date().isoformat()}.csv"
    elif end_dt:
        fname = f"report_until_{end_dt.date().isoformat()}.csv"
    else:
        fname = f"report_{datetime.now(timezone.utc).date().isoformat()}.csv"

    return output.getvalue().encode('utf-8'), fname


def generate_student_application_history_csv(student, histories):
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        'student_id',
        'company_name',
        'drive_title',
        'application_status',
        'previous_status',
        'new_status',
        'applied_on',
        'status_changed_at',
    ])

    for history in histories:
        application = history.application
        drive = application.drive if application else None
        writer.writerow([
            student.id,
            drive.company.company_name if drive and drive.company else 'Unknown Company',
            drive.job_title if drive else 'N/A',
            application.status if application else history.new_status,
            history.previous_status or '',
            history.new_status,
            application.applied_on.isoformat() if application and application.applied_on else '',
            history.changed_at.isoformat() if history.changed_at else '',
        ])

    filename = f'application_history_{student.enrollment_no}_{datetime.now(timezone.utc).date().isoformat()}.csv'
    return output.getvalue().encode('utf-8'), filename


def send_email(to_address: str, subject: str, body: str, attachment_bytes: bytes | None = None, filename='report.csv'):
    smtp_host = '127.0.0.1'
    smtp_port = 1025
    smtp_user = ''
    smtp_pass = ''
    from_address = 'no-reply@placement.portal'

    msg = EmailMessage()
    msg['Subject'] = subject
    msg['From'] = from_address
    msg['To'] = to_address
    msg.set_content(body)

    if attachment_bytes:
        msg.add_attachment(attachment_bytes, maintype='text', subtype='csv', filename=filename)

    try:
        with smtplib.SMTP(smtp_host, smtp_port) as smtp:
            if smtp_user and smtp_pass:
                smtp.starttls()
                smtp.login(smtp_user, smtp_pass)

            smtp.send_message(msg)
        return True
    except (OSError, smtplib.SMTPException):
        return False