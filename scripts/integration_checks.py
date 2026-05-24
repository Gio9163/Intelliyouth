#!/usr/bin/env python
import os, sys, traceback
proj_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, proj_root)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'intelliyouth.settings')

try:
    import django
    django.setup()
    from django.contrib.auth import get_user_model
    from django.test import Client
    from core.models import Program, YouthProfile
    from core.recommendation_service import RecommendationService
    from django.db import transaction

    User = get_user_model()

    print('--- Integration checks start ---')

    # 1) Check admin add-user page as superuser
    client = Client()
    try:
        admin_user = User.objects.filter(username='devadmin').first()
        if not admin_user:
            admin_user = User.objects.create_superuser('devadmin', 'devadmin@example.com', 'ChangeMe123!')
            print('Created devadmin for tests')
        client.force_login(admin_user)
        resp = client.get('/admin/auth/user/add/')
        print('Admin add-user page status:', resp.status_code)
        if resp.status_code != 200:
            print('Admin add-user page returned non-200; length:', len(resp.content))
        else:
            print('Admin add-user page loaded OK')
    except Exception as e:
        print('Admin page check failed:', e)
        traceback.print_exc()

    # 2) Ensure there is at least one Program
    program, created = Program.objects.get_or_create(
        name='Integration Test Program',
        defaults={
            'category': 'TRAINING',
            'description': 'Auto-created program for integration checks',
            'created_by': admin_user,
            'status': 'ACTIVE'
        }
    )
    print('Program id:', program.id, 'created:', created)

    # 3) Create a sample youth
    youth = YouthProfile.objects.create(
        first_name='Test', last_name='Youth', birth_date=None, age=20,
        education='HIGH_SCHOOL', occupation='STUDENT', monthly_income=0
    )
    print('Created youth id:', youth.id)

    # 4) Run recommendation service
    try:
        svc = RecommendationService()
        recs = svc.generate_recommendations(youth, limit=5)
        print('Recommendations generated:', len(recs))
        for r in recs[:3]:
            print('-', r['program'].name, r['match_score'], r['reasons'])
    except Exception as e:
        print('Recommendation generation failed:', e)
        traceback.print_exc()

    # 5) Render program detail page
    try:
        client = Client()
        resp = client.get(f'/programs/{program.id}/')
        print('Program detail GET', resp.status_code)
        if resp.status_code != 200:
            print('Program detail failed; content snippet:', resp.content[:200])
    except Exception as e:
        print('Program detail rendering failed:', e)
        traceback.print_exc()

    # 6) Attempt to delete youth (catch DB errors)
    try:
        with transaction.atomic():
            youth_id = youth.id
            youth.delete()
            print('Youth deleted:', youth_id)
    except Exception as e:
        print('Error deleting youth:', repr(e))
        traceback.print_exc()

    print('--- Integration checks complete ---')

except Exception:
    traceback.print_exc()
    print('Failed to run integration checks')
