import os
import sys
import json
import pymysql
from datetime import datetime

# Ensure project root is importable
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'intelliyouth.settings')
import django
django.setup()

from django.db import transaction
from django.utils import timezone
from core.models import (
    YouthProfile, Program, AIModel, ProgramApplication, 
    IndividualRecommendation, PredictiveOutcome, BarangayOfficial
)
from django.contrib.auth.models import User

SRC_DB = os.environ.get('INTELLIYOUTH_SRC_DB', 'intelliyouth_db1')
SRC_USER = os.environ.get('INTELLIYOUTH_SRC_USER', 'root')
SRC_PASS = os.environ.get('INTELLIYOUTH_SRC_PASSWORD', '')
SRC_HOST = os.environ.get('INTELLIYOUTH_SRC_HOST', '127.0.0.1')
SRC_PORT = int(os.environ.get('INTELLIYOUTH_SRC_PORT', '3306'))

def parse_json_field(val):
    """Safely parse JSON fields."""
    if val is None:
        return None
    if isinstance(val, (dict, list)):
        return val
    try:
        return json.loads(val)
    except Exception:
        return val

def safe_datetime(val):
    """Convert datetime, handling naive datetimes."""
    if val is None:
        return None
    if isinstance(val, datetime):
        return timezone.make_aware(val) if timezone.is_naive(val) else val
    return val

def import_aimodels(conn):
    """Import AIModel records."""
    cur = conn.cursor()
    cur.execute('SELECT * FROM ai_models')
    rows = cur.fetchall()
    created = 0
    updated = 0
    for r in rows:
        obj, created_flag = AIModel.objects.update_or_create(
            name=r.get('name'),
            defaults={
                'version': r.get('version') or '1.0',
                'model_type': r.get('model_type') or 'RECOMMENDATION',
                'description': r.get('description') or '',
                'accuracy_score': float(r.get('accuracy_score') or 0.85),
                'precision_score': float(r.get('precision_score') or 0.82),
                'recall_score': float(r.get('recall_score') or 0.83),
                'f1_score': float(r.get('f1_score') or 0.84),
                'parameters': parse_json_field(r.get('parameters')) or {},
                'features_used': parse_json_field(r.get('features_used')) or [],
                'is_active': r.get('is_active', True),
            }
        )
        if created_flag:
            created += 1
        else:
            updated += 1
    print(f'AIModels: created={created}, updated={updated}')
    return created, updated

def import_programs(conn):
    """Import Program records."""
    cur = conn.cursor()
    cur.execute('SELECT * FROM programs')
    rows = cur.fetchall()
    created = 0
    updated = 0
    skipped = 0
    
    for r in rows:
        try:
            created_by_id = r.get('created_by_id')
            created_by = None
            if created_by_id:
                # Try to find user; if not, skip (avoid FK error)
                try:
                    created_by = User.objects.get(pk=created_by_id)
                except User.DoesNotExist:
                    pass
            
            obj, created_flag = Program.objects.update_or_create(
                id=r.get('id'),
                defaults={
                    'name': r.get('name') or 'Imported Program',
                    'category': r.get('category') or 'EDUCATION',
                    'description': r.get('description') or '',
                    'objectives': r.get('objectives') or '',
                    'eligibility_criteria': r.get('eligibility_criteria') or 'To be determined',
                    'duration': r.get('duration') or '',
                    'requirements': r.get('requirements') or '',
                    'benefits': r.get('benefits') or '',
                    'start_date': r.get('start_date'),
                    'end_date': r.get('end_date'),
                    'venue': r.get('venue') or '',
                    'schedule': r.get('schedule') or '',
                    'slot_limit': int(r.get('slot_limit') or 0),
                    'current_participants': int(r.get('current_participants') or 0),
                    'min_age': int(r.get('min_age') or 15),
                    'max_age': int(r.get('max_age') or 30),
                    'budget': float(r.get('budget') or 0),
                    'funding_source': r.get('funding_source') or '',
                    'status': r.get('status') or 'ACTIVE',
                    'created_by': created_by,
                    'target_demographics': parse_json_field(r.get('target_demographics')) or {},
                    'success_metrics': parse_json_field(r.get('success_metrics')) or {},
                }
            )
            if created_flag:
                created += 1
            else:
                updated += 1
        except Exception as e:
            skipped += 1
            print(f'  Warning: skipped program {r.get("id")}: {e}')
    
    print(f'Programs: created={created}, updated={updated}, skipped={skipped}')
    return created, updated, skipped

