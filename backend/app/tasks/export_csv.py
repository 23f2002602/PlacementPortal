"""
export_csv.py — Celery task to export a student's application history as CSV.

This runs as a background job so the student doesn't have to wait.
The frontend polls /api/student/export/status/<task_id> to check progress.
"""

import os
import csv
import time
from app.celery_worker import celery_app


@celery_app.task(name='app.tasks.export_csv.export_applications_csv', bind=True)
def export_applications_csv(self, student_id):
    """
    Export all applications for a student to a CSV file.
    After generating the file, send an email notification.
    """
    # Import inside the function to avoid circular imports
    from app import create_app
    from app.models import StudentProfile, Application
    from flask_mail import Message
    from app.extensions import mail

    flask_app = create_app()
    with flask_app.app_context():
        student = StudentProfile.query.get(student_id)
        if not student:
            return {'status': 'error', 'message': 'Student not found'}

        # Get all this student's applications
        applications = Application.query.filter_by(student_id=student_id)\
                                        .order_by(Application.applied_at.desc()).all()

        # Create the exports folder if it doesn't exist
        export_folder = flask_app.config['EXPORT_FOLDER']
        os.makedirs(export_folder, exist_ok=True)

        # Use a timestamp to make the filename unique
        filename = f'applications_student_{student_id}_{int(time.time())}.csv'
        filepath = os.path.join(export_folder, filename)

        # Write the CSV file
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            # Header row
            writer.writerow([
                'Application ID', 'Student Name', 'Company', 'Drive',
                'Job Title', 'Status', 'Applied Date'
            ])
            # One row per application
            for app in applications:
                writer.writerow([
                    app.id,
                    student.full_name or student.user.username,
                    app.drive.company.company_name if app.drive and app.drive.company else '',
                    app.drive.drive_name if app.drive else '',
                    app.drive.job_title if app.drive else '',
                    app.status,
                    app.applied_at.strftime('%Y-%m-%d') if app.applied_at else ''
                ])

        # Try to send an email notification (silently fails if email is not configured)
        if student.user and student.user.email:
            try:
                msg = Message(
                    subject='[PlaceMe] Your application history is ready',
                    recipients=[student.user.email],
                    body=f'Hi {student.full_name},\n\nYour CSV export is ready. Download it from the dashboard.'
                )
                mail.send(msg)
            except Exception as e:
                print(f'[CSV Export] Email failed: {e}')

        print(f'[CSV Export] Created {filename}')
        return {'status': 'success', 'filename': filename, 'total_rows': len(applications)}
