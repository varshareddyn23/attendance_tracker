import os
from dotenv import load_dotenv

# ✅ Load environment variables
load_dotenv()

# 🔐 Secret key for session management
SECRET_KEY = os.getenv("SECRET_KEY", "dev")

# ✅ Database config
SQLALCHEMY_DATABASE_URI = 'sqlite:///attendance.db'
SQLALCHEMY_TRACK_MODIFICATIONS = False
SCHEDULER_API_ENABLED = True

# ✅ Flask-Mail config (Gmail SMTP)
MAIL_SERVER = 'smtp.gmail.com'
MAIL_PORT = 587
MAIL_USE_TLS = True
MAIL_USERNAME = os.getenv("MAIL_USERNAME")  # e.g. 'your@gmail.com'
MAIL_PASSWORD = os.getenv("MAIL_PASSWORD")
MAIL_DEFAULT_SENDER = MAIL_USERNAME
MAIL_USE_SSL = False

# ✅ Fix for APScheduler + Flask URL generation
SERVER_NAME = "127.0.0.1:5000"   # 👈 This is the critical fix
APPLICATION_ROOT = "/"
PREFERRED_URL_SCHEME = "http"



