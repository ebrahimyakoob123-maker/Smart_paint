import os
import mysql.connector

# ---------- Database Configuration ----------
DB_CONFIG = {
    "host": os.environ.get("DB_HOST", "localhost"),
    "user": os.environ.get("DB_USER", "root"),
    "password": os.environ.get("DB_PASSWORD", ""),
    "database": os.environ.get("DB_NAME", "smart_paint"),
}

# ---------- Session Secret Key ----------
SECRET_KEY = os.environ.get("SECRET_KEY", "change-this-to-a-long-random-string-123456")

# ---------- Email Configuration ----------
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SMTP_USER = os.environ.get("SMTP_USER", "your-email@gmail.com")
SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD", "")
ADMIN_EMAIL = os.environ.get("ADMIN_EMAIL", "smartpaint.project@gmail.com")

# ---------- Business Owner Details (Shown in PDF) ----------
OWNER_NAME = os.environ.get("OWNER_NAME", "Smart Paint")
OWNER_PHONE = os.environ.get("OWNER_PHONE", "01000000000")
OWNER_EMAIL = os.environ.get("OWNER_EMAIL", "smartpaint.project@gmail.com")


def get_db():
    """Return a new database connection."""
    return mysql.connector.connect(**DB_CONFIG)
