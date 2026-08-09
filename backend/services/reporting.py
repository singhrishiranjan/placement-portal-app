from datetime import datetime, timezone, date, time
import csv
import io
import os
from html import escape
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


def _resolve_report_range(start_dt=None, end_dt=None):
    start_dt = normalize_to_utc(start_dt)
    end_dt = normalize_to_utc(end_dt)

    if end_dt is None:
        end_dt = datetime.now(timezone.utc)

    if start_dt is None:
        start_dt = end_dt.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    if start_dt > end_dt:
        start_dt, end_dt = end_dt, start_dt

    return start_dt, end_dt


def build_monthly_report_data(start_dt=None, end_dt=None):
    start_dt, end_dt = _resolve_report_range(start_dt, end_dt)

    total_students = StudentProfile.query.count()
    total_companies = User.query.filter_by(role='company').count()
    total_drives = PlacementDrive.query.count()
    total_applications = Application.query.count()

    drives_in_range = PlacementDrive.query.filter(
        PlacementDrive.created_at >= start_dt,
        PlacementDrive.created_at <= end_dt,
    ).count()

    participating_companies = PlacementDrive.query.filter(
        PlacementDrive.created_at >= start_dt,
        PlacementDrive.created_at <= end_dt,
    ).with_entities(PlacementDrive.company_id).distinct().count()

    applications_in_range = Application.query.filter(
        Application.applied_on >= start_dt,
        Application.applied_on <= end_dt,
    )

    applications_in_range_count = applications_in_range.count()
    shortlisted_in_range = applications_in_range.filter(Application.status == 'shortlisted').count()
    selected_in_range = applications_in_range.filter(Application.status == 'selected').count()
    rejected_in_range = applications_in_range.filter(Application.status == 'rejected').count()
    waiting_in_range = applications_in_range.filter(Application.status == 'waiting').count()
    applied_in_range = applications_in_range.filter(Application.status == 'applied').count()

    ongoing_drives = PlacementDrive.query.filter(
        PlacementDrive.status == 'ongoing'
    ).count()

    pending_drives = PlacementDrive.query.filter(
        PlacementDrive.status == 'pending'
    ).count()

    selected_pct = round((selected_in_range / applications_in_range_count * 100) if applications_in_range_count else 0, 1)

    return {
        'start_dt': start_dt,
        'end_dt': end_dt,
        'total_students': total_students,
        'total_companies': total_companies,
        'total_drives': total_drives,
        'total_applications': total_applications,
        'drives_in_range': drives_in_range,
        'participating_companies': participating_companies,
        'applications_in_range': applications_in_range_count,
        'shortlisted_in_range': shortlisted_in_range,
        'selected_in_range': selected_in_range,
        'rejected_in_range': rejected_in_range,
        'waiting_in_range': waiting_in_range,
        'applied_in_range': applied_in_range,
        'selected_pct': selected_pct,
        'ongoing_drives': ongoing_drives,
        'pending_drives': pending_drives,
    }


def generate_monthly_report_html(start_dt=None, end_dt=None):
    report = build_monthly_report_data(start_dt, end_dt)
    start_label = report['start_dt'].date().isoformat()
    end_label = report['end_dt'].date().isoformat()

    metrics = [
        ('Companies with drives', report['participating_companies']),
        ('Drives created', report['drives_in_range']),
        ('Applications received', report['applications_in_range']),
        ('Selected applications', report['selected_in_range']),
        ('Rejected applications', report['rejected_in_range']),
        ('Waiting applications', report['waiting_in_range']),
        ('Ongoing drives', report['ongoing_drives']),
        ('Pending drives', report['pending_drives']),
    ]

    rows_html = ''.join(
        f"<tr><td>{escape(label)}</td><td>{value}</td></tr>" for label, value in metrics
    )

    html_content = f"""<!DOCTYPE html>
<html lang=\"en\">
<head>
  <meta charset=\"utf-8\" />
  <title>Placement Activity Report</title>

</head>
<body>
  <h1>Placement Activity Report</h1>
  <p>Period: {start_label} to {end_label}</p>
  <h2>Summary</h2>
  <ul>
    <li>Total students: {report['total_students']}</li>
    <li>Total companies: {report['total_companies']}</li>
    <li>Total drives: {report['total_drives']}</li>
    <li>Total applications: {report['total_applications']}</li>
  </ul>
  <h2>Activity summary</h2>
  <table>
    <thead><tr><th>Metric</th><th>Value</th></tr></thead>
    <tbody>{rows_html}</tbody>
  </table>
  <h2>Selected placement share</h2>
  <p>{report['selected_pct']}% of applications received were selected.</p>
</body>
</html>"""

    filename = f"report_{start_label}_to_{end_label}.html"
    return html_content.encode('utf-8'), filename


def generate_monthly_csv(start_dt=None, end_dt=None):
    start_dt, end_dt = _resolve_report_range(start_dt, end_dt)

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


def send_email(to_address: str, subject: str, body: str, attachment_bytes: bytes | None = None, filename='report.html', html_body: str | None = None):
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

    if html_body:
        msg.add_alternative(html_body, subtype='html')

    if attachment_bytes:
        msg.add_attachment(attachment_bytes, maintype='text', subtype='html', filename=filename)

    try:
        with smtplib.SMTP(smtp_host, smtp_port) as smtp:
            if smtp_user and smtp_pass:
                smtp.starttls()
                smtp.login(smtp_user, smtp_pass)

            smtp.send_message(msg)
        return True
    except (OSError, smtplib.SMTPException):
        return False