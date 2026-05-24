import csv
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from core.models import Program, YouthProfile, AIModel, IndividualRecommendation

CATEGORY_MAP = {
    'JOB': 'JOB',
    'BUSINESS': 'ENTREPRENEURSHIP',
    'SKILLS': 'TRAINING',
    'LIVELIHOOD': 'LIVELIHOOD',
    'COMMUNITY': 'EDUCATION',
    'SCHOLARSHIP': 'SCHOLARSHIP',
    'MENTORSHIP': 'TRAINING',
    'LEADERSHIP': 'LEADERSHIP',
}


def parse_percent(s):
    if not s:
        return None
    s = s.strip()
    if s.endswith('%'):
        try:
            return float(s.rstrip('%')) / 100.0
        except Exception:
            return None
    try:
        return float(s)
    except Exception:
        return None


class Command(BaseCommand):
    help = 'Import programs and individual recommendations from CSV.'

    def add_arguments(self, parser):
        parser.add_argument('--file', required=True, help='Path to CSV file')

    def handle(self, *args, **options):
        path = options['file']
        try:
            f = open(path, newline='', encoding='utf-8')
        except FileNotFoundError:
            raise CommandError(f'File not found: {path}')

        reader = csv.DictReader(f)

        # Ensure an AIModel exists for imported recommendations
        ai_model, _ = AIModel.objects.get_or_create(
            name='csv-import', defaults={'version': '1.0', 'model_type': 'RECOMMENDATION', 'description': 'Imported from CSV', 'parameters': {}, 'features_used': [],}
        )

        created_programs = 0
        found_programs = 0
        created_recs = 0
        skipped = 0

        with transaction.atomic():
            for row in reader:
                youth_name = (row.get('Full Name') or '').strip()
                if not youth_name:
                    skipped += 1
                    continue
                age = row.get('Age')
                try:
                    age_int = int(age)
                except Exception:
                    age_int = None

                # split name
                parts = youth_name.split()
                first_name = parts[0]
                last_name = ' '.join(parts[1:]) if len(parts) > 1 else ''

                # find youth
                youth = YouthProfile.objects.filter(first_name=first_name, last_name=last_name)
                if age_int is not None:
                    youth = youth.filter(age=age_int)
                youth = youth.first()
                if not youth:
                    skipped += 1
                    continue

                prog_id = (row.get('Program ID') or '').strip()
                prog_name = (row.get('Program Name') or '').strip()
                prog_cat_raw = (row.get('Program Category') or '').strip()
                cat = CATEGORY_MAP.get(prog_cat_raw, 'EDUCATION')

                # find or create program by name+category
                program = Program.objects.filter(name=prog_name, category=cat).first()
                if not program:
                    program = Program.objects.create(name=prog_name or f'Imported {prog_id}', category=cat, description='Imported program')
                    created_programs += 1
                else:
                    found_programs += 1

                # parse scores
                match_score = parse_percent(row.get('Match Score'))
                confidence = parse_percent(row.get('Confidence Level'))
                reason = row.get('Reason') or ''
                status_raw = (row.get('Status') or '').strip()
                status_map = {'Pending Review': 'PENDING', 'Accepted': 'ACCEPTED', 'Applied': 'APPLIED', 'Completed': 'COMPLETED'}
                status = status_map.get(status_raw, 'PENDING')

                # create recommendation (unique_together = youth, program, ai_model)
                rec, created = IndividualRecommendation.objects.update_or_create(
                    youth=youth, program=program, ai_model=ai_model,
                    defaults={
                        'match_score': match_score if match_score is not None else 0.0,
                        'confidence_level': confidence if confidence is not None else 0.85,
                        'reason': reason,
                        'status': status,
                        'is_visible': True,
                        'date_generated': timezone.now(),
                    }
                )
                if created:
                    created_recs += 1

                # mark youth as having had recommendations generated
                youth.recommendation_run_at = timezone.now()
                youth.save()

        f.close()
        self.stdout.write(self.style.SUCCESS(f'Programs: created={created_programs} found={found_programs}; Recs created/updated={created_recs}; skipped={skipped}'))
