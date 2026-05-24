import os
import sys
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'intelliyouth.settings')
import django
django.setup()

from core.models import YouthProfile, IndividualRecommendation
from django.db.models import Count, Avg
import numpy as np

def analyze():
    genders = list(YouthProfile.objects.values_list('gender', flat=True).distinct())
    print('Distinct genders in DB:', genders)
    print('Counts per gender:')
    for g in genders:
        total_y = YouthProfile.objects.filter(gender=g).count()
        total_recs = IndividualRecommendation.objects.filter(youth__gender=g).count()
        avg_match = IndividualRecommendation.objects.filter(youth__gender=g).aggregate(avg=Avg('match_score'))['avg']
        print(f"  Gender={g}: youths={total_y}, recs={total_recs}, avg_match_pct={(avg_match*100) if avg_match else None}")

    # Overall histogram
    scores = [int(r.match_score*100) for r in IndividualRecommendation.objects.all()]
    bins = [0,20,40,60,80,100]
    hist = np.histogram(scores,bins=bins)[0].tolist()
    print('Match score histogram (0-20,20-40,40-60,60-80,80-100):', hist)

if __name__ == '__main__':
    analyze()
