#!/usr/bin/env python
"""
Standalone script to check Django system status and run migrations
"""
import os
import sys
import django
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Set Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'intelliyouth.settings')

# Setup Django
try:
    django.setup()
    print("✓ Django setup successful")
except Exception as e:
    print(f"✗ Django setup failed: {e}")
    sys.exit(1)

# Now import Django management commands
from django.core.management import call_command
from django.db import connection

# 1. Run system check
print("\n" + "="*60)
print("1. Running Django system checks...")
print("="*60)
try:
    call_command('check')
    print("✓ Django system checks passed")
except Exception as e:
    print(f"✗ Django system checks failed: {e}")

# 2. Show database connection info
print("\n" + "="*60)
print("2. Database connection info...")
print("="*60)
db_config = connection.settings_dict
print(f"Engine: {db_config.get('ENGINE')}")
print(f"Name: {db_config.get('NAME')}")
print(f"User: {db_config.get('USER')}")
print(f"Host: {db_config.get('HOST')}")
print(f"Port: {db_config.get('PORT')}")

# 3. Test database connectivity
print("\n" + "="*60)
print("3. Testing database connection...")
print("="*60)
try:
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
        print("✓ Database connection successful")
except Exception as e:
    print(f"✗ Database connection failed: {e}")
    print("Make sure MySQL is running and the database exists!")
    sys.exit(1)

# 4. Show migration status
print("\n" + "="*60)
print("4. Checking migrations status...")
print("="*60)
try:
    call_command('showmigrations', 'core')
except Exception as e:
    print(f"Error showing migrations: {e}")

# 5. Show migration plan
print("\n" + "="*60)
print("5. Migration plan to be applied...")
print("="*60)
try:
    call_command('migrate', '--plan')
except Exception as e:
    print(f"Error showing migration plan: {e}")

# 6. Apply migrations
print("\n" + "="*60)
print("6. Applying migrations...")
print("="*60)
try:
    call_command('migrate')
    print("✓ Migrations applied successfully")
except Exception as e:
    print(f"✗ Migration failed: {e}")
    sys.exit(1)

# 7. Final status check
print("\n" + "="*60)
print("7. Final status after migrations...")
print("="*60)
try:
    call_command('showmigrations', 'core')
    print("✓ All migrations complete")
except Exception as e:
    print(f"Error: {e}")

print("\n" + "="*60)
print("✓ SYSTEM READY TO LAUNCH")
print("="*60)
print("\nYou can now run the app with:")
print("  python manage.py runserver")
