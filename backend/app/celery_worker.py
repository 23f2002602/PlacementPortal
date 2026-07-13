"""
celery_worker.py — Celery configuration and periodic task schedule.

Celery is a task queue that lets us run functions in the background
(outside the Flask request/response cycle) and on a schedule.

To use Celery, you need Redis running:
    Start Redis: redis-server

Then start the Celery worker (processes tasks):
    celery -A app.celery_worker.celery_app worker --loglevel=info

And the Celery beat scheduler (triggers scheduled tasks):
    celery -A app.celery_worker.celery_app beat --loglevel=info
"""

import os
from celery import Celery
from dotenv import load_dotenv

load_dotenv()


def make_celery(flask_app=None):
    """
    Create and configure the Celery application.
    If a Flask app is provided, tasks will run inside the Flask application context
    (meaning they can access the database).
    """
    celery = Celery(
        'placement_portal',
        broker=os.getenv('CELERY_BROKER_URL', 'redis://localhost:6379/2'),
        backend=os.getenv('CELERY_RESULT_BACKEND', 'redis://localhost:6379/3'),
        include=[
            'app.tasks.reminders',       # daily email reminders
            'app.tasks.monthly_report',  # monthly report to admin
            'app.tasks.export_csv',      # student CSV export
        ]
    )

    celery.conf.update(
        task_serializer='json',
        accept_content=['json'],
        result_serializer='json',
        timezone='Asia/Kolkata',
        enable_utc=True,

        # Scheduled tasks (Celery Beat)
        beat_schedule={
            'daily-reminders': {
                'task': 'app.tasks.reminders.send_daily_reminders',
                'schedule': 60.0 * 60 * 24,   # every 24 hours
            },
            'monthly-report': {
                'task': 'app.tasks.monthly_report.send_monthly_report',
                'schedule': 60.0 * 60 * 24 * 30,  # approximately every 30 days
            },
        }
    )

    if flask_app is not None:
        # This makes every Celery task run inside the Flask application context,
        # so tasks can use db.session, current_app.config, etc.
        class ContextTask(celery.Task):
            def __call__(self, *args, **kwargs):
                with flask_app.app_context():
                    return self.run(*args, **kwargs)

        celery.Task = ContextTask

    return celery


# Create the Celery app at module level (used by the worker and beat)
celery_app = make_celery()
