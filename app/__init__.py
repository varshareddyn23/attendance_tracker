# app/__init__.py
from flask import Flask
from .models import db
from .extensions import mail
from flask_apscheduler import APScheduler
from .emailer import send_attendance_emails

scheduler = APScheduler()

def create_app():
    app = Flask(__name__)
    app.config.from_object('config')

    db.init_app(app)
    mail.init_app(app)
    scheduler.init_app(app)

    with app.app_context():
        from . import routes
        app.register_blueprint(routes.views)
        db.create_all()

        # ✅ Test mode: run every 30 seconds (for real use: use cron as shown below)
        scheduler.add_job(
            id='weekly_email_job',
            func=lambda: send_attendance_emails(app),
            trigger='interval',
            seconds=30
        )

        scheduler.start()

    return app












