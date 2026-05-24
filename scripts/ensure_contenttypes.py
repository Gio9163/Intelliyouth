#!/usr/bin/env python
import os
import django
import traceback
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'intelliyouth.settings')
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    django.setup()
    from django.apps import apps
    from django.contrib.contenttypes.models import ContentType
    from django.contrib.auth.management import create_permissions

    for app in apps.get_app_configs():
        try:
            for model in app.get_models():
                opts = model._meta
                try:
                    ContentType.objects.get_or_create(
                        app_label=opts.app_label,
                        model=opts.model_name,
                        defaults={'name': str(opts.verbose_name)}
                    )
                except Exception:
                    # ignore per-model failures
                    pass
            # ensure auth permissions for the app
            try:
                create_permissions(app, verbosity=0)
            except Exception:
                pass
        except Exception:
            # per-app failure should not stop overall run
            traceback.print_exc()
    print('ContentType and permissions ensure script completed')
except Exception:
    traceback.print_exc()
    print('Failed to run ensure script')
