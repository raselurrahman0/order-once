import os
from pathlib import Path

import pymysql

pymysql.install_as_MySQLdb()  # pure Python driver: installs on Windows and Linux hosts
BASE_DIR = Path(__file__).resolve().parent.parent
SECRET_KEY = os.getenv("SECRET_KEY", "local-demo-only")
DEBUG = os.getenv("DEBUG", "1") == "1"
ALLOWED_HOSTS = ["127.0.0.1", "localhost"]
if os.getenv("RENDER_EXTERNAL_HOSTNAME"):
    ALLOWED_HOSTS.append(os.environ["RENDER_EXTERNAL_HOSTNAME"])
INSTALLED_APPS = ["orders"]
MIDDLEWARE = [
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.middleware.common.CommonMiddleware",
]
ROOT_URLCONF = "config.urls"
# Put your MySQL password in the DB_PASSWORD environment variable, or edit the default here.
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": os.getenv("DB_NAME", "order_once"),
        "USER": os.getenv("DB_USER", "root"),
        "PASSWORD": os.getenv("DB_PASSWORD", ""),
        "HOST": os.getenv("DB_HOST", "127.0.0.1"),
        "PORT": os.getenv("DB_PORT", "3306"),
        "OPTIONS": {"charset": "utf8mb4"},
    }
}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
USE_TZ = True

# Hosted databases such as TiDB Cloud require an encrypted connection.
if os.getenv("DB_SSL") == "1":
    DATABASES["default"]["OPTIONS"]["ssl"] = {"ca": "/etc/ssl/certs/ca-certificates.crt"}
    DATABASES["default"]["OPTIONS"]["ssl_verify_identity"] = True

# In production Django also serves the built React page.
DIST = BASE_DIR.parent / "frontend" / "dist"
if DIST.exists():
    WHITENOISE_ROOT = DIST
    WHITENOISE_INDEX_FILE = True
