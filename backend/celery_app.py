from celery import Celery
from celery.schedules import crontab


BROKER_URL = 'redis://localhost:6379/0'
RESULT_BACKEND = 'redis://localhost:6379/0'
TIMEZONE = 'Asia/Kolkata'


def make_celery(app):
    celery = Celery(
        app.import_name,
        broker=BROKER_URL,
        backend=RESULT_BACKEND,
    )
    celery.conf.update(
        {
            'broker_url': BROKER_URL,
            'result_backend': RESULT_BACKEND,
            'timezone': TIMEZONE,
            'accept_content': ['json'],
            'task_serializer': 'json',
            'result_serializer': 'json',
            'beat_schedule': {
                'send-monthly-report': {
                    'task': 'services.tasks.send_monthly_report',
                    'schedule': crontab(minute=0, hour=0, day_of_month='1'),
                    'args': (),
                },
                'send-deadline-reminders': {
                    'task': 'services.tasks.send_deadline_reminders',
                    'schedule': crontab(minute=0, hour=0),
                    'args': (),
                },
                'update-drive-status-if-deadline-crossed': {
                    'task': 'services.tasks.update_drive_status_if_deadline_crossed',
                    'schedule': crontab(minute=0, hour=0),
                    'args': (),
                },
            },
        }
    )

    @celery.task(name='services.tasks.send_monthly_report')
    def send_monthly_report(start_iso: str | None = None, end_iso: str | None = None):
        from services.tasks import send_monthly_report_sync

        with app.app_context():
            return send_monthly_report_sync(start_iso, end_iso)

    @celery.task(name='services.tasks.send_deadline_reminders')
    def send_deadline_reminders(reference_time: str | None = None):
        from services.tasks import send_deadline_reminders_sync

        with app.app_context():
            return send_deadline_reminders_sync(reference_time)

    @celery.task(name='services.tasks.update_drive_status_if_deadline_crossed')
    def update_drive_status_if_deadline_crossed():
        from services.tasks import update_drive_status_if_deadline_crossed_sync

        with app.app_context():
            return update_drive_status_if_deadline_crossed_sync()

    @celery.task(name='services.tasks.export_student_application_history', bind=True)
    def export_student_application_history(self, student_identifier):
        from services.tasks import export_student_application_history_sync

        with app.app_context():
            return export_student_application_history_sync(student_identifier, self.request.id)

    @celery.task(name='services.tasks.generate_resume_summary')
    def generate_resume_summary(student_id: int, resume_text: str, resume_file_path: str | None = None):
        from services.tasks import generate_resume_summary_sync

        with app.app_context():
            return generate_resume_summary_sync(student_id, resume_text, resume_file_path)

    return celery