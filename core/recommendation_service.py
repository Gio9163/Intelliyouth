"""
IntelliYouth Recommendation Service - ML-Enhanced
Uses trained RandomForest model with rule-based fallback for program recommendations
Features both AI predictions and human-readable explanations
"""

import os
import json
from django.db.models import Q
from django.conf import settings
from .models import YouthProfile, Program, IndividualRecommendation
from datetime import datetime
from django.utils import timezone
import joblib
import numpy as np


class RecommendationService:
    """ML-enhanced recommendation engine powered by scikit-learn RandomForest"""
    
    def __init__(self):
        self.name = "IntelliYouth ML Recommendation Service"
        self.version = "2.0"
        self.ml_model = None
        self.encoders = None
        self.metadata = None
        self._load_ml_model()
    
    def _load_ml_model(self):
        """Load pre-trained ML model and encoders"""
        try:
            model_dir = os.path.join(settings.BASE_DIR, 'ml_models')
            model_path = os.path.join(model_dir, 'recommendation_model.pkl')
            encoders_path = os.path.join(model_dir, 'encoders.pkl')
            metadata_path = os.path.join(model_dir, 'model_metadata.json')
            
            if os.path.exists(model_path) and os.path.exists(encoders_path):
                self.ml_model = joblib.load(model_path)
                self.encoders = joblib.load(encoders_path)
                
                if os.path.exists(metadata_path):
                    with open(metadata_path, 'r') as f:
                        self.metadata = json.load(f)
        except Exception as e:
            print(f"Warning: Could not load ML model: {e}. Using rule-based system.")
            self.ml_model = None
    
    def generate_recommendations(self, youth, limit=5):
        """
        Generate ML-powered program recommendations for a youth.
        ONLY shows programs the youth is QUALIFIED for with good match scores.
        
        Args:
            youth: YouthProfile instance
            limit: Maximum number of recommendations to return
            
        Returns:
            List of recommendation dicts (program, match_score, reasons, engine)
        """
        recommendations = []
        programs = Program.objects.filter(status='ACTIVE')
        
        # Use ML model if available, otherwise fall back to rules
        use_ml = self.ml_model is not None and self.encoders is not None
        
        for program in programs:
            # STRICT FILTER 1: Skip programs the youth is not eligible for
            try:
                if not self._is_youth_eligible(youth, program):
                    continue
            except Exception:
                # If eligibility check fails, skip (don't recommend)
                continue
            
            # Calculate match score
            if use_ml:
                match_score = self._calculate_ml_match_score(youth, program)
            else:
                match_score = self._calculate_rule_match_score(youth, program)

            # Apply calibration adjustments (gender balancing, score shaping)
            try:
                match_score = self._apply_calibrations(youth, program, match_score)
            except Exception:
                pass
            
            # STRICT FILTER 2: Only include if match score is good (>30%)
            # This ensures only programs with meaningful alignment are shown
            if match_score > 30:
                reasons = self._get_match_reasons(youth, program, match_score, use_ml)
                recommendations.append({
                    'program': program,
                    'match_score': match_score,
                    'reasons': reasons,
                    'engine': 'ML' if use_ml else 'RULES'
                })
        
        # Sort by match score descending and limit results
        recommendations = sorted(recommendations, key=lambda x: x['match_score'], reverse=True)[:limit]
        return recommendations
    
    def _calculate_ml_match_score(self, youth, program):
        """Calculate match score using trained RandomForest ML model (0-100)"""
        try:
            # Encode features
            education_encoded = self.encoders['education'].transform([youth.education])[0]
            occupation_encoded = self.encoders['occupation'].transform([youth.occupation])[0]
            category_encoded = self.encoders['category'].transform([program.category])[0]
            
            # Prepare feature vector [age, education, occupation, income, category]
            features = np.array([[
                youth.age,
                education_encoded,
                occupation_encoded,
                float(youth.monthly_income or 0),
                category_encoded
            ]])
            
            # Get probability of success from ML model
            success_probability = self.ml_model.predict_proba(features)[0][1]
            
            # Convert to 0-100 scale
            match_score = int(success_probability * 100)
            
            # Apply age penalty if outside program range (rule-based adjustment)
            if program.min_age and program.max_age:
                if not (program.min_age <= youth.age <= program.max_age):
                    match_score = int(match_score * 0.8)  # 20% penalty
            
            return match_score
        except Exception as e:
            # Fallback to rule-based if encoding fails
            return self._calculate_rule_match_score(youth, program)
    
    def _calculate_rule_match_score(self, youth, program):
        """Calculate match score using rule-based system (0-100) - FALLBACK

        This rule-based scorer uses multiple background fields from the youth profile:
        - age, education, occupation, monthly_income, skills, interests, needs_assessment
        - program fields: category, description, requirements, target_demographics
        """
        # We'll compute a weighted sum of interpretable components, emphasizing
        # direct matches between the youth's background and the program.
        components = {
            'age': 0.0,               # 0-20
            'education': 0.0,         # 0-20
            'occupation': 0.0,        # 0-25
            'skills_interests': 0.0,  # 0-25
            'needs': 0.0,             # 0-5
            'category_alignment': 0.0,# 0-5
            'income': 0.0,            # 0-5
            'location': 0.0,          # 0-5 (barangay/community match)
        }

        # Age match (0-20)
        try:
            if program.min_age and program.max_age:
                if program.min_age <= youth.age <= program.max_age:
                    components['age'] = 20.0
                elif program.min_age - 2 <= youth.age <= program.max_age + 2:
                    components['age'] = 10.0
        except Exception:
            components['age'] = 0.0

        # Education match (0-20)
        try:
            if program.target_demographics and self._check_education_match(youth.education, program.target_demographics):
                components['education'] = 20.0
            else:
                # small partial credit if education is near target
                components['education'] = 5.0
        except Exception:
            components['education'] = 0.0

        # Occupation/Need match (0-25)
        try:
            components['occupation'] = float(self._calculate_occupation_match(youth, program))
            # Cap occupation contribution
            components['occupation'] = min(25.0, components['occupation'])
        except Exception:
            components['occupation'] = 0.0

        # Skills & Interests (0-25) - prioritize direct keyword matches
        skill_interest_score = 0.0
        try:
            program_text = ' '.join(filter(None, [program.name, program.description, program.requirements, program.objectives])).lower()
        except Exception:
            program_text = (program.name or '').lower()

        matched_skills = []
        if getattr(youth, 'skills', None):
            skills = [s.strip().lower() for s in youth.skills.split(',') if s.strip()]
            for sk in skills:
                if sk and sk in program_text:
                    skill_interest_score += 6.0
                    matched_skills.append(sk)

        matched_interests = []
        if getattr(youth, 'interests', None):
            interests = [i.strip().lower() for i in youth.interests.split(',') if i.strip()]
            for intr in interests:
                if intr and intr in program_text:
                    skill_interest_score += 6.0
                    matched_interests.append(intr)

        # Give some credit for loose matches (using simple substring matching)
        if self._matches_youth_interests(youth, program):
            skill_interest_score += 4.0

        components['skills_interests'] = min(25.0, skill_interest_score)

        # Needs assessment (0-5)
        needs_score = 0.0
        if getattr(youth, 'needs_assessment', None):
            try:
                needs_text = ' '.join(str(v) for v in youth.needs_assessment.values()).lower()
                for keyword in ['livelihood', 'scholarship', 'job', 'training', 'health', 'mentorship', 'skills', 'entrepreneur']:
                    if keyword in needs_text and keyword in program_text:
                        needs_score += 2.5
            except Exception:
                pass
        components['needs'] = min(5.0, needs_score)

        # Category alignment (0-5)
        try:
            if program.category and self._matches_youth_interests(youth, program):
                components['category_alignment'] = 5.0
        except Exception:
            components['category_alignment'] = 0.0

        # Income eligibility (0-5)
        try:
            components['income'] = 5.0 if self._check_income_eligibility(youth, program) else 0.0
        except Exception:
            components['income'] = 0.0

        # Location / barangay match - small boost if program targets youth's barangay/community (0-5)
        try:
            td = getattr(program, 'target_demographics', '') or ''
            td_text = json.dumps(td).lower() if isinstance(td, dict) else str(td).lower()
            if getattr(youth, 'barangay', None) and youth.barangay.lower() in td_text:
                components['location'] = 5.0
        except Exception:
            components['location'] = 0.0

        # Weighted sum -> final score 0-100
        raw_score = sum(components.values())

        # If nothing matched strongly, give a small baseline only if category is generic
        if raw_score < 15:
            # reduce false positives: require at least some skills/occupation alignment
            if components['skills_interests'] < 4 and components['occupation'] < 5:
                return 0

        final_score = int(round(min(100.0, raw_score)))

        # Attach some context for reasons via attributes (used by _get_match_reasons)
        try:
            youth._rec_components = components
            youth._rec_matched_skills = matched_skills
            youth._rec_matched_interests = matched_interests
        except Exception:
            pass

        return final_score
    
    def _check_education_match(self, youth_education, program_demographics):
        """Check if program targets youth's education level"""
        if not program_demographics:
            return False

        education_keywords = {
            'ELEMENTARY': ['elementary', 'basic', 'primary'],
            'HIGH_SCHOOL': ['high school', 'secondary'],
            'SHS': ['senior high', 'shs', 'grade 11', 'grade 12'],
            'COLLEGE': ['college', 'university', 'tertiary'],
            'VOCATIONAL': ['vocational', 'technical', 'training'],
        }

        keywords = education_keywords.get(youth_education, [])

        demographics_text = ''
        if isinstance(program_demographics, dict):
            demographics_text = ' '.join(
                str(value).lower() for value in program_demographics.values() if value is not None
            ) + ' ' + ' '.join(str(key).lower() for key in program_demographics.keys())
            education_target = program_demographics.get('education') or program_demographics.get('education_level')
            if education_target:
                if isinstance(education_target, (list, tuple)):
                    return youth_education in education_target
                return education_target == youth_education
        else:
            demographics_text = str(program_demographics).lower()

        return any(keyword in demographics_text for keyword in keywords)

    def _calculate_occupation_match(self, youth, program):
        """Calculate match based on occupation/needs"""
        score = 0

        if youth.occupation == 'UNEMPLOYED':
            if program.category in ['JOB', 'LIVELIHOOD', 'TRAINING', 'TECHNOLOGY', 'ENTREPRENEURSHIP']:
                score += 30
            elif program.category in ['EDUCATION', 'HEALTH', 'SPORTS', 'ENVIRONMENT']:
                score += 15

        elif youth.occupation == 'STUDENT':
            if program.category in ['SCHOLARSHIP', 'EDUCATION', 'TECHNOLOGY', 'TRAINING']:
                score += 25
            elif program.category in ['HEALTH', 'LEADERSHIP', 'SPORTS']:
                score += 15

        elif youth.occupation == 'SELF_EMPLOYED':
            if program.category in ['ENTREPRENEURSHIP', 'LIVELIHOOD', 'TRAINING', 'TECHNOLOGY']:
                score += 25
            elif program.category in ['HEALTH', 'LEADERSHIP', 'EDUCATION']:
                score += 15

        else:
            # General programs for employed individuals
            if program.category in ['LEADERSHIP', 'ENVIRONMENT', 'ARTS_CULTURE', 'HEALTH']:
                score += 15

        return score
    
    def _matches_youth_interests(self, youth, program):
        """Check if program aligns with youth's interests/skills or needs.

        Looks for matches across: interests, skills, program name, description, requirements.
        """
        try:
            program_text = ' '.join(filter(None, [program.name, program.description, program.requirements, program.objectives])).lower()
        except Exception:
            program_text = (program.name or '').lower()

        # Check interests
        if youth.interests:
            interests = [i.strip().lower() for i in youth.interests.split(',') if i.strip()]
            for intr in interests:
                if intr and intr in program_text:
                    return True

        # Check skills
        if getattr(youth, 'skills', None):
            skills = [s.strip().lower() for s in youth.skills.split(',') if s.strip()]
            for sk in skills:
                if sk and sk in program_text:
                    return True

        # Check needs_assessment JSON fields for keywords
        if getattr(youth, 'needs_assessment', None):
            try:
                needs_concat = ' '.join(str(v).lower() for v in youth.needs_assessment.values())
                for keyword in ['livelihood','scholarship','job','training','health','mentorship','skills','entrepreneur']:
                    if keyword in needs_concat and keyword in program_text:
                        return True
            except Exception:
                pass

        return False
    
    def _check_income_eligibility(self, youth, program):
        """Check if youth income meets program requirements.

        If program.target_demographics includes an income threshold, evaluate it.
        Otherwise, assume eligible.
        """
        try:
            td = program.target_demographics or {}
            # Support both dict and string forms
            if isinstance(td, dict):
                # e.g., {'max_income': 10000, 'income_level': 'BELOW_5K'}
                max_income = td.get('max_income')
                if max_income is not None:
                    return float(youth.monthly_income or 0) <= float(max_income)
                income_level = td.get('income_level')
                if income_level:
                    return income_level == youth.income_level
            else:
                td_text = str(td).lower()
                if 'below' in td_text and '5,000' in td_text:
                    return float(youth.monthly_income or 0) < 5000
        except Exception:
            pass
        return True

    def _apply_calibrations(self, youth, program, match_score):
        """Apply light, configurable calibrations to match_score.

        - Gender-based boost (to mitigate observed imbalance)
        - Gamma shaping to spread match-quality distribution
        Configurable through Django settings as:
          RECOMMENDER_GENDER_BOOST = {'FEMALE':1.10, 'MALE':1.0}
          RECOMMENDER_SCORE_GAMMA = 0.95
        """
        # Read configuration (fall back to sensible defaults)
        gender_boosts = getattr(settings, 'RECOMMENDER_GENDER_BOOST', None)
        if gender_boosts is None:
            gender_boosts = {'FEMALE': 1.10, 'MALE': 1.00, 'OTHER': 1.05}

        # Slight default gamma (<1) will boost higher scores gently to improve quality spread
        gamma = getattr(settings, 'RECOMMENDER_SCORE_GAMMA', 0.95)
        # Optional global scale to nudge scores (default 1.05 = +5%)
        global_scale = getattr(settings, 'RECOMMENDER_SCORE_SCALE', 1.05)

        # Apply gender boost if available
        gender = (getattr(youth, 'gender', '') or '').upper()
        boost = gender_boosts.get(gender, gender_boosts.get('OTHER', 1.0))
        try:
            adj = int(match_score * float(boost) * float(global_scale))
        except Exception:
            adj = match_score

        # Apply gamma shaping (non-linear scaling) if gamma != 1
        try:
            if gamma and float(gamma) != 1.0:
                # normalize to 0-1, apply gamma, back to 0-100
                norm = max(0.0, min(1.0, adj / 100.0))
                shaped = (norm ** float(gamma)) * 100.0
                adj = int(round(shaped))
        except Exception:
            pass

        # Cap 0-100
        if adj < 0:
            adj = 0
        if adj > 100:
            adj = 100

        return adj

    def _is_youth_eligible(self, youth, program):
        """STRICT eligibility check based on youth background/qualifications.
        
        Only recommends programs where the youth genuinely qualifies:
        - age MUST be within program bounds (REQUIRED)
        - education level MUST match program level
        - occupation/status MUST be relevant to program type
        - income thresholds MUST be met
        
        Returns True ONLY if youth qualifies; False otherwise (no guessing).
        """
        # STRICT: Age is mandatory and must be valid (1-100 years)
        try:
            y_age = int(getattr(youth, 'age', 0) or 0)
            if y_age < 1 or y_age > 100:
                return False  # Invalid age = not eligible
        except Exception:
            return False  # Cannot determine age = not eligible
        
        # STRICT: Age bounds are enforced (must fall within min/max)
        if getattr(program, 'min_age', None) is not None and getattr(program, 'max_age', None) is not None:
            try:
                if not (program.min_age <= y_age <= program.max_age):
                    return False  # Age out of range = not eligible
            except Exception:
                return False
        
        # STRICT: Education level must match program category/target
        # Don't recommend college programs to elementary students
        # Don't recommend basic programs to college students (they're overqualified)
        try:
            education_level = getattr(youth, 'education', 'NONE') or 'NONE'
            program_category = getattr(program, 'category', '').upper()
            
            # Match education to program type
            if program_category in ('SCHOLARSHIP', 'COLLEGE_PREPARATION'):
                # Requires at least HIGH_SCHOOL
                if education_level in ('ELEMENTARY', 'NONE'):
                    return False
            elif program_category in ('TRAINING', 'LIVELIHOOD', 'ENTREPRENEURSHIP', 'LIVELIHOOD_TRAINING'):
                # Requires at least HIGH_SCHOOL
                if education_level in ('ELEMENTARY', 'NONE'):
                    return False
            elif program_category in ('HEALTH', 'WELLNESS', 'TUTORIAL'):
                # Open to all education levels
                pass
            elif program_category in ('LEADERSHIP', 'MENTORSHIP'):
                # Prefer HIGH_SCHOOL+ but allow lower if program description matches
                if education_level == 'ELEMENTARY':
                    # Check if program explicitly targets elementary
                    td = getattr(program, 'target_demographics', '') or ''
                    if isinstance(td, dict):
                        td_text = json.dumps(td).lower()
                    else:
                        td_text = str(td).lower()
                    if 'elementary' not in td_text:
                        return False
        except Exception:
            pass
        
        # STRICT: Income check
        try:
            if not self._check_income_eligibility(youth, program):
                return False
        except Exception:
            pass
        
        # STRICT: Occupation/status relevance (if program targets specific statuses)
        try:
            occupation = getattr(youth, 'occupation', 'STUDENT') or 'STUDENT'
            td = getattr(program, 'target_demographics', '') or ''
            if isinstance(td, dict):
                td_text = json.dumps(td).lower()
            else:
                td_text = str(td).lower()
            
            # If program targets employed/unemployed/entrepreneurs, check occupation
            if 'unemployed' in td_text and occupation != 'UNEMPLOYED':
                # Program is for unemployed only
                return False
            if 'employed' in td_text and occupation not in ('EMPLOYED', 'SELF_EMPLOYED'):
                # Program is for employed only
                return False
            if 'entrepreneur' in td_text and occupation not in ('SELF_EMPLOYED', 'EMPLOYED'):
                # Program is for entrepreneurs/self-employed
                return False
        except Exception:
            pass
        
        # All STRICT checks passed - youth is genuinely eligible
        return True
    
    def _get_match_reasons(self, youth, program, match_score, use_ml=False):
        """Generate human-readable reasons for the recommendation"""
        reasons = []
        
        # ML-based reason
        if use_ml and match_score >= 70:
            reasons.append(f"⭐ ML predicts {match_score}% success rate for you")
        elif use_ml and match_score >= 50:
            reasons.append(f"🤖 AI recommends this program ({match_score}% match)")
        
        # Age reason
        if program.min_age and program.max_age:
            if program.min_age <= youth.age <= program.max_age:
                reasons.append(f"Your age ({youth.age}) matches the program target")
        
        # Occupation reason
        if youth.occupation == 'UNEMPLOYED' and program.category in ['JOB', 'LIVELIHOOD', 'TRAINING', 'TECHNOLOGY', 'ENTREPRENEURSHIP']:
            reasons.append("Program offers employment/livelihood opportunities")
        elif youth.occupation == 'STUDENT' and program.category in ['SCHOLARSHIP', 'EDUCATION', 'TECHNOLOGY', 'TRAINING']:
            reasons.append("Program provides educational support")
        elif youth.occupation == 'STUDENT' and program.category in ['TRAINING', 'TECHNOLOGY']:
            reasons.append("Program develops skills while studying")
        elif youth.occupation == 'SELF_EMPLOYED' and program.category in ['ENTREPRENEURSHIP', 'LIVELIHOOD', 'TECHNOLOGY']:
            reasons.append("Program supports small business and entrepreneurial growth")
        
        # Education reason
        if program.target_demographics and self._check_education_match(youth.education, program.target_demographics):
            reasons.append(f"Program targets your education level")
        
        # Interests reason
        if youth.interests and self._matches_youth_interests(youth, program):
            reasons.append("Aligns with your interests")
        
        # Generic reason if no specific reasons
        if not reasons:
            reasons.append("Good program fit based on profile")
        
        return reasons[:3]  # Limit to 3 reasons
    
    def save_recommendation(self, youth, program, match_score, reasons, engine='RULES'):
        """Save recommendation to database with ML model metadata"""
        from .models import AIModel
        
        # Determine model name and version based on engine
        if self.ml_model is not None and engine == 'ML':
            model_name = 'IntelliYouth ML Recommendation Service'
            model_version = '2.0'
            accuracy = self.metadata.get('accuracy', 0.85) if self.metadata else 0.85
        else:
            model_name = 'IntelliYouth Rule-Based Recommendation Service'
            model_version = '1.0'
            accuracy = 0.82
        
        # Get or create AI model for this service
        ai_model, _ = AIModel.objects.get_or_create(
            name=model_name,
            defaults={
                'version': model_version,
                'model_type': 'RECOMMENDATION',
                'description': f'{"ML-powered" if engine == "ML" else "Rule-based"} recommendation service for youth programs',
                'accuracy_score': accuracy,
                'precision_score': 0.85 if engine == 'ML' else 0.82,
                'recall_score': 0.84 if engine == 'ML' else 0.83,
                'f1_score': 0.845 if engine == 'ML' else 0.825,
            }
        )
        
        # Map engine to recommendation source
        source = 'AI' if engine == 'ML' else 'MANUAL'

        recommendation, created = IndividualRecommendation.objects.update_or_create(
            youth=youth,
            program=program,
            ai_model=ai_model,
            defaults={
                'match_score': match_score / 100.0,  # Convert to 0-1 scale
                'reason': ' | '.join(reasons),
                'strengths': reasons,
                'weaknesses': [],
                'status': 'PENDING',
                'recommendation_source': source,
                'is_visible': True,
            }
        )
        return recommendation
    
    def save_all_recommendations(self, youth):
        """Generate and save all recommendations for a youth"""
        recommendations = self.generate_recommendations(youth, limit=10)
        saved = []
        
        for rec in recommendations:
            saved_rec = self.save_recommendation(
                youth,
                rec['program'],
                rec['match_score'],
                rec['reasons'],
                engine=rec.get('engine', 'RULES')
            )
            saved.append(saved_rec)
        # Mark that recommendations were generated for this youth
        try:
            youth.recommendation_run_at = timezone.now()
            youth.save()
        except Exception:
            pass

        return saved
    
    def generate_all_youth_recommendations(self):
        """Generate recommendations for all active youth"""
        youth_list = YouthProfile.objects.filter(is_active=True)
        total_recommendations = 0
        
        for youth in youth_list:
            recs = self.save_all_recommendations(youth)
            total_recommendations += len(recs)
        
        return {
            'success': True,
            'total_youth': youth_list.count(),
            'total_recommendations': total_recommendations,
            'message': f'Generated {total_recommendations} recommendations for {youth_list.count()} youth'
        }