def import_program_applications(conn):
    """Import ProgramApplication records."""
    cur = conn.cursor()
    cur.execute('SELECT * FROM program_applications')
    rows = cur.fetchall()
    created = 0
    updated = 0
    skipped = 0
    
    for r in rows:
        try:
            youth_id = r.get('youth_id')
            program_id = r.get('program_id')
            processed_by_id = r.get('processed_by_id')
            
            # Resolve FKs
            youth = YouthProfile.objects.filter(pk=youth_id).first()
            program = Program.objects.filter(pk=program_id).first()
            processed_by = None
            if processed_by_id:
                processed_by = User.objects.filter(pk=processed_by_id).first()
            
            if not youth or not program:
                skipped += 1
                continue
            
            obj, created_flag = ProgramApplication.objects.update_or_create(
                id=r.get('id'),
                defaults={
                    'youth': youth,
                    'program': program,
                    'status': r.get('status') or 'PENDING',
                    'motivation_letter': r.get('motivation_letter') or '',
                    'documents_submitted': parse_json_field(r.get('documents_submitted')) or [],
                    'interview_score': float(r.get('interview_score')) if r.get('interview_score') else None,
                    'final_rating': float(r.get('final_rating')) if r.get('final_rating') else None,
                    'review_date': r.get('review_date'),
                    'approved_date': r.get('approved_date'),
                    'start_date': r.get('start_date'),
                    'completion_date': r.get('completion_date'),
                    'performance_rating': float(r.get('performance_rating')) if r.get('performance_rating') else None,
                    'certificate_issued': r.get('certificate_issued', False),
                    'employment_outcome': r.get('employment_outcome') or '',
                    'feedback': r.get('feedback') or '',
                    'processed_by': processed_by,
                    'notes': r.get('notes') or '',
                }
            )
            if created_flag:
                created += 1
            else:
                updated += 1
        except Exception as e:
            skipped += 1
            print(f'  Warning: skipped app {r.get("id")}: {e}')
    
    print(f'ProgramApplications: created={created}, updated={updated}, skipped={skipped}')
    return created, updated, skipped

def import_individual_recommendations(conn):
    """Import IndividualRecommendation records."""
    cur = conn.cursor()
    cur.execute('SELECT * FROM individual_recommendations')
    rows = cur.fetchall()
    created = 0
    updated = 0
    skipped = 0
    
    for r in rows:
        try:
            youth_id = r.get('youth_id')
            program_id = r.get('program_id')
            ai_model_id = r.get('ai_model_id')
            
            # Resolve FKs
            youth = YouthProfile.objects.filter(pk=youth_id).first()
            program = Program.objects.filter(pk=program_id).first()
            ai_model = AIModel.objects.filter(pk=ai_model_id).first()
            
            if not youth or not program or not ai_model:
                skipped += 1
                continue
            
            obj, created_flag = IndividualRecommendation.objects.update_or_create(
                id=r.get('id'),
                defaults={
                    'youth': youth,
                    'program': program,
                    'ai_model': ai_model,
                    'match_score': float(r.get('match_score') or 0.0),
                    'confidence_level': float(r.get('confidence_level') or 0.85),
                    'reason': r.get('reason') or '',
                    'strengths': parse_json_field(r.get('strengths')) or [],
                    'weaknesses': parse_json_field(r.get('weaknesses')) or [],
                    'status': r.get('status') or 'PENDING',
                    'recommendation_source': r.get('recommendation_source') or 'AI',
                    'is_visible': r.get('is_visible', True),
                    'date_reviewed': r.get('date_reviewed'),
                    'date_actioned': r.get('date_actioned'),
                    'feedback_score': int(r.get('feedback_score')) if r.get('feedback_score') else None,
                    'feedback_comment': r.get('feedback_comment') or '',
                }
            )
            if created_flag:
                created += 1
            else:
                updated += 1
        except Exception as e:
            skipped += 1
            print(f'  Warning: skipped recommendation {r.get("id")}: {e}')
    
    print(f'IndividualRecommendations: created={created}, updated={updated}, skipped={skipped}')
    return created, updated, skipped

