import os
import sys
import environ
from pathlib import Path
from csp.constants import NONCE

# ==============================================================================
# ENVIRONMENT CONFIGURATION
# ==============================================================================
# Initialize django-environ. This helps manage environment variables gracefully.
# Here, we specify that the DEBUG variable should be cast to a boolean and
# will default to False if not found in the environment.
env = environ.Env(
    DEBUG=(bool, False)
)

# Define the project's base directory (the folder containing manage.py).
# `Path(__file__).resolve()` gets the path to this settings.py file.
# `.parent.parent` moves up two levels to the project root.
BASE_DIR = Path(__file__).resolve().parent.parent

# Instruct django-environ to read the .env file located in the project's root.
# This loads the key-value pairs from the file into the environment, making them
# accessible via `env('VARIABLE_NAME')`.
environ.Env.read_env(os.path.join(BASE_DIR, '.env'))


# ==============================================================================
# CORE DJANGO SETTINGS
# ==============================================================================
# The secret key for cryptographic signing. Loaded from the .env file for security.
# This app will not start if the key is missing.
SECRET_KEY = env('SECRET_KEY')

# Debug mode. Loaded from .env (e.g., DEBUG=True).
# Crucially, this should ALWAYS be False in a production environment.
DEBUG = env("DEBUG")

# A list of host/domain names that this Django site can serve.
# This is a security measure to prevent HTTP Host header attacks.
ALLOWED_HOSTS = env.list('ALLOWED_HOSTS', default=['localhost', '[::1]', '127.0.0.1'])
if os.environ.get('VERCEL'):
    for vercel_host in (
        'johnrmolina.vercel.app',
        os.environ.get('VERCEL_URL'),
        os.environ.get('VERCEL_PROJECT_PRODUCTION_URL'),
        os.environ.get('VERCEL_BRANCH_URL'),
    ):
        if vercel_host and vercel_host not in ALLOWED_HOSTS:
            ALLOWED_HOSTS.append(vercel_host)


# ==============================================================================
# APPLICATIONS AND MIDDLEWARE
# ==============================================================================
# A list of all Django applications activated in this project.
INSTALLED_APPS = [
    # Third-party apps - generally loaded first
    "webpack_loader",

    # Your project's local apps
    "django_portion.apps.DjangoPortionConfig",
    "frontend.apps.FrontendConfig",

    # Core Django apps
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "whitenoise.runserver_nostatic",  # Makes `runserver` behave like production for static files
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.postgres",

    # More third-party apps
    "taggit",
    "rest_framework",
    "tailwind",
    "corsheaders",
    "captcha",
    "csp",
    "axes",

    # Your local theme app
    "theme",

    # Wagtail CMS apps
    'wagtail.contrib.forms',
    'wagtail.contrib.redirects',
    'wagtail.embeds',
    'wagtail.sites',
    'wagtail.users',
    'wagtail.snippets',
    'wagtail.documents',
    'wagtail.images',
    'wagtail.search',
    'wagtail.admin',
    'wagtail',
    'modelcluster',

    # Your Wagtail blog app
    'blog',
]

if DEBUG:
    INSTALLED_APPS.append("django_browser_reload")

# Middleware processes requests and responses globally. The order is critical.
MIDDLEWARE = [
    # Handles Cross-Origin Resource Sharing (CORS) headers. Should be high up.
    "corsheaders.middleware.CorsMiddleware",
    # Adds several security enhancements. Should be near the top.
    "django.middleware.security.SecurityMiddleware",
    # Serves static files efficiently in production. Placed after SecurityMiddleware.
    "whitenoise.middleware.WhiteNoiseMiddleware",
    # Manages user sessions across requests.
    "django.contrib.sessions.middleware.SessionMiddleware",
    # Adds common headers and handles other basic web tasks.
    "django.middleware.common.CommonMiddleware",
    # Adds protection against Cross-Site Request Forgery.
    "django.middleware.csrf.CsrfViewMiddleware",
    # assocaites users with requests using sessions.
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    # AxesMiddleware should be after AuthenticationMiddleware
    "axes.middleware.AxesMiddleware",
    # Enables cookie- and session-based messaging.
    "django.contrib.messages.middleware.MessageMiddleware",
    # Protects against clickjacking by using the X-Frame-Options header.
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    # Middleware for Content Security Policy.
    "csp.middleware.CSPMiddleware",
]

