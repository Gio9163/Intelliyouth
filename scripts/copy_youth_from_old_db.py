import os
import sys
import json
import pymysql

# Ensure project root is importable
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'intelliyouth.settings')
import django
django.setup()

from django.db import transaction
from core.models import YouthProfile

SRC_DB = os.environ.get('INTELLIYOUTH_SRC_DB', 'intelliyouth_db1')
SRC_USER = os.environ.get('INTELLIYOUTH_SRC_USER', 'root')
SRC_PASS = os.environ.get('INTELLIYOUTH_SRC_PASSWORD', '')
SRC_HOST = os.environ.get('INTELLIYOUTH_SRC_HOST', '127.0.0.1')
SRC_PORT = int(os.environ.get('INTELLIYOUTH_SRC_PORT', '3306'))

def get_model_field_names(model):
    return {f.name for f in model._meta.get_fields() if hasattr(f, 'attname')}

MODEL_FIELDS = get_model_field_names(YouthProfile)

def parse_json_field(val):
    if val is None:
        return None
    if isinstance(val, (dict, list)):
        return val
    try:
        return json.loads(val)
    except Exception:
        return val

def main():
    print(f'Connecting to source DB {SRC_DB} at {SRC_HOST}:{SRC_PORT} as {SRC_USER}')
    conn = pymysql.connect(host=SRC_HOST, port=SRC_PORT, user=SRC_USER, password=SRC_PASS, database=SRC_DB, cursorclass=pymysql.cursors.DictCursor)
    cur = conn.cursor()
    cur.execute('SELECT * FROM youth_profiles')
    rows = cur.fetchall()
    print('Rows fetched from source:', len(rows))

    created = 0
    updated = 0
    skipped = 0

    with transaction.atomic():
        for r in rows:
            # Normalize keys to model field names
            data = {}
            for k, v in r.items():
                if k in MODEL_FIELDS:
                    if k in ('needs_assessment', 'skills', 'interests') or k.endswith('_json'):
                        data[k] = parse_json_field(v)
                    else:
                        data[k] = v

            # Try to find existing by registration_number if present
            regnum = data.get('registration_number')
            obj = None
            if regnum:
                obj = YouthProfile.objects.filter(registration_number=regnum).first()

            # Fallback: match by first+last+birth_date
            if not obj:
                fname = data.get('first_name')
                lname = data.get('last_name')
                bdate = data.get('birth_date')
                qs = YouthProfile.objects.all()
                if fname:
                    qs = qs.filter(first_name=fname)
                if lname:
                    qs = qs.filter(last_name=lname)
                if bdate:
                    qs = qs.filter(birth_date=bdate)
                obj = qs.first()

            if obj:
                # update fields
                for key, val in data.items():
                    if key == 'id':
                        continue
                    try:
                        setattr(obj, key, val)
                    except Exception:
                        pass
                obj.save()
                updated += 1
            else:
                try:
                    # remove id if present to allow Django to assign new PK
                    data.pop('id', None)
                    # set minimal required fields if missing
                    if 'first_name' not in data:
                        data['first_name'] = 'Imported'
                    if 'last_name' not in data:
                        data['last_name'] = ''
                    if 'registration_number' not in data or not data.get('registration_number'):
                        # generate temporary reg number
                        data['registration_number'] = f"IMP-{os.urandom(4).hex()}"
                    obj = YouthProfile.objects.create(**data)
                    created += 1
                except Exception as e:
                    skipped += 1

    cur.close()
    conn.close()
    print(f'Import finished. Created: {created}, Updated: {updated}, Skipped: {skipped}')

if __name__ == '__main__':
    main()
