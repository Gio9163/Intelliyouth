import os
import sys
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'intelliyouth.settings')
import django
django.setup()

from core.models import YouthProfile, Program
from core.recommendation_service import RecommendationService

# Find youth with Gio in name
youths = YouthProfile.objects.filter(first_name__icontains='gio')
print(f"Found {youths.count()} youths with 'Gio' in first name:")
for y in youths:
    print(f"\nID {y.id}: {y.first_name} {y.last_name}")
    print(f"  Age: {y.age}, Education: {y.education}, Occupation: {y.occupation}")
    print(f"  Income: {y.monthly_income}, Status: {y.registration_status}")
    
    # Try to generate recommendations
    service = RecommendationService()
    recs = service.generate_recommendations(y)
    print(f"  Recommendations generated: {len(recs)}")
    
    # Check eligibility for each program
    if len(recs) == 0:
        print("  → No recommendations. Checking eligibility for all programs:")
        programs = Program.objects.filter(status='ACTIVE')[:3]  # Check first 3 programs
        for prog in programs:
            eligible = service._is_youth_eligible(y, prog)
            print(f"     - {prog.name} (age {prog.min_age}-{prog.max_age}): eligible={eligible}")

if youths.count() == 0:
    # Try to find Mark Gio Maroma
    youths = YouthProfile.objects.filter(first_name='Mark', last_name__icontains='gio')
    print(f"Found {youths.count()} youths with 'Mark' and 'Gio':")
    for y in youths:
        print(f"\nID {y.id}: {y.first_name} {y.last_name}")
        print(f"  Age: {y.age}, Education: {y.education}, Occupation: {y.occupation}")