if DEBUG:
    MIDDLEWARE.append("django_browser_reload.middleware.BrowserReloadMiddleware")

AUTHENTICATION_BACKENDS = [
    # AxesStandaloneBackend should be first to keep track of failed logins
    'axes.backends.AxesStandaloneBackend',
    # Django ModelBackend is the default
    'django.contrib.auth.backends.ModelBackend',
]

# Axes Configuration
AXES_FAILURE_LIMIT = 5  # Lock out after 5 attempts
AXES_COOLOFF_TIME = 1  # Wait 1 hour before trying again
AXES_LOCKOUT_TEMPLATE = None  # Use default lockout page
AXES_RESET_ON_SUCCESS = True  # Reset failure counter on successful login

# The root URL configuration module for the project.
ROOT_URLCONF = "portfolio.urls"

# Configuration for Django's template engine.
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / 'templates'],  # A project-level directory for templates
        "APP_DIRS": True,  # Looks for templates inside individual app directories
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "django.template.context_processors.media",
            ],
        },
    },
]

# The entry-point for WSGI-compatible web servers to serve your project.
WSGI_APPLICATION = "portfolio.wsgi.application"


# ==============================================================================
# DATABASE
# ==============================================================================
# Database configuration. This example uses SQLite, which is file-based.
# For production, you would typically use a DATABASE_URL from your .env file.
DATABASES = {
    "default": env.db(
        "DATABASE_URL",
        default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
    )
}


# ==============================================================================
# AUTHENTICATION AND PASSWORDS
# ==============================================================================
# A list of validators used to check the strength of users' passwords.
# https://docs.djangoproject.com/en/5.0/ref/settings/#auth-password-validators
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]


# ==============================================================================
# INTERNATIONALIZATION (I18N)
# ==============================================================================
# https://docs.djangoproject.com/en/5.0/topics/i18n/
LANGUAGE_CODE = "en-us"
# NOTE: It's best practice to use "UTC" for TIME_ZONE to store all data consistently.
# The server can then convert to the user's local time zone for display.
TIME_ZONE = "America/New_York"
USE_I18N = True  # Enable Django's translation system.
USE_TZ = True  # Makes Django's datetimes timezone-aware.


# ==============================================================================
# STATIC AND MEDIA FILES
# ==============================================================================
# URL to use when referring to static files (CSS, JavaScript, Images).
STATIC_URL = "/static/"
# The absolute path to the directory where `collectstatic` will gather all static files
# for deployment. WhiteNoise uses this directory in production.
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
# The storage backend for static files, configured for WhiteNoise's compression.
STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": (
            "whitenoise.storage.CompressedStaticFilesStorage"
            if os.environ.get("VERCEL") or DEBUG or "test" in sys.argv
            else "whitenoise.storage.CompressedManifestStaticFilesStorage"
        ),
    },
}

# The absolute filesystem path to the directory for user-uploaded files.
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')
# The public URL for handling files stored in MEDIA_ROOT.
MEDIA_URL = '/media/'


# ==============================================================================
# MISCELLANEOUS CORE SETTINGS
# ==============================================================================
# The default primary key field type for new models.
# https://docs.djangoproject.com/en/5.0/ref/settings/#default-auto-field
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


# ==============================================================================
# THIRD-PARTY APP CONFIGURATION
# ==============================================================================
# Configuration for caching. This setup uses Memcached.
if os.environ.get("VERCEL"):
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        },
        "cache-for-ratelimiting": {
            "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        },
    }