def import_predictive_outcomes(conn):
    """Import PredictiveOutcome records."""
    cur = conn.cursor()
    cur.execute('SELECT * FROM predictive_outcomes')
    rows = cur.fetchall()
    created = 0
    updated = 0
    skipped = 0
    
    for r in rows:
        try:
            youth_id = r.get('youth_id')
            program_id = r.get('program_id')
            ai_model_id = r.get('ai_model_id')
            
            # Resolve FKs
            youth = YouthProfile.objects.filter(pk=youth_id).first()
            program = Program.objects.filter(pk=program_id).first()
            ai_model = AIModel.objects.filter(pk=ai_model_id).first()
            
            if not youth or not program or not ai_model:
                skipped += 1
                continue
            
            obj, created_flag = PredictiveOutcome.objects.update_or_create(
                id=r.get('id'),
                defaults={
                    'youth': youth,
                    'program': program,
                    'ai_model': ai_model,
                    'success_probability': float(r.get('success_probability') or 0.7),
                    'completion_probability': float(r.get('completion_probability') or 0.7),
                    'employment_probability': float(r.get('employment_probability') or 0.7),
                    'predicted_completion_date': r.get('predicted_completion_date'),
                    'predicted_employment_date': r.get('predicted_employment_date'),
                    'risk_factors': parse_json_field(r.get('risk_factors')) or [],
                    'success_factors': parse_json_field(r.get('success_factors')) or [],
                    'improvement_suggestions': r.get('improvement_suggestions') or '',
                    'is_active': r.get('is_active', True),
                }
            )
            if created_flag:
                created += 1
            else:
                updated += 1
        except Exception as e:
            skipped += 1
            print(f'  Warning: skipped outcome {r.get("id")}: {e}')
    
    print(f'PredictiveOutcomes: created={created}, updated={updated}, skipped={skipped}')
    return created, updated, skipped

def main():
    print(f'Importing all tables from {SRC_DB} to target DB...')
    print(f'Source: {SRC_HOST}:{SRC_PORT}/{SRC_DB}\n')
    
    try:
        conn = pymysql.connect(
            host=SRC_HOST, port=SRC_PORT, user=SRC_USER, password=SRC_PASS,
            database=SRC_DB, cursorclass=pymysql.cursors.DictCursor
        )
    except Exception as e:
        print(f'Failed to connect to source DB: {e}')
        return
    
    try:
        with transaction.atomic():
            print('1. Importing AIModels...')
            import_aimodels(conn)
            
            print('\n2. Importing Programs...')
            import_programs(conn)
            
            print('\n3. Importing ProgramApplications...')
            import_program_applications(conn)
            
            print('\n4. Importing IndividualRecommendations...')
            import_individual_recommendations(conn)
            
            print('\n5. Importing PredictiveOutcomes...')
            import_predictive_outcomes(conn)
        
        print('\n✅ All imports completed successfully!')
    except Exception as e:
        print(f'\n❌ Import failed: {e}')
        import traceback
        traceback.print_exc()
    finally:
        conn.close()

if __name__ == '__main__':
    main()
