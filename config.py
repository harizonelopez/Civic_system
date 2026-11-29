import ssl
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode
import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY")
    if not SECRET_KEY:
        if os.getenv("FLASK_ENV", "development").lower() == "development":
            SECRET_KEY = "dev-key-change-before-production"
        else:
            raise RuntimeError("SECRET_KEY must be set outside development.")

    # Database configuration
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///civic_system.db")
    
    if DATABASE_URL.startswith(("postgres://", "postgresql://")):
        DATABASE_URL = DATABASE_URL.replace(
            "postgres://",
            "postgresql+pg8000://",
            1
        ) if DATABASE_URL.startswith("postgres://") else DATABASE_URL.replace(
            "postgresql://",
            "postgresql+pg8000://",
            1
        )

        parsed_url = urlsplit(DATABASE_URL)

        query_params = dict(parse_qsl(parsed_url.query))
        query_params.pop("sslmode", None)
        query_params.pop("channel_binding", None)

        DATABASE_URL = urlunsplit((
            parsed_url.scheme,
            parsed_url.netloc,
            parsed_url.path,
            urlencode(query_params),
            parsed_url.fragment
        ))

        SQLALCHEMY_ENGINE_OPTIONS = {
            "connect_args": {
                "ssl_context": ssl.create_default_context()
            }
        }

    SQLALCHEMY_DATABASE_URI = DATABASE_URL
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Session security
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = (
        os.getenv("SESSION_COOKIE_SECURE", "False").lower() == "true"
    )

    # Authentication
    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_SAMESITE = "Lax"
    REMEMBER_COOKIE_SECURE = SESSION_COOKIE_SECURE

    PERMANENT_SESSION_LIFETIME = timedelta(hours=2)
    REMEMBER_COOKIE_DURATION = timedelta(days=7)

    # Request protection
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = 3600
