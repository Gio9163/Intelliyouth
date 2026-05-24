import os
import django
import sys

# Ensure project root is on sys.path so Django settings package can be imported
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'intelliyouth.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

USERNAME = os.environ.get('INTELLIYOUTH_ADMIN_USER', 'admin')
PASSWORD = os.environ.get('INTELLIYOUTH_ADMIN_PASSWORD', 'admin123')
EMAIL = os.environ.get('INTELLIYOUTH_ADMIN_EMAIL', 'admin@example.com')

def main():
    if User.objects.filter(username=USERNAME).exists():
        print('Superuser already exists:', USERNAME)
        return
    User.objects.create_superuser(username=USERNAME, email=EMAIL, password=PASSWORD)
    print('Created superuser:', USERNAME)

if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print('Failed to create superuser:', e)
        sys.exit(1)
