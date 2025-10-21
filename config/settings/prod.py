# config/settings/prod.py
from .base import *

DEBUG = False
# ex: ALLOWED_HOSTS = ["app.suaempresa.com"]
ALLOWED_HOSTS = env.list("ALLOWED_HOSTS", default=[])
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
CSRF_COOKIE_SECURE = True
SESSION_COOKIE_SECURE = True