else:
    CACHES = {
        # The default cache backend for general use.
        "default": {
            "BACKEND": "django.core.cache.backends.memcached.PyMemcacheCache",
            "LOCATION": "127.0.0.1:11211",
            "OPTIONS": {
                "no_delay": True,
                "ignore_exc": True,
                "max_pool_size": 4,
                "use_pooling": True,
            },
        },
        # A separate cache configuration specifically for rate-limiting.
        'cache-for-ratelimiting': {
            "BACKEND": "django.core.cache.backends.memcached.PyMemcacheCache",
            "LOCATION": "127.0.0.1:11211",
            "OPTIONS": {
                "no_delay": True,
                "ignore_exc": True,
                "max_pool_size": 4,
                "use_pooling": True,
            },
        },
    }

# Tells the `django-ratelimit` app to use the specific cache alias defined above.
RATELIMIT_USE_CACHE = 'cache-for-ratelimiting'

# Tells the `django-tailwind` app which app contains the theme and tailwind assets.
TAILWIND_APP_NAME = 'theme'

# A list of IP addresses that are considered "internal", used by tools
# like the Django Debug Toolbar to determine if they should be shown.
INTERNAL_IPS = [
    "127.0.0.1",
]

# A list of origins (scheme, host, port) that are allowed to make cross-site
# HTTP requests to this server.
CORS_ALLOWED_ORIGINS = [
    "http://127.0.0.1:8000",
]

# A list of origins that are trusted for CSRF purposes, necessary when your
# frontend and backend are on different subdomains or ports.
CSRF_TRUSTED_ORIGINS = env.list(
    'CSRF_TRUSTED_ORIGINS',
    default=[
        "http://127.0.0.1:3000",
        "https://johnrmolina.vercel.app",
    ],
)
if os.environ.get('VERCEL'):
    for vercel_host in (
        os.environ.get('VERCEL_URL'),
        os.environ.get('VERCEL_PROJECT_PRODUCTION_URL'),
        os.environ.get('VERCEL_BRANCH_URL'),
    ):
        if vercel_host:
            origin = f"https://{vercel_host}"
            if origin not in CSRF_TRUSTED_ORIGINS:
                CSRF_TRUSTED_ORIGINS.append(origin)

# Configuration for `django-webpack-loader` to find the stats file generated
# by Webpack, which maps bundle names to their actual output files.
WEBPACK_LOADER = {
    "DEFAULT": {
        "BUNDLE_DIR_NAME": "frontend/",
        "STATS_FILE": env(
            "WEBPACK_STATS_FILE",
            default=os.path.join(
                BASE_DIR, "frontend/static/frontend/webpack-stats.json"
            ),
        ),
    }
}

# Sets the image size for `django-simple-captcha`.
CAPTCHA_IMAGE_SIZE = (100, 60)  # Width x Height in pixels

# Email Configuration
EMAIL_BACKEND = env(
    "EMAIL_BACKEND",
    default=(
        "django.core.mail.backends.console.EmailBackend"
        if DEBUG
        else "django.core.mail.backends.smtp.EmailBackend"
    ),
)
EMAIL_HOST = env("EMAIL_HOST", default="")
EMAIL_PORT = env.int("EMAIL_PORT", default=587)
EMAIL_USE_TLS = env.bool("EMAIL_USE_TLS", default=True)
EMAIL_HOST_USER = env("EMAIL_HOST_USER", default="")
EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD", default="")
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", default="noreply@johnrmolina.vercel.app")
CONTACT_EMAIL = env("CONTACT_EMAIL", default="jrm90@me.com")


# ==============================================================================
# SECURITY SETTINGS
# ==============================================================================
# Admin URL prefixes (override in production with random slugs)
DJANGO_ADMIN_URL = env("DJANGO_ADMIN_URL", default="dashboard").strip("/") + "/"
WAGTAIL_ADMIN_URL = env("WAGTAIL_ADMIN_URL", default="portal").strip("/") + "/"

