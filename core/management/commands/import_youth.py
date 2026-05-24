import csv
import os
import re
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.contrib.auth.models import User
from core.models import YouthProfile

EDU_MAP = {
    'elementary': 'ELEMENTARY',
    'high school': 'HIGH_SCHOOL',
    'senior high school': 'SHS',
    'college': 'COLLEGE',
    'vocational': 'VOCATIONAL',
    'post graduate': 'POST_GRAD',
    'no formal education': 'NONE',
}

OCC_MAP = {
    'student': 'STUDENT',
    'employed': 'EMPLOYED',
    'unemployed': 'UNEMPLOYED',
    'self-employed': 'SELF_EMPLOYED',
    'self employed': 'SELF_EMPLOYED',
    'out-of-school youth': 'OUT_OF_SCHOOL',
    'out of school youth': 'OUT_OF_SCHOOL',
    'housekeeping': 'HOUSEKEEPING',
    'farming': 'FARMING',
    'fishing': 'FISHING',
}

GENDER_MAP = {
    'm': 'M',
    'male': 'M',
    'f': 'F',
    'female': 'F',
    'o': 'O',
    'other': 'O',
}


def normalize_row(row):
    normalized = {}
    for key, value in row.items():
        if key is None:
            continue
        normalized_key = key.strip().lower().replace(' ', '_')
        normalized[normalized_key] = value.strip() if isinstance(value, str) else value
    return normalized


def parse_name(row):
    full_name = row.get('full_name') or row.get('name') or ''
    first_name = row.get('first_name') or ''
    last_name = row.get('last_name') or ''

    if full_name:
        parts = full_name.split()
        first_name = parts[0]
        last_name = ' '.join(parts[1:]) if len(parts) > 1 else last_name

    return first_name.strip(), last_name.strip()


def to_float(value):
    if value is None:
        return 0.0
    if isinstance(value, (int, float)):
        return float(value)
    cleaned = re.sub(r"[^0-9.\-]", "", str(value))
    try:
        return float(cleaned) if cleaned else 0.0
    except ValueError:
        return 0.0


def map_education(value):
    if not value:
        return 'NONE'
    return EDU_MAP.get(value.strip().lower(), 'NONE')


def map_occupation(value):
    if not value:
        return 'UNEMPLOYED'
    return OCC_MAP.get(value.strip().lower(), 'UNEMPLOYED')


def map_gender(value):
    if not value:
        return 'M'
    return GENDER_MAP.get(value.strip().lower(), 'M')


class Command(BaseCommand):
    help = 'Import youth profiles from CSV. Defaults to youth_program_outcomes.csv in the project root.'

    def add_arguments(self, parser):
        parser.add_argument('--file', help='Path to CSV file to import')
        parser.add_argument('--force', action='store_true', help='Update matching youth profiles if they already exist')

    def handle(self, *args, **options):
        csv_path = options['file'] or os.path.join(settings.BASE_DIR, 'youth_program_outcomes.csv')

        if not os.path.exists(csv_path):
            raise CommandError(f'CSV file not found: {csv_path}')

        admin_user = User.objects.filter(is_superuser=True).first()
        if not admin_user:
            admin_user, _ = User.objects.get_or_create(
                username='admin',
                defaults={
                    'email': 'admin@localhost',
                    'is_staff': True,
                    'is_superuser': True,
                }
            )
            if not admin_user.has_usable_password():
                admin_user.set_password('Admin123!')
                admin_user.save()

        created = 0
        updated = 0
        skipped = 0
        errors = []
        seen = set()

        with open(csv_path, newline='', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            with transaction.atomic():
                for row_num, raw_row in enumerate(reader, start=1):
                    try:
                        row = normalize_row(raw_row)
                        first_name, last_name = parse_name(row)
                        if not first_name:
                            errors.append(f'Row {row_num}: missing name')
                            continue

                        age = row.get('age') or row.get('age_year') or row.get('years') or ''
                        try:
                            age_int = int(age)
                        except Exception:
                            age_int = 0

                        lookup_key = (f'{first_name.lower()} {last_name.lower()}'.strip(), age_int)
                        if lookup_key in seen and not options['force']:
                            skipped += 1
                            continue
                        seen.add(lookup_key)

                        education = map_education(row.get('education'))
                        occupation = map_occupation(row.get('occupation'))
                        gender = map_gender(row.get('gender'))
                        monthly_income = to_float(row.get('monthly_income') or row.get('income'))
                        barangay = row.get('barangay') or 'San Jose'
                        municipality = row.get('municipality') or 'Norala'
                        province = row.get('province') or 'South Cotabato'
                        contact_number = row.get('contact_number') or ''
                        email = row.get('email') or ''
                        skills = row.get('skills') or ''
                        interests = row.get('interests') or ''
                        street = row.get('street') or ''
                        purok = row.get('purok') or ''
                        zip_code = row.get('zip_code') or ''
                        civil_status = row.get('civil_status') or 'SINGLE'
                        birth_date = row.get('birth_date') or None

                        existing = YouthProfile.objects.filter(
                            first_name__iexact=first_name,
                            last_name__iexact=last_name,
                            age=age_int
                        ).first()

                        if existing:
                            existing.gender = gender
                            existing.education = education
                            existing.occupation = occupation
                            existing.monthly_income = monthly_income
                            existing.barangay = barangay
                            existing.municipality = municipality
                            existing.province = province
                            existing.contact_number = contact_number
                            existing.email = email
                            existing.skills = skills
                            existing.interests = interests
                            existing.street = street
                            existing.purok = purok
                            existing.zip_code = zip_code
                            existing.civil_status = civil_status
                            existing.registered_by = admin_user
                            existing.registration_status = 'APPROVED'
                            existing.is_active = True
                            existing.save()
                            updated += 1
                        else:
                            YouthProfile.objects.create(
                                first_name=first_name,
                                last_name=last_name,
                                age=age_int,
                                gender=gender,
                                education=education,
                                occupation=occupation,
                                monthly_income=monthly_income,
                                barangay=barangay,
                                municipality=municipality,
                                province=province,
                                contact_number=contact_number,
                                email=email,
                                skills=skills,
                                interests=interests,
                                street=street,
                                purok=purok,
                                zip_code=zip_code,
                                civil_status=civil_status,
                                registration_status='APPROVED',
                                is_active=True,
                                registered_by=admin_user,
                            )
                            created += 1
                    except Exception as exc:
                        errors.append(f'Row {row_num}: {str(exc)}')

        self.stdout.write(self.style.SUCCESS(f'Import complete. Created: {created}, Updated: {updated}, Skipped: {skipped}'))
        if errors:
            self.stdout.write(self.style.WARNING(f'Errors: {len(errors)}'))
            for error in errors[:20]:
                self.stdout.write(self.style.WARNING(error))
