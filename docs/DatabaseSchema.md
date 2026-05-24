# IntelliYouth Database Schema

This document lists the main database tables, entities, and attributes needed by the IntelliYouth Django application.

## Core Entities and Tables

### 1. `barangay_officials`
- `id` (PK, auto increment)
- `user_id` (FK -> auth_user.id)
- `position`
- `contact_number`
- `barangay`
- `municipality`
- `province`
- `is_active`
- `date_registered`

### 2. `youth_profiles`
- `id` (PK, auto increment)
- `registration_number`
- `registration_status`
- `date_registered`
- `first_name`
- `last_name`
- `middle_name`
- `suffix`
- `birth_date`
- `age`
- `gender`
- `civil_status`
- `contact_number`
- `email`
- `facebook`
- `house_number`
- `street`
- `purok`
- `barangay`
- `municipality`
- `province`
- `zip_code`
- `education`
- `school_name`
- `course`
- `year_level`
- `last_grade_completed`
- `occupation`
- `employer`
- `job_position`
- `monthly_income`
- `income_level`
- `skills`
- `interests`
- `talents`
- `aspirations`
- `father_name`
- `father_occupation`
- `mother_name`
- `mother_occupation`
- `guardian_name`
- `guardian_contact`
- `family_income`
- `number_of_siblings`
- `disability`
- `medical_conditions`
- `organization_membership`
- `volunteer_experience`
- `last_updated`
- `registered_by` (FK -> auth_user.id)
- `is_active`
- `needs_assessment`
- `recommendation_run_at`

### 3. `programs`
- `id` (PK)
- `name`
- `category`
- `description`
- `objectives`
- `eligibility_criteria`
- `duration`
- `requirements`
- `benefits`
- `start_date`
- `end_date`
- `venue`
- `schedule`
- `slot_limit`
- `current_participants`
- `min_age`
- `max_age`
- `budget`
- `funding_source`
- `status`
- `created_by` (FK -> auth_user.id)
- `created_date`
- `updated_date`
- `target_demographics`
- `success_metrics`

### 4. `program_applications`
- `id` (PK)
- `youth_id` (FK -> youth_profiles.id)
- `program_id` (FK -> programs.id)
- `application_date`
- `status`
- `motivation_letter`
- `documents_submitted`
- `interview_score`
- `final_rating`
- `review_date`
- `approved_date`
- `start_date`
- `completion_date`
- `performance_rating`
- `certificate_issued`
- `employment_outcome`
- `feedback`
- `processed_by` (FK -> auth_user.id)
- `notes`

### 5. `ai_models`
- `id` (PK)
- `name`
- `version`
- `model_type`
- `description`
- `accuracy_score`
- `precision_score`
- `recall_score`
- `f1_score`
- `parameters`
- `features_used`
- `is_active`
- `created_date`
- `last_trained`
- `model_file`
- `training_data`

### 6. `individual_recommendations`
- `id` (PK)
- `youth_id` (FK -> youth_profiles.id)
- `program_id` (FK -> programs.id)
- `ai_model_id` (FK -> ai_models.id)
- `match_score`
- `confidence_level`
- `reason`
- `strengths`
- `weaknesses`
- `status`
- `recommendation_source`
- `is_visible`
- `date_generated`
- `date_reviewed`
- `date_actioned`
- `feedback_score`
- `feedback_comment`

### 7. `group_recommendations`
- `id` (PK)
- `program_id` (FK -> programs.id)
- `ai_model_id` (FK -> ai_models.id)
- `overall_score`
- `status`
- `date_generated`
- `generated_by` (FK -> auth_user.id)
- `notes`
- Many-to-many relation: `youths` -> youth_profiles

### 8. `program_signoffs`
- `id` (PK)
- `program_id` (FK -> programs.id)
- `application_id` (FK -> program_applications.id)
- `youth_id` (FK -> youth_profiles.id)
- `signed_by` (FK -> auth_user.id)
- `signer_position`
- `signature_type`
- `signature_data`
- `notes`
- `ip_address`
- `signed_at`

### 9. `predictive_outcomes`
- `id` (PK)
- `youth_id` (FK -> youth_profiles.id)
- `program_id` (FK -> programs.id)
- `ai_model_id` (FK -> ai_models.id)
- `success_probability`
- `completion_probability`
- `employment_probability`
- `predicted_completion_date`
- `predicted_employment_date`
- `risk_factors`
- `success_factors`
- `improvement_suggestions`
- `date_predicted`
- `is_active`

### 10. `analytics_snapshots`
- `id` (PK)
- `snapshot_date`
- `total_youth`
- `active_youth`
- `youth_by_gender`
- `youth_by_age_group`
- `youth_by_education`
- `youth_by_occupation`
- `youth_by_income_level`
- `youth_by_barangay`
- `total_programs`
- `active_programs`
- `programs_by_category`
- `program_participation`
- `total_applications`
- `applications_by_status`
- `application_success_rate`
- `total_recommendations`
- `recommendations_by_status`
- `recommendation_acceptance_rate`
- `recommendation_effectiveness`
- `predicted_needs`
- `trend_analysis`
- `forecast`
- `data_quality_score`
- `system_uptime`
- `user_engagement`

### 11. `system_logs`
- `id` (PK)
- `timestamp`
- `level`
- `category`
- `user_id` (FK -> auth_user.id)
- `module`
- `message`
- `details`
- `error_code`
- `stack_trace`
- `is_resolved`
- `resolved_by_id` (FK -> auth_user.id)
- `resolution`
- `resolved_at`

### 12. `consolidated_recommendations`
- `id` (PK)
- `youth_id` (FK -> youth_profiles.id)
- Many-to-many relation: `recommendations` -> individual_recommendations
- `overall_score`
- `summary`
- `date_generated`

### 13. `backup_records`
- `id` (PK)
- `backup_date`
- `backup_type`
- `filename`
- `file_size`
- `file_path`
- `tables_backed_up`
- `record_count`
- `status`
- `checksum`
- `verified_by_id` (FK -> auth_user.id)
- `verified_at`
- `recovery_instructions`
- `last_recovered`

## Notes
- Django also uses built-in auth tables such as `auth_user`, `auth_group`, `auth_permission`, `django_content_type`, and `django_session`.
- The application tables are created by Django migrations, so running `python manage.py migrate` will generate them automatically once the database connection is configured.
