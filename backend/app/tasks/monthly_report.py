"""
monthly_report.py — Monthly placement activity report (Celery task).

Generates an HTML email report of the previous month's placement activity
and sends it to the admin. Scheduled to run approximately every 30 days.
"""

from app.celery_worker import celery_app


@celery_app.task(name='app.tasks.monthly_report.send_monthly_report', bind=True)
def send_monthly_report(self):
    """Compile stats for the previous month and email an HTML report to admin."""
    from datetime import datetime
    from calendar import monthrange
    from app import create_app
    from app.models import PlacementDrive, Application, User
    from flask_mail import Message
    from app.extensions import mail

    flask_app = create_app()
    with flask_app.app_context():
        now = datetime.utcnow()

        # Figure out which month we're reporting on (previous month)
        if now.month == 1:
            report_month, report_year = 12, now.year - 1
        else:
            report_month, report_year = now.month - 1, now.year

        month_start = datetime(report_year, report_month, 1)
        last_day    = monthrange(report_year, report_month)[1]
        month_end   = datetime(report_year, report_month, last_day, 23, 59, 59)
        month_name  = month_start.strftime('%B %Y')

        # Gather stats for the month
        drives_count = PlacementDrive.query.filter(
            PlacementDrive.created_at >= month_start,
            PlacementDrive.created_at <= month_end
        ).count()

        apps = Application.query.filter(
            Application.applied_at >= month_start,
            Application.applied_at <= month_end
        ).all()

        total    = len(apps)
        selected = sum(1 for a in apps if a.status == 'selected')
        shortlisted = sum(1 for a in apps if a.status == 'shortlisted')
        rejected = sum(1 for a in apps if a.status == 'rejected')

        # Build an HTML email body
        html_body = f"""
<!DOCTYPE html>
<html>
<head>
  <style>
    body {{ font-family: Arial, sans-serif; color: #333; max-width: 700px; margin: 0 auto; padding: 20px; }}
    h1 {{ color: #1a1a2e; border-bottom: 3px solid #6c63ff; padding-bottom: 10px; }}
    .stat {{ display: inline-block; background: #f4f4f4; border-left: 4px solid #6c63ff;
             padding: 12px 20px; margin: 8px; border-radius: 4px; min-width: 100px; }}
    .stat-number {{ font-size: 28px; font-weight: bold; color: #6c63ff; }}
    .stat-label  {{ font-size: 12px; color: #888; }}
    table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
    th {{ background: #1a1a2e; color: white; padding: 10px; text-align: left; }}
    td {{ padding: 8px 10px; border-bottom: 1px solid #eee; }}
  </style>
</head>
<body>
  <h1>📊 Monthly Report — {month_name}</h1>
  <p>Generated on <strong>{now.strftime('%d %B %Y')}</strong></p>

  <div>
    <div class="stat"><div class="stat-number">{drives_count}</div><div class="stat-label">Drives</div></div>
    <div class="stat"><div class="stat-number">{total}</div><div class="stat-label">Applications</div></div>
    <div class="stat"><div class="stat-number">{shortlisted}</div><div class="stat-label">Shortlisted</div></div>
    <div class="stat"><div class="stat-number">{selected}</div><div class="stat-label">Selected</div></div>
    <div class="stat"><div class="stat-number">{rejected}</div><div class="stat-label">Rejected</div></div>
  </div>

  <table>
    <tr><th>Metric</th><th>Count</th></tr>
    <tr><td>Drives this month</td><td>{drives_count}</td></tr>
    <tr><td>Total applications</td><td>{total}</td></tr>
    <tr><td>Shortlisted</td><td>{shortlisted}</td></tr>
    <tr><td>Selected / Placed</td><td>{selected}</td></tr>
    <tr><td>Rejected</td><td>{rejected}</td></tr>
    <tr><td>Still pending</td><td>{total - shortlisted - selected - rejected}</td></tr>
  </table>
</body>
</html>
        """.strip()

        admin = User.query.filter_by(role='admin').first()
        if not admin:
            return 'No admin found.'

        try:
            msg = Message(
                subject=f'[PlaceMe] Monthly Report — {month_name}',
                recipients=[admin.email],
                html=html_body
            )
            mail.send(msg)
            print(f'[Monthly Report] Sent to {admin.email}')
            return f'Report sent to {admin.email}'
        except Exception as e:
            print(f'[Monthly Report] Failed: {e}')
            return f'Error: {e}'
