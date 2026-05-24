import csv
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from core.models import YouthProfile

EDU_MAP = {
    'Elementary': 'ELEMENTARY',
    'High School': 'HIGH_SCHOOL',
    'Senior High School': 'SHS',
    'College': 'COLLEGE',
    'Vocational': 'VOCATIONAL',
    'Post Graduate': 'POST_GRAD',
}

OCC_MAP = {
    'Student': 'STUDENT',
    'Employed': 'EMPLOYED',
    'Unemployed': 'UNEMPLOYED',
    'Self-Employed': 'SELF_EMPLOYED',
    'Out-of-School': 'OUT_OF_SCHOOL',
    'Housekeeping': 'HOUSEKEEPING',
    'Farming': 'FARMING',
    'Fishing': 'FISHING',
}


class Command(BaseCommand):
    help = 'Import youth profiles from a CSV file. Deduplicates by Full Name + Age.'

    def add_arguments(self, parser):
        parser.add_argument('--file', required=True, help='Path to CSV file')

    def handle(self, *args, **options):
        path = options['file']
        try:
            f = open(path, newline='', encoding='utf-8')
        except FileNotFoundError:
            raise CommandError(f'File not found: {path}')

        reader = csv.DictReader(f)
        created = 0
        updated = 0
        seen = set()

        with transaction.atomic():
            for row in reader:
                full_name = (row.get('Full Name') or '').strip()
                if not full_name:
                    continue
                age = row.get('Age') or ''
                try:
                    age_int = int(age)
                except Exception:
                    age_int = None

                key = (full_name.lower(), age_int)
                if key in seen:
                    continue
                seen.add(key)

                parts = full_name.split()
                first_name = parts[0]
                last_name = ' '.join(parts[1:]) if len(parts) > 1 else ''

                edu_raw = (row.get('Education') or '').strip()
                education = EDU_MAP.get(edu_raw, 'NONE')

                occ_raw = (row.get('Occupation') or '').strip()
                occupation = OCC_MAP.get(occ_raw, 'UNEMPLOYED')

                # Try to find existing by exact name + age
                obj = YouthProfile.objects.filter(first_name=first_name, last_name=last_name, age=age_int).first()
                if obj:
                    obj.education = education
                    obj.occupation = occupation
                    if age_int is not None:
                        obj.age = age_int
                    obj.save()
                    updated += 1
                else:
                    obj = YouthProfile(
                        first_name=first_name,
                        last_name=last_name,
                        age=age_int or 0,
                        education=education,
                        occupation=occupation,
                    )
                    obj.save()
                    created += 1

        f.close()
        self.stdout.write(self.style.SUCCESS(f'Import finished. Created: {created}, Updated: {updated}'))
