#!/usr/bin/env python
import os, sys, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE','intelliyouth.settings')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    django.setup()
    from django.contrib.auth import get_user_model
    User = get_user_model()
    username = 'devadmin'
    if not User.objects.filter(username=username).exists():
        User.objects.create_superuser(username, 'devadmin@example.com', 'ChangeMe123!')
        print('Created superuser devadmin')
    else:
        print('Superuser already exists')
except Exception as e:
    print('Failed to create admin:', e)
    raise
