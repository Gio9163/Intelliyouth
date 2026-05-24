"""
Generate Recommendations for Newly Added Youth
Usage: python manage.py generate_recs_for_new_youth [--force]
This generates recommendations only for youth without prior recommendations.
Use --force to regenerate for all youth.
"""

from django.core.management.base import BaseCommand
from django.db.models import Q
from core.models import YouthProfile, IndividualRecommendation
from core.recommendation_service import RecommendationService


class Command(BaseCommand):
    help = 'Generate ML-powered recommendations for newly added youth (without prior recommendations)'

    def add_arguments(self, parser):
        parser.add_argument(
            '--force',
            action='store_true',
            help='Regenerate recommendations for all youth',
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('\n> Generating Recommendations for New Youth\n'))
        
        # Initialize recommendation service
        service = RecommendationService()
        
        # Check if ML model is loaded
        if service.ml_model is not None:
            self.stdout.write(self.style.SUCCESS('[OK] ML Model Loaded'))
            if service.metadata:
                self.stdout.write(f'   Accuracy: {service.metadata.get("accuracy", 0)*100:.1f}%')
                self.stdout.write(f'   Trained on: {service.metadata.get("training_samples", 0)} samples')
        else:
            self.stdout.write(self.style.WARNING('[WARN] ML Model not found - using rule-based system'))
            self.stdout.write('   Run: python manage.py train_ml_model')
        
        force = options.get('force', False)
        
        if force:
            # Regenerate for all active youth
            youth_list = YouthProfile.objects.filter(is_active=True)
            self.stdout.write(self.style.WARNING(f'\n[FORCE] Regenerating for all {youth_list.count()} youth\n'))
            # Clear all old recommendations
            IndividualRecommendation.objects.all().delete()
            self.stdout.write('[INFO] Cleared all old recommendations')
        else:
            # Only get youth without recommendations (newly added or cleared)
            youth_with_recs = IndividualRecommendation.objects.values_list('youth_id', flat=True).distinct()
            youth_list = YouthProfile.objects.filter(is_active=True).exclude(id__in=youth_with_recs)
            self.stdout.write(f'\n[INFO] Found {youth_list.count()} youth without recommendations\n')
        
        if youth_list.count() == 0:
            self.stdout.write(self.style.WARNING('[WARN] No youth to process. All have recommendations.'))
            self.stdout.write('   Use --force to regenerate for all youth.\n')
            return
        
        total_recs = 0
        ml_recs = 0
        
        for idx, youth in enumerate(youth_list, 1):
            try:
                recs = service.save_all_recommendations(youth)
                total_recs += len(recs)
                
                # Count ML-based recommendations
                for rec in recs:
                    if rec.ai_model.name == 'IntelliYouth ML Recommendation Service':
                        ml_recs += 1
                
                if idx % 20 == 0 or idx == youth_list.count():
                    self.stdout.write(f'  [OK] {idx}/{youth_list.count()} youth processed ({total_recs} recommendations)')
                    
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'[ERROR] Error for {youth.full_name}: {str(e)}'))
        
        self.stdout.write(self.style.SUCCESS(f'\n[COMPLETE] Recommendations Generation Complete!\n'))
        self.stdout.write(f'[INFO] Total Recommendations Generated: {total_recs}')
        if total_recs > 0:
            self.stdout.write(f'[INFO] ML-Based Recommendations: {ml_recs} ({ml_recs/total_recs*100:.1f}%)')
            self.stdout.write(f'[INFO] Rule-Based Recommendations: {total_recs - ml_recs} ({(total_recs-ml_recs)/total_recs*100:.1f}%)')
        
        # Show sample recommendations
        if total_recs > 0:
            self.stdout.write(f'\n[SAMPLE] Sample Recommendations:\n')
            sample_youth = youth_list.first()
            if sample_youth:
                sample_recs = IndividualRecommendation.objects.filter(youth=sample_youth)[:3]
                for rec in sample_recs:
                    score = int(rec.match_score * 100)
                    engine = '[ML]' if rec.ai_model.name == 'IntelliYouth ML Recommendation Service' else '[RULE]'
                    reason_preview = rec.reason[:60] if rec.reason else 'No reason'
                    self.stdout.write(f'{engine} {rec.program.name}: {score}% - {reason_preview}')
        
        self.stdout.write('\n')
