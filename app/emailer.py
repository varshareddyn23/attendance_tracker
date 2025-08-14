# app/emailer.py

import requests
from flask_mail import Message
from flask import url_for
from .extensions import mail
from .models import Supervisor

# Your test email for development
TEST_EMAIL = "adikanishka06@gmail.com"


def get_base_url():
    """
    Detects ngrok public URL if running, otherwise defaults to localhost:5000.
    """
    try:
        resp = requests.get("http://127.0.0.1:4040/api/tunnels")
        tunnels = resp.json().get("tunnels", [])
        for tunnel in tunnels:
            if tunnel["proto"] == "https":
                return tunnel["public_url"]
    except Exception:
        pass
    return "http://localhost:5000"


def send_attendance_emails(app):
    with app.app_context():
        supervisors = Supervisor.query.all()

        # Dynamically set base URL (ngrok or localhost)
        base_url = get_base_url()

        for supervisor in supervisors:
            if not supervisor.token:
                continue

            # Generate attendance link using base_url instead of SERVER_NAME
            link = f"{base_url}{url_for('views.mark_attendance', token=supervisor.token)}"

            # ✅ If in debug mode, override recipient to test email
            recipient = TEST_EMAIL if app.debug else supervisor.email

            msg = Message(
                subject="📝 Weekly Attendance Link",
                sender=app.config['MAIL_USERNAME'],
                recipients=[recipient]
            )
            msg.body = f"Hello {supervisor.name},\n\nPlease mark attendance here: {link}\n\nThank you."
            
            try:
                mail.send(msg)
                print(f"📧 Email sent to {recipient} with link: {link}")
            except Exception as e:
                print(f"❌ Failed to send to {recipient}: {e}")
