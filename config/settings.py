import json
import os
import secrets

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_env():
    path = os.path.join(BASE_DIR, ".env")
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip().strip("\"'"))


load_env()

SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
MAX_CONTENT_LENGTH = 5 * 1024 * 1024
UPLOAD_ROOT = os.path.join(BASE_DIR, "static", "uploads", "evolucao")
LOCAL_DB = os.environ.get("DATABASE_JSON", os.path.join(BASE_DIR, "data", "collections.json"))
ALLOWED_IMAGE_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}


def firebase_credentials():
    raw = os.environ.get("FIREBASE_CREDENTIALS_JSON", "").strip()
    if not raw:
        return None
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return None
