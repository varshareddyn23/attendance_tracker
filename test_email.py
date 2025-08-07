# test_email.py
from app import create_app
from app.emailer import send_attendance_emails

app = create_app()

with app.app_context():
    send_attendance_emails(app)
