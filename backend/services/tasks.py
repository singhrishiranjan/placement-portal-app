from datetime import datetime, timedelta
import os

from sqlalchemy.orm import selectinload

from models.models import Application, ApplicationHistory, PlacementDrive, StudentProfile, User

from services.reporting import generate_monthly_csv, generate_student_application_history_csv, send_email


def _parse_iso_datetime(value):
    if not value:
        return None
    try:
        parsed_value = datetime.fromisoformat(value)
    except ValueError:
        return None

    if parsed_value.tzinfo is not None:
        parsed_value = parsed_value.astimezone().replace(tzinfo=None)

    return parsed_value


def _coerce_reference_time(value):
    if not isinstance(value, datetime):
        value = _parse_iso_datetime(value) or datetime.now()

    if value.tzinfo is not None:
        value = value.astimezone().replace(tzinfo=None)

    return value


def _normalize_local_datetime(value):
    if value is None:
        return None

    if isinstance(value, datetime):
        if value.tzinfo is not None:
            return value.astimezone().replace(tzinfo=None)
        return value

    return None


def get_upcoming_deadline_items(reference_time=None):
    from app import app

    ref_dt = _coerce_reference_time(reference_time or datetime.now())

    start_of_day = ref_dt.replace(hour=0, minute=0, second=0, microsecond=0)
    end_of_window = start_of_day + timedelta(days=7)

    with app.app_context():
        drives = PlacementDrive.query.filter(
            PlacementDrive.application_deadline >= start_of_day,
            PlacementDrive.application_deadline <= end_of_window,
            PlacementDrive.status.notin_(['completed', 'cancelled'])
        ).options(selectinload(PlacementDrive.company)).order_by(PlacementDrive.application_deadline.asc()).all()

    if drives:
        return [
            {
                'drive_id': drive.id,
                'job_title': drive.job_title,
                'company_name': drive.company.company_name if drive.company else 'Unknown Company',
                'application_deadline': (
                    deadline_dt.isoformat()
                    if (deadline_dt := _normalize_local_datetime(drive.application_deadline)) is not None
                    else None
                ),
            }
            for drive in drives
        ]

    return []


def send_deadline_reminders_sync(reference_time=None):
    ref_dt = _coerce_reference_time(reference_time or datetime.now())

    current_time = ref_dt.strftime('%H:%M')
    upcoming_items = get_upcoming_deadline_items(ref_dt)

    if not upcoming_items:
        return 'no-upcoming-deadlines'

    recipients = User.query.filter(
        User.email.isnot(None),
        User.email != '',
        User.role == 'student',
    ).all()

    summary_lines = '\n'.join(
        f'- {item["job_title"]} at {item["company_name"]} — deadline {item["application_deadline"]}'
        for item in upcoming_items
    )
    subject = 'Placement portal: upcoming application deadlines'
    body = (
        'Hello,\n\n'
        'The following placement deadlines are coming up within the next 7 days:\n\n'
        f'{summary_lines}\n\n'
        'Please review them soon.'
    )

    sent_count = 0
    for user in recipients:
        if send_email(user.email, subject, body):
            sent_count += 1

    return {'sent_count': sent_count, 'current_time': current_time, 'deadline_count': len(upcoming_items)}


def send_monthly_report_sync(start_iso: str | None = None, end_iso: str | None = None):
    start_dt = _parse_iso_datetime(start_iso)
    end_dt = _parse_iso_datetime(end_iso)

    csv_bytes, fname = generate_monthly_csv(start_dt, end_dt)
    admin = User.query.filter_by(role='admin').first()
    if not admin or not admin.email:
        return 'no-admin-email'

    subject = f'Placement Portal Report - {datetime.now().date()}'
    body = 'Attached is the requested report.'
    if send_email(admin.email, subject, body, attachment_bytes=csv_bytes, filename=fname):
        return 'sent'
    return 'smtp-unavailable'


def export_student_application_history_sync(student_user_id: int, export_token: str | None = None):
    from app import app

    with app.app_context():
        student = StudentProfile.query.filter_by(user_id=student_user_id).first()
        if not student:
            return {'status': 'failed', 'message': 'Student profile not found'}

        histories = (
            ApplicationHistory.query.filter_by(student_id=student.id)
            .options(
                selectinload(ApplicationHistory.application).selectinload(Application.drive).selectinload(PlacementDrive.company)
            )
            .order_by(ApplicationHistory.changed_at.desc())
            .all()
        )

        csv_bytes, filename = generate_student_application_history_csv(student, histories)
        export_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'uploads', 'exports')
        os.makedirs(export_dir, exist_ok=True)

        if export_token:
            safe_name = f'application_history_{student.id}_{export_token}.csv'
        else:
            safe_name = filename

        file_path = os.path.join(export_dir, safe_name)
        with open(file_path, 'wb') as export_file:
            export_file.write(csv_bytes)

        return {
            'status': 'ready',
            'filename': safe_name,
            'file_path': file_path,
            'row_count': len(histories),
        }