"""
reminders.py — Daily reminder Celery task.

Runs every 24 hours (configured in celery_worker.py).
Sends email reminders to students about drives with deadlines in the next 3 days.
"""

from datetime import datetime, timedelta
from app.celery_worker import celery_app


@celery_app.task(name='app.tasks.reminders.send_daily_reminders', bind=True)
def send_daily_reminders(self):
    """Find drives with deadlines in the next 3 days and email students who haven't applied."""
    from app import create_app
    from app.models import PlacementDrive, Application, StudentProfile
    from flask_mail import Message
    from app.extensions import mail

    flask_app = create_app()
    with flask_app.app_context():
        now  = datetime.utcnow()
        soon = now + timedelta(days=3)

        # Find all approved drives with deadlines in the next 3 days
        upcoming = PlacementDrive.query.filter(
            PlacementDrive.status == 'approved',
            PlacementDrive.application_deadline >= now,
            PlacementDrive.application_deadline <= soon
        ).all()

        if not upcoming:
            print('[Reminders] No upcoming deadlines.')
            return 'No reminders needed.'

        # Email each active student about drives they haven't applied to
        students = StudentProfile.query.join(StudentProfile.user)\
                                       .filter(StudentProfile.user.has(is_active=True, is_blacklisted=False)).all()

        sent = 0
        for student in students:
            if not student.user.email:
                continue

            applied_ids   = {a.drive_id for a in student.applications}
            pending_drives = [d for d in upcoming if d.id not in applied_ids]

            if not pending_drives:
                continue

            drive_list = '\n'.join([
                f'  - {d.drive_name} ({d.application_deadline.strftime("%d %b %Y")})'
                for d in pending_drives
            ])

            try:
                msg = Message(
                    subject='[PlaceMe] Placement Deadlines Coming Up!',
                    recipients=[student.user.email],
                    body=f'Hi {student.full_name},\n\nDeadlines in next 3 days:\n{drive_list}\n\nLog in to apply!'
                )
                mail.send(msg)
                sent += 1
            except Exception as e:
                print(f'[Reminders] Email failed for {student.user.email}: {e}')

        print(f'[Reminders] Sent {sent} reminders.')
        return f'Sent {sent} reminders.'
