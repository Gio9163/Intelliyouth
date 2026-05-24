import os
import sys
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'intelliyouth.settings')
import django
django.setup()

from django.db import transaction
from core.models import YouthProfile

def clean_youth_data():
    """Clean obvious data errors in youth profiles."""
    errors = []
    
    with transaction.atomic():
        youths = YouthProfile.objects.all()
        
        for youth in youths:
            fixed = False
            
            # Fix invalid ages (outside 10-60 range)
            if youth.age and (youth.age < 10 or youth.age > 60):
                # Try to calculate from birth_date
                if youth.birth_date:
                    from datetime import date
                    today = date.today()
                    calc_age = today.year - youth.birth_date.year
                    if (today.month, today.day) < (youth.birth_date.month, youth.birth_date.day):
                        calc_age -= 1
                    if 10 <= calc_age <= 60:
                        youth.age = calc_age
                        fixed = True
                        errors.append(f"{youth.full_name}: age {youth.age} → {calc_age} (from birth_date)")
                    else:
                        # Default to reasonable age for student
                        youth.age = 20
                        fixed = True
                        errors.append(f"{youth.full_name}: age {youth.age} → 20 (invalid, set to default)")
                else:
                    # No birth date, set to 20 as default
                    youth.age = 20
                    fixed = True
                    errors.append(f"{youth.full_name}: age {youth.age} → 20 (no birth date)")
            
            # Fix invalid education choices
            valid_education = ['ELEMENTARY', 'HIGH_SCHOOL', 'SHS', 'COLLEGE', 'VOCATIONAL', 'POST_GRAD', 'NONE']
            if youth.education not in valid_education:
                youth.education = 'HIGH_SCHOOL'
                fixed = True
                errors.append(f"{youth.full_name}: education → HIGH_SCHOOL (invalid choice)")
            
            # Fix invalid occupation choices
            valid_occupation = ['STUDENT', 'EMPLOYED', 'UNEMPLOYED', 'SELF_EMPLOYED', 'OUT_OF_SCHOOL', 'HOUSEKEEPING', 'FARMING', 'FISHING']
            if youth.occupation not in valid_occupation:
                youth.occupation = 'STUDENT'
                fixed = True
                errors.append(f"{youth.full_name}: occupation → STUDENT (invalid choice)")
            
            # Fix negative income
            if youth.monthly_income and youth.monthly_income < 0:
                youth.monthly_income = 0
                fixed = True
                errors.append(f"{youth.full_name}: monthly_income → 0 (was negative)")
            
            if fixed:
                youth.save()
    
    return errors

if __name__ == '__main__':
    print("🔧 Cleaning Youth Profile Data\n")
    errors = clean_youth_data()
    
    if errors:
        print(f"✅ Fixed {len(errors)} data issues:\n")
        for e in errors:
            print(f"  • {e}")
    else:
        print("✅ No data issues found. All youth profiles are clean.")
    
    print("\n")
