"""
Generate Recommendations - Creates ML-powered recommendations for all youth
Usage: python manage.py generate_recommendations
This will regenerate all recommendations using the trained ML model
"""

from django.core.management.base import BaseCommand
from core.models import YouthProfile, IndividualRecommendation
from core.recommendation_service import RecommendationService


class Command(BaseCommand):
    help = 'Generate ML-powered recommendations for all youth'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('\n🚀 Generating ML Recommendations\n'))
        
        # Initialize recommendation service
        service = RecommendationService()
        
        # Check if ML model is loaded
        if service.ml_model is not None:
            self.stdout.write(self.style.SUCCESS('✅ ML Model Loaded'))
            self.stdout.write(f'   Accuracy: {service.metadata.get("accuracy", 0)*100:.1f}%')
            self.stdout.write(f'   Trained on: {service.metadata.get("training_samples", 0)} samples')
        else:
            self.stdout.write(self.style.WARNING('⚠️  ML Model not found - using rule-based system'))
            self.stdout.write('   Run: python manage.py train_ml_model')
        
        # Get all active youth
        youth_list = YouthProfile.objects.filter(is_active=True)
        self.stdout.write(f'\n📋 Processing {youth_list.count()} youth profiles...\n')
        
        # Clear old recommendations
        IndividualRecommendation.objects.all().delete()
        self.stdout.write('🗑️  Cleared old recommendations')
        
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
                    self.stdout.write(f'  ✅ {idx}/{youth_list.count()} youth processed ({total_recs} recommendations)')
                    
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'❌ Error for {youth.full_name}: {str(e)}'))
        
        self.stdout.write(self.style.SUCCESS(f'\n✅ Recommendations Generation Complete!\n'))
        self.stdout.write(f'📊 Total Recommendations Generated: {total_recs}')
        self.stdout.write(f'🤖 ML-Based Recommendations: {ml_recs} ({ml_recs/total_recs*100:.1f}%)')
        self.stdout.write(f'📜 Rule-Based Recommendations: {total_recs - ml_recs} ({(total_recs-ml_recs)/total_recs*100:.1f}%)')
        
        # Show sample recommendations
        self.stdout.write(f'\n🔍 Sample Recommendations:\n')
        sample_youth = youth_list.first()
        if sample_youth:
            sample_recs = IndividualRecommendation.objects.filter(youth=sample_youth)[:3]
            for rec in sample_recs:
                score = int(rec.match_score * 100)
                engine = '🤖' if 'ML' in rec.ai_model.name else '📜'
                self.stdout.write(f'{engine} {rec.program.name}: {score}% - {rec.reason[:50]}...')
        
        self.stdout.write('\n')