# Configuration for Content Security Policy (CSP).
# Enhances security by specifying which dynamic resources are allowed to load.
CONTENT_SECURITY_POLICY = {
    "DIRECTIVES": {
        "default-src": ["'self'"],
        # Webpack's style-loader and react-slick inject runtime styles.
        "style-src": ["'self'", "'unsafe-inline'", "https://fonts.googleapis.com"],
        "script-src": ["'self'", NONCE],
        "connect-src": ["'self'"],
        "font-src": ["'self'", "data:", "https://fonts.gstatic.com"],
        "img-src": ["'self'", "data:"],
        "object-src": ["'none'"],
        "base-uri": ["'self'"],
        "form-action": ["'self'"],
        "frame-ancestors": ["'none'"],
    },
    "INCLUDE_NONCE_IN": ["script-src"],
    # Wagtail and Django admin templates include framework-owned inline scripts.
    # Keep the strict public policy from breaking authenticated administration.
    "EXCLUDE_URL_PREFIXES": [f"/{WAGTAIL_ADMIN_URL}", f"/{DJANGO_ADMIN_URL}"],
}

# Enables the browser's built-in XSS protection.
SECURE_BROWSER_XSS_FILTER = True
# Prevents the site from being rendered in an iframe to mitigate clickjacking attacks.
X_FRAME_OPTIONS = 'DENY'
# Prevents the browser from misinterpreting files' content types.
SECURE_CONTENT_TYPE_NOSNIFF = True
X_CONTENT_TYPE_OPTIONS = 'nosniff'

# Session and Cookie Security
SESSION_COOKIE_HTTPONLY = True
SESSION_EXPIRE_AT_BROWSER_CLOSE = True  # Logout when browser closes
SESSION_COOKIE_AGE = 3600  # Logout after 1 hour of inactivity
CSRF_COOKIE_HTTPONLY = False  # Must be False for some JS frameworks, but we'll keep it default
CSRF_USE_SESSIONS = True  # Store CSRF token in session instead of cookie for extra security

# Security headers for controlling information sharing and resource loading
SECURE_REFERRER_POLICY = "same-origin"
SECURE_CROSS_ORIGIN_OPENER_POLICY = "same-origin"

# Sets how long the browser should cache static files served by WhiteNoise (in seconds).
WHITENOISE_MAX_AGE = 31536000  # One year

# Wagtail-specific settings
WAGTAIL_SITE_NAME = "Your Portfolio"

if env("DEBUG"):
    WAGTAILADMIN_BASE_URL = "http://127.0.0.1:8000"
else:
    WAGTAILADMIN_BASE_URL = env("WAGTAILADMIN_BASE_URL", default="https://johnrmolina.vercel.app")

# Wagtail image upload limits
WAGTAILIMAGES_MAX_UPLOAD_SIZE = 5242880  # 5 MB
WAGTAILIMAGES_MAX_IMAGE_PIXELS = 12000000  # 12 MP

# Wagtail document upload limits
WAGTAILDOCS_MAX_UPLOAD_SIZE = 10485760  # 10 MB

# Search configuration
WAGTAIL_SEARCH_BACKEND = 'wagtail.search.backends.database'

# Redirect configuration
WAGTAIL_REDIRECT_GENERATION_ENABLED = True
WAGTAIL_REDIRECT_FALLBACK_TO_SITEMAP = True
WAGTAIL_REDIRECT_SITE = True

# Snippets configuration
WAGTAIL_SNIPPETS_ENABLED = True

# --- PRODUCTION-ONLY SETTINGS ---
# The settings in this block are only activated when DEBUG is False.
# This prevents them from causing issues in local development (like HTTPS redirects).
if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    # Tells the browser to only send the CSRF cookie over HTTPS connections.
    CSRF_COOKIE_SECURE = True
    # Tells the browser to only send the session cookie over HTTPS connections.
    SESSION_COOKIE_SECURE = True
    # Redirects all non-HTTPS requests to HTTPS.
    SECURE_SSL_REDIRECT = True
    # Enables HTTP Strict Transport Security (HSTS), telling browsers to always use HTTPS.
    SECURE_HSTS_SECONDS = 31536000  # 1 year
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True

    # An optimization for WhiteNoise in production.
    WHITENOISE_USE_FINDERS = bool(os.environ.get("VERCEL"))
