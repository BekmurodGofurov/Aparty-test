"""Constants shared across the IAM Service."""

API_PREFIX = "/api/v1"

ACCESS_TOKEN_TYPE = "access"
ADMIN_SUBJECT = "admin"

# Cookies are sent only to the auth endpoints that need them.
AUTH_COOKIE_PATH = f"{API_PREFIX}/auth"
REFRESH_COOKIE = "refresh_token"
LOGIN_STATE_COOKIE = "tg_login_state"

MAX_PUBLIC_PROFILE_IDS = 100
MAX_PICTURE_URL_LENGTH = 500
ALLOWED_PICTURE_SCHEMES = ("http", "https")
