"""
ML Training Command - Train RandomForest model on youth program outcomes
Usage: python manage.py train_ml_model
This creates a trained model that predicts program success for recommendations
"""

import os
import csv
import json
from datetime import datetime
from django.core.management.base import BaseCommand
from django.conf import settings
import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder


class Command(BaseCommand):
    help = 'Train ML model on youth program outcome data'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('\nIntelliYouth ML Training Pipeline\n'))
        
        # Step 1: Load CSV data
        csv_path = os.path.join(settings.BASE_DIR, 'youth_program_outcomes.csv')
        
        if not os.path.exists(csv_path):
            self.stdout.write(self.style.ERROR(f'ERROR: CSV file not found: {csv_path}'))
            return
        
        self.stdout.write(f'Loading training data from: youth_program_outcomes.csv')
        
        # Read CSV and normalize headers for flexible import
        data = []
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                normalized = {
                    k.strip().lower().replace(' ', '_'): v.strip() if isinstance(v, str) else v
                    for k, v in row.items()
                }
                data.append(normalized)
        
        self.stdout.write(f'Loaded {len(data)} training records')
        
        # Step 2: Extract features and target
        ages = []
        educations = []
        occupations = []
        incomes = []
        categories = []
        successes = []
        
        for record in data:
            ages.append(int(record.get('age', record.get('age_year', 0))))
            educations.append(record.get('education', record.get('education_level', '')))
            occupations.append(record.get('occupation', record.get('job', '')))
            incomes.append(float(record.get('monthly_income', record.get('income', 0)) or 0))
            categories.append(record.get('program_category', record.get('category', '')))
            successes.append(int(record.get('success', record.get('success_flag', '0'))))
        
        self.stdout.write(f'Extracted features and targets')
        
        # Step 3: Encode categorical variables
        education_encoder = LabelEncoder()
        occupation_encoder = LabelEncoder()
        category_encoder = LabelEncoder()
        
        educations_encoded = education_encoder.fit_transform(educations)
        occupations_encoded = occupation_encoder.fit_transform(occupations)
        categories_encoded = category_encoder.fit_transform(categories)
        
        self.stdout.write(f'Encoded categorical variables:')
        self.stdout.write(f'   - Education: {len(education_encoder.classes_)} classes')
        self.stdout.write(f'   - Occupation: {len(occupation_encoder.classes_)} classes')
        self.stdout.write(f'   - Program Category: {len(category_encoder.classes_)} classes')
        
        # Step 4: Prepare feature matrix
        X = np.column_stack([
            ages,
            educations_encoded,
            occupations_encoded,
            incomes,
            categories_encoded
        ])
        
        y = np.array(successes)
        
        self.stdout.write(f'Feature matrix shape: {X.shape}')
        self.stdout.write(f'Success rate in training data: {(y.sum() / len(y) * 100):.1f}%')
        
        # Step 5: Train RandomForest model
        self.stdout.write(f'\nTraining RandomForestClassifier...')
        
        model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1,  # Use all CPU cores
            verbose=1
        )
        
        model.fit(X, y)
        
        # Step 6: Calculate feature importance
        feature_names = ['Age', 'Education', 'Occupation', 'Monthly Income', 'Program Category']
        feature_importance = dict(zip(feature_names, model.feature_importances_))
        feature_importance_sorted = dict(sorted(feature_importance.items(), 
                                               key=lambda x: x[1], reverse=True))
        
        self.stdout.write(f'Model trained successfully!')
        self.stdout.write(f'\nFeature Importance:')
        for feature, importance in feature_importance_sorted.items():
            bar = '#' * int(importance * 50)
            self.stdout.write(f'   {feature:20s}: {bar} {importance:.3f}')
        
        # Step 7: Calculate training accuracy
        train_score = model.score(X, y)
        
        self.stdout.write(f'\nModel Performance:')
        self.stdout.write(f'   Training Accuracy: {train_score:.1%}')
        
        # Step 8: Save model and encoders
        model_dir = os.path.join(settings.BASE_DIR, 'ml_models')
        os.makedirs(model_dir, exist_ok=True)
        
        model_path = os.path.join(model_dir, 'recommendation_model.pkl')
        joblib.dump(model, model_path)
        
        # Save encoders
        encoders = {
            'education': education_encoder,
            'occupation': occupation_encoder,
            'category': category_encoder,
        }
        encoders_path = os.path.join(model_dir, 'encoders.pkl')
        joblib.dump(encoders, encoders_path)
        
        # Save metadata
        metadata = {
            'trained_date': datetime.now().isoformat(),
            'training_samples': len(data),
            'accuracy': float(train_score),
            'feature_names': feature_names,
            'feature_importance': {k: float(v) for k, v in feature_importance_sorted.items()},
            'model_type': 'RandomForestClassifier',
            'success_rate': float(y.sum() / len(y)),
        }
        
        metadata_path = os.path.join(model_dir, 'model_metadata.json')
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        self.stdout.write(f'\nModel saved to: ml_models/recommendation_model.pkl')
        self.stdout.write(f'Encoders saved to: ml_models/encoders.pkl')
        self.stdout.write(f'Metadata saved to: ml_models/model_metadata.json')
        
        # Step 9: Display predictions on sample data
        self.stdout.write(f'\nSample Predictions:')
        self.stdout.write(f'   {"Age":<6} {"Education":<12} {"Occupation":<15} {"Category":<12} {"Success %":<10}')
        self.stdout.write('   ' + '-' * 60)
        
        sample_indices = np.random.choice(len(data), min(5, len(data)), replace=False)
        for idx in sample_indices:
            sample_X = X[idx].reshape(1, -1)
            prob = model.predict_proba(sample_X)[0][1] * 100
            
            self.stdout.write(
                f'   {ages[idx]:<6} {educations[idx]:<12} {occupations[idx]:<15} '
                f'{categories[idx]:<12} {prob:.1f}%'
            )
        
        self.stdout.write(self.style.SUCCESS('\nML Model Training Complete!\n'))
        self.stdout.write(self.style.WARNING(
            'Next: Update RecommendationService to use this model with '
            '`python manage.py update_recommendation_service`\n'
        ))
