import os
from dotenv import load_dotenv

# Load variables from the .env file
load_dotenv()


class Config:
    # ── Security ───────────────────────────────────────────────
    # These secret keys are used to sign cookies and JWT tokens.
    # Always change these in production!
    SECRET_KEY     = os.getenv('SECRET_KEY', 'dev-secret-key')
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'dev-jwt-secret')

    # How long tokens stay valid
    JWT_ACCESS_TOKEN_EXPIRES  = 900       # 15 minutes
    JWT_REFRESH_TOKEN_EXPIRES = 604800    # 7 days

    # ── Database ───────────────────────────────────────────────
    # SQLite stores everything in a single file — great for beginners
    SQLALCHEMY_DATABASE_URI       = os.getenv('SQLALCHEMY_DATABASE_URI', 'sqlite:///placement.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False   # Suppress a deprecation warning

    # ── Caching ────────────────────────────────────────────────
    # SimpleCache = in-memory cache (no Redis needed)
    # Set CACHE_TYPE=RedisCache in .env when you have Redis running
    CACHE_TYPE          = os.getenv('CACHE_TYPE', 'SimpleCache')
    CACHE_REDIS_URL     = os.getenv('CACHE_REDIS_URL', 'redis://localhost:6379/1')
    CACHE_DEFAULT_TIMEOUT = 300   # seconds
    CACHE_THRESHOLD     = 500     # max items for SimpleCache

    # ── Celery (Background Jobs) ───────────────────────────────
    # Celery needs Redis as its message broker.
    # Jobs won't run without Redis, but the app still works.
    CELERY_BROKER_URL    = os.getenv('CELERY_BROKER_URL', 'redis://localhost:6379/2')
    CELERY_RESULT_BACKEND = os.getenv('CELERY_RESULT_BACKEND', 'redis://localhost:6379/3')

    # ── Email (Gmail SMTP) ─────────────────────────────────────
    MAIL_SERVER         = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
    MAIL_PORT           = int(os.getenv('MAIL_PORT', 587))
    MAIL_USE_TLS        = os.getenv('MAIL_USE_TLS', 'True') == 'True'
    MAIL_USERNAME       = os.getenv('MAIL_USERNAME', '')
    MAIL_PASSWORD       = os.getenv('MAIL_PASSWORD', '')
    MAIL_DEFAULT_SENDER = os.getenv('MAIL_DEFAULT_SENDER', '')

    # ── File Storage ───────────────────────────────────────────
    UPLOAD_FOLDER      = os.getenv('UPLOAD_FOLDER', 'uploads')   # student resumes
    EXPORT_FOLDER      = os.getenv('EXPORT_FOLDER', 'exports')   # CSV exports
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024   # 5 MB max file upload

    # ── Admin Account ──────────────────────────────────────────
    # This admin is created automatically in the database on first run.
    # There is no admin registration endpoint — admin only exists here.
    ADMIN_EMAIL    = os.getenv('ADMIN_EMAIL', 'admin@placement.com')
    ADMIN_PASSWORD = os.getenv('ADMIN_PASSWORD', 'Admin@123')
    ADMIN_USERNAME = os.getenv('ADMIN_USERNAME', 'admin')
