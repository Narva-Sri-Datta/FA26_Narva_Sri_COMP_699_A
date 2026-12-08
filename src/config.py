import os
import secrets
from dotenv import load_dotenv
from pathlib import Path
BASE_DIR=Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")
class Config:
    SECRET_KEY=os.environ.get("FLASK_SECRET_KEY", secrets.token_hex(32))
    DATABASE=os.environ.get("SERVICE_REQUEST_DB", str(BASE_DIR/"instance"/"local_service_connect.db"))
    TRAINING_DATA=str(BASE_DIR/"sample_training_data.csv")
    SESSION_COOKIE_HTTPONLY=True
    SESSION_COOKIE_SAMESITE="Lax"
    SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SECURE","0")=="1"
    MAX_CONTENT_LENGTH=2*1024*1024
