"""
AI service layer for IntelliYouth.
Provides system-level AI reporting and a simple DFD-style execution pipeline.
"""

from django.utils import timezone
from django.db.models import Count, Avg, Q
from .models import YouthProfile, Program, IndividualRecommendation
from .recommendation_service import RecommendationService


class IntelliYouthAI:
    """Encapsulates AI analytics and execution workflows."""

    def __init__(self):
        self.recommendation_service = RecommendationService()

    def execute_dfd_pipeline(self, youth_id=None):
        """Execute a simplified data-flow pipeline from data to recommendation."""
        if youth_id is not None:
            youth = YouthProfile.objects.filter(id=youth_id).first()
            if not youth:
                return {
                    'success': False,
                    'message': 'Youth profile not found',
                    'youth_id': youth_id,
                    'recommendations': [],
                }

            recommendations = self.recommendation_service.save_all_recommendations(youth)
            return {
                'success': True,
                'message': f'Pipeline completed for youth {youth.full_name}',
                'youth_id': youth.id,
                'youth_name': youth.full_name,
                'recommendation_count': len(recommendations),
                'recommendations': [
                    {
                        'program': rec.program.name,
                        'score': float(rec.match_score) * 100 if rec.match_score <= 1 else float(rec.match_score),
                        'status': rec.status,
                    }
                    for rec in recommendations
                ],
                'timestamp': timezone.now(),
            }

        # Run pipeline for all active youth profiles
        result = self.recommendation_service.generate_all_youth_recommendations()
        return {
            'success': result.get('success', False),
            'message': result.get('message', 'Pipeline execution completed'),
            'total_youth': result.get('total_youth', 0),
            'total_recommendations': result.get('total_recommendations', 0),
            'timestamp': timezone.now(),
        }

    def generate_system_report(self):
        """Generate a system-level AI and analytics summary report."""
        total_youth = YouthProfile.objects.count()
        active_youth = YouthProfile.objects.filter(is_active=True).count()
        total_programs = Program.objects.count()
        active_programs = Program.objects.filter(status='ACTIVE').count()
        total_recommendations = IndividualRecommendation.objects.count()
        accepted_recommendations = IndividualRecommendation.objects.filter(status='ACCEPTED').count()
        average_match_score = IndividualRecommendation.objects.aggregate(avg_score=Avg('match_score'))['avg_score'] or 0

        top_programs = (
            Program.objects
            .annotate(rec_count=Count('individualrecommendation', filter=Q(individualrecommendation__is_visible=True)))
            .order_by('-rec_count')
            .values('name', 'rec_count')[:5]
        )

        top_youth = (
            YouthProfile.objects
            .annotate(rec_count=Count('individualrecommendation', filter=Q(individualrecommendation__is_visible=True)))
            .order_by('-rec_count')
            .values('first_name', 'last_name', 'rec_count')[:5]
        )

        return {
            'total_youth': total_youth,
            'active_youth': active_youth,
            'total_programs': total_programs,
            'active_programs': active_programs,
            'total_recommendations': total_recommendations,
            'accepted_recommendations': accepted_recommendations,
            'average_match_score': float(average_match_score) * 100 if average_match_score <= 1 else float(average_match_score),
            'top_programs': list(top_programs),
            'top_youth': [
                {
                    'name': f"{y['first_name']} {y['last_name']}",
                    'recommendations': y['rec_count'],
                }
                for y in top_youth
            ],
            'generated_at': timezone.now(),
        }
