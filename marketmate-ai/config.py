import os
import tempfile
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env", override=True)
IS_VERCEL = bool(os.environ.get("VERCEL") or os.environ.get("VERCEL_ENV"))
TMP_DIR = Path(tempfile.gettempdir())


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-marketmate-secret-change-in-prod")
    FLASK_PORT = int(os.environ.get("FLASK_PORT", 5000))
    IS_VERCEL = IS_VERCEL

    # Database settings
    DB_BACKEND = os.environ.get("DB_BACKEND", "mysql").lower()
    MYSQL_HOST = os.environ.get("MYSQL_HOST", "127.0.0.1")
    MYSQL_PORT = int(os.environ.get("MYSQL_PORT", 3306))
    MYSQL_USER = os.environ.get("MYSQL_USER", "root")
    MYSQL_PASSWORD = os.environ.get("MYSQL_PASSWORD", "")
    MYSQL_DATABASE = os.environ.get("MYSQL_DATABASE", "marketmate_ai")
    SQLITE_PATH = str(TMP_DIR / "marketmate_local.db") if IS_VERCEL else str(BASE_DIR / "database" / "marketmate_local.db")

    # File uploads (business logos / product images)
    UPLOAD_FOLDER = str(TMP_DIR / "marketmate_uploads") if IS_VERCEL else str(BASE_DIR / "static" / "images" / "uploads")
    MAX_CONTENT_LENGTH = 4 * 1024 * 1024  # 4 MB
    ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "svg"}

    # Gemini AI (server-side only)
    GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
    GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash").strip()
    GEMINI_TIMEOUT = int(os.environ.get("GEMINI_TIMEOUT", 25))
    ENABLE_DEMO_FALLBACK = os.environ.get("ENABLE_DEMO_FALLBACK", "true").lower() in ("1", "true", "yes")
