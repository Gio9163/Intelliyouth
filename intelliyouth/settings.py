"""
Django settings for intelliyouth project.
"""
from pathlib import Path
import os

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = 'django-insecure-intelliyouth-ai-system-2025-secret-key'

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

ALLOWED_HOSTS = ['127.0.0.1', 'localhost', 'testserver', '*']

# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'core',  # Your custom app
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'intelliyouth.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [os.path.join(BASE_DIR, 'templates')],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'intelliyouth.wsgi.application'

# Database configuration
# Default is MySQL but a lightweight SQLite fallback is available for local development
USE_SQLITE = os.environ.get('INTELLIYOUTH_USE_SQLITE', '0') == '1'
DB_ENGINE = os.environ.get('INTELLIYOUTH_DB_ENGINE', 'django.db.backends.mysql')

if USE_SQLITE or DB_ENGINE == 'django.db.backends.sqlite3':
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': os.environ.get('INTELLIYOUTH_SQLITE_PATH', os.path.join(BASE_DIR, 'db.sqlite3')),
        }
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.mysql',
            'NAME': os.environ.get('INTELLIYOUTH_DB_NAME', 'intelliyouth_db1'),
            'USER': os.environ.get('INTELLIYOUTH_DB_USER', 'root'),
            'PASSWORD': os.environ.get('INTELLIYOUTH_DB_PASSWORD', ''),
            'HOST': os.environ.get('INTELLIYOUTH_DB_HOST', '127.0.0.1'),
            'PORT': os.environ.get('INTELLIYOUTH_DB_PORT', '3306'),
            'OPTIONS': {
                'charset': 'utf8mb4',
                'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
            },
            'CONN_MAX_AGE': 0,
        }
    }

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# Internationalization
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# Static files (CSS, JavaScript, Images)
STATIC_URL = '/static/'
STATICFILES_DIRS = [os.path.join(BASE_DIR, 'static')]
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')

# Media files
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

# Default primary key field type
# Use AutoField to match existing database integer primary keys
DEFAULT_AUTO_FIELD = 'django.db.models.AutoField'

# Disable strict version checks (XAMPP uses MariaDB 10.4)
# We'll patch this at runtime in __init__.py
import warnings
warnings.filterwarnings('ignore', category=DeprecationWarning)

# Login URLs
LOGIN_URL = '/'
LOGIN_REDIRECT_URL = '/dashboard/'
LOGOUT_REDIRECT_URL = '/'

# Monkeypatch: work around Python 3.14 + Django 4.x Context.copy() issue
# This ensures the template context can be copied safely when running under
# Python 3.14 with older Django versions that call `super().__copy__()`.
try:
    from django.template.context import Context
    import copy as _copy

    def _context_copy_compat(self):
        """Return a shallow copy of the Context that preserves the dicts stack.

        This replaces/dodges an incompatibility observed when running Django 4.x
        on Python 3.14 where `super().__copy__()` may not behave as expected.
        """
        # Create a plain instance of the same class without calling __init__
        cls = self.__class__
        duplicate = object.__new__(cls)

        # Copy attributes — ensure dicts is a shallow copy of the stack
        for k, v in getattr(self, '__dict__', {}).items():
            if k == 'dicts' and isinstance(v, list):
                try:
                    duplicate.dicts = list(v)
                except Exception:
                    duplicate.dicts = [d.copy() if isinstance(d, dict) else d for d in v]
            else:
                try:
                    setattr(duplicate, k, _copy.copy(v))
                except Exception:
                    setattr(duplicate, k, v)

        return duplicate

    # Only overwrite if it seems necessary / not already compatible
    if not hasattr(Context, '__copy__') or getattr(Context.__copy__, '_patched_by_intelliyouth', False) is False:
        _context_copy_compat._patched_by_intelliyouth = True
        Context.__copy__ = _context_copy_compat
except Exception:
    # If anything goes wrong here, don't block startup — Django will raise
    # the original error later, and user will see the normal traceback.
    pass