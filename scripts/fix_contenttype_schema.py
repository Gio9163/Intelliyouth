#!/usr/bin/env python
import os
import django
import traceback
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'intelliyouth.settings')
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    django.setup()
    from django.db import connection
    with connection.cursor() as cursor:
        try:
            cursor.execute("ALTER TABLE django_content_type MODIFY COLUMN name varchar(255) NOT NULL DEFAULT '';")
            print('Updated django_content_type.name column to NOT NULL DEFAULT ""')
        except Exception as e:
            print('ALTER TABLE failed:', e)
            traceback.print_exc()
except Exception:
    traceback.print_exc()
    print('Failed to run schema fix script')
