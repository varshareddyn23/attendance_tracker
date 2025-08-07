# app/emailer.py

from flask_mail import Message
from flask import url_for
from .extensions import mail   # ✅ FIXED: import from separate mail instance
from .models import Supervisor

def send_attendance_emails(app):
    with app.app_context():  # ✅ So it's safe for scheduler jobs
        supervisors = Supervisor.query.all()
        app.config['SERVER_NAME'] = 'localhost:5000' 
        for supervisor in supervisors:
            if not supervisor.token:
                continue

            # ✅ Generate secure attendance marking link
            link = url_for('views.mark_attendance', token=supervisor.token, _external=True)

            msg = Message(
                subject="📝 Weekly Attendance Link",
                sender=app.config['MAIL_USERNAME'],  # ✅ Using passed app directly
                recipients=[supervisor.email]
            )


