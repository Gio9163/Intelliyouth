from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
import datetime
import json

class BarangayOfficial(models.Model):
    POSITION_CHOICES = [
        ('CAPTAIN', 'Barangay Captain'),
        ('SECRETARY', 'Barangay Secretary'),
        ('TREASURER', 'Barangay Treasurer'),
        ('COUNCILOR', 'Barangay Councilor'),
        ('STAFF', 'Barangay Staff'),
        ('ADMIN', 'System Administrator'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    position = models.CharField(max_length=50, choices=POSITION_CHOICES)
    contact_number = models.CharField(max_length=15)
    barangay = models.CharField(max_length=100, default='San Jose')
    municipality = models.CharField(max_length=100, default='Norala')
    province = models.CharField(max_length=100, default='South Cotabato')
    is_active = models.BooleanField(default=True)
    date_registered = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'barangay_officials'
        verbose_name = 'Barangay Official'
        verbose_name_plural = 'Barangay Officials'
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.get_position_display()}"

class YouthProfile(models.Model):
    GENDER_CHOICES = [('M', 'Male'), ('F', 'Female'), ('O', 'Other')]
    
    EDUCATION_CHOICES = [
        ('ELEMENTARY', 'Elementary'),
        ('HIGH_SCHOOL', 'High School'),
        ('SHS', 'Senior High School'),
        ('COLLEGE', 'College'),
        ('VOCATIONAL', 'Vocational'),
        ('POST_GRAD', 'Post Graduate'),
        ('NONE', 'No Formal Education'),
    ]
    
    OCCUPATION_CHOICES = [
        ('STUDENT', 'Student'),
        ('EMPLOYED', 'Employed'),
        ('UNEMPLOYED', 'Unemployed'),
        ('SELF_EMPLOYED', 'Self-Employed'),
        ('OUT_OF_SCHOOL', 'Out-of-School Youth'),
        ('HOUSEKEEPING', 'Housekeeping'),
        ('FARMING', 'Farming'),
        ('FISHING', 'Fishing'),
    ]
    
    INCOME_LEVEL_CHOICES = [
        ('BELOW_5K', 'Below ₱5,000'),
        ('5K_10K', '₱5,000 - ₱10,000'),
        ('10K_20K', '₱10,000 - ₱20,000'),
        ('20K_50K', '₱20,000 - ₱50,000'),
        ('ABOVE_50K', 'Above ₱50,000'),
    ]
    
    # Registration Information
    registration_number = models.CharField(max_length=20, unique=True, editable=False)
    registration_status = models.CharField(max_length=20, choices=[
        ('PENDING', 'Pending Verification'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
        ('INACTIVE', 'Inactive')
    ], default='PENDING')
    date_registered = models.DateTimeField(auto_now_add=True)
    
    # Personal Information
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    middle_name = models.CharField(max_length=50, blank=True)
    suffix = models.CharField(max_length=10, blank=True)
    birth_date = models.DateField(null=True, blank=True)
    age = models.IntegerField(default=20)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, default='M')
    civil_status = models.CharField(max_length=20, choices=[
        ('SINGLE', 'Single'),
        ('MARRIED', 'Married'),
        ('WIDOWED', 'Widowed'),
        ('SEPARATED', 'Separated'),
    ], default='SINGLE')
    
    # Contact Information
    contact_number = models.CharField(max_length=15, blank=True)
    email = models.EmailField(blank=True)
    facebook = models.CharField(max_length=100, blank=True)
    
    # Address Information
    house_number = models.CharField(max_length=20, blank=True)
    street = models.CharField(max_length=100, default='')
    purok = models.CharField(max_length=50, blank=True)
    barangay = models.CharField(max_length=100, default='San Jose')
    municipality = models.CharField(max_length=100, default='Norala')
    province = models.CharField(max_length=100, default='South Cotabato')
    zip_code = models.CharField(max_length=10, blank=True)
    
    # Education Information
    education = models.CharField(max_length=20, choices=EDUCATION_CHOICES, default='HIGH_SCHOOL')
    school_name = models.CharField(max_length=200, blank=True)
    course = models.CharField(max_length=100, blank=True)
    year_level = models.CharField(max_length=20, blank=True)
    last_grade_completed = models.CharField(max_length=50, blank=True)
    
    # Occupation Information
    occupation = models.CharField(max_length=20, choices=OCCUPATION_CHOICES, default='STUDENT')
    employer = models.CharField(max_length=200, blank=True)
    job_position = models.CharField(max_length=100, blank=True)
    monthly_income = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    income_level = models.CharField(max_length=20, choices=INCOME_LEVEL_CHOICES, default='BELOW_5K')
    
    # Skills and Interests
    skills = models.TextField(blank=True, help_text="Separate skills with commas")
    interests = models.TextField(blank=True, help_text="Separate interests with commas")
    talents = models.TextField(blank=True)
    aspirations = models.TextField(blank=True)
    
    # Family Background
    father_name = models.CharField(max_length=100, blank=True)
    father_occupation = models.CharField(max_length=100, blank=True)
    mother_name = models.CharField(max_length=100, blank=True)
    mother_occupation = models.CharField(max_length=100, blank=True)
    guardian_name = models.CharField(max_length=100, blank=True)
    guardian_contact = models.CharField(max_length=15, blank=True)
    family_income = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    number_of_siblings = models.IntegerField(default=0)
    
    # Health Information
    disability = models.CharField(max_length=100, blank=True)
    medical_conditions = models.TextField(blank=True)
    
    # Social Information
    organization_membership = models.TextField(blank=True)
    volunteer_experience = models.TextField(blank=True)
    
    # System Fields
    last_updated = models.DateTimeField(auto_now=True)
    registered_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    needs_assessment = models.JSONField(default=dict, blank=True)
    # Recommendation tracking
    recommendation_run_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'youth_profiles'
        ordering = ['-date_registered']
        verbose_name = 'Youth Profile'
        verbose_name_plural = 'Youth Profiles'
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.registration_number})"
    
   
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"
    
    @property
    def address(self):
        return f"{self.house_number} {self.street}, {self.barangay}, {self.municipality}, {self.province}"
    
    def save(self, *args, **kwargs):
        # Check if we should skip age calculation (for imports)
        skip_age_calculation = kwargs.pop('skip_age_calculation', False)

        # Generate registration number if not exists
        if not self.registration_number:
            try:
                from django.db.models import Max
                last_profile = YouthProfile.objects.aggregate(max_id=Max('id'))
                last_id = last_profile['max_id'] or 0
            except:
                last_id = 0

            current_year = datetime.datetime.now().year
            self.registration_number = f"YTH-{current_year}-{str(last_id + 1).zfill(5)}"

        # Calculate age if birth_date is provided and we're not skipping
        if not skip_age_calculation and self.birth_date:
            try:
                today = datetime.date.today()
                age = today.year - self.birth_date.year
                if (today.month, today.day) < (self.birth_date.month, self.birth_date.day):
                    age -= 1
                self.age = age
            except (AttributeError, TypeError):
                # If birth_date is invalid, keep current age
                pass

        # Calculate income level
        try:
            income = float(self.monthly_income)
            if income < 5000:
                self.income_level = 'BELOW_5K'
            elif income < 10000:
                self.income_level = '5K_10K'
            elif income < 20000:
                self.income_level = '10K_20K'
            elif income < 50000:
                self.income_level = '20K_50K'
            else:
                self.income_level = 'ABOVE_50K'
        except (ValueError, TypeError):
            self.income_level = 'BELOW_5K'

        super().save(*args, **kwargs)
    
class Program(models.Model):
    PROGRAM_CATEGORIES = [
        ('SCHOLARSHIP', 'Scholarship/Grant'),
        ('LIVELIHOOD', 'Livelihood Assistance'),
        ('TRAINING', 'Skills Training'),
        ('JOB', 'Job Placement'),
        ('HEALTH', 'Health Services'),
        ('SPORTS', 'Sports & Recreation'),
        ('EDUCATION', 'Educational Assistance'),
        ('ENTREPRENEURSHIP', 'Entrepreneurship'),
        ('LEADERSHIP', 'Leadership Training'),
        ('ARTS_CULTURE', 'Arts & Culture'),
        ('ENVIRONMENT', 'Environment Protection'),
        ('TECHNOLOGY', 'Technology Training'),
    ]
    
    STATUS_CHOICES = [
        ('ACTIVE', 'Active'),
        ('INACTIVE', 'Inactive'),
        ('UPCOMING', 'Upcoming'),
        ('COMPLETED', 'Completed'),
    ]
    
    name = models.CharField(max_length=200)
    category = models.CharField(max_length=50, choices=PROGRAM_CATEGORIES)
    description = models.TextField()
    objectives = models.TextField(blank=True)
    eligibility_criteria = models.TextField(default='To be determined')  # Added default
    duration = models.CharField(max_length=100, blank=True)
    requirements = models.TextField(blank=True)
    benefits = models.TextField(blank=True)
    
    # Logistics
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    venue = models.CharField(max_length=200, blank=True)
    schedule = models.CharField(max_length=100, blank=True)
    
    # Capacity
    slot_limit = models.IntegerField(default=0)
    current_participants = models.IntegerField(default=0)
    min_age = models.IntegerField(default=15)
    max_age = models.IntegerField(default=30)
    
    # Financial
    budget = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    funding_source = models.CharField(max_length=100, blank=True)
    
    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ACTIVE')
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)
    
    # AI Fields
    target_demographics = models.JSONField(default=dict, blank=True)
    success_metrics = models.JSONField(default=dict, blank=True)
    
    class Meta:
        db_table = 'programs'
        ordering = ['-created_date']
    
    def __str__(self):
        return self.name
    
    @property
    def availability(self):
        if self.slot_limit == 0:
            return "Unlimited"
        remaining = self.slot_limit - self.current_participants
        return f"{remaining}/{self.slot_limit}"
    
    @property
    def is_available(self):
        return self.status == 'ACTIVE' and (self.slot_limit == 0 or self.current_participants < self.slot_limit)

class ProgramApplication(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('UNDER_REVIEW', 'Under Review'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
        ('ONGOING', 'Ongoing'),
        ('COMPLETED', 'Completed'),
        ('DROPPED', 'Dropped'),
    ]
    
    youth = models.ForeignKey(YouthProfile, on_delete=models.CASCADE)
    program = models.ForeignKey(Program, on_delete=models.CASCADE)
    application_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    
    # Application Details
    motivation_letter = models.TextField(blank=True)
    documents_submitted = models.JSONField(default=list, blank=True)
    interview_score = models.FloatField(null=True, blank=True)
    final_rating = models.FloatField(null=True, blank=True)
    
    # Timeline
    review_date = models.DateTimeField(null=True, blank=True)
    approved_date = models.DateTimeField(null=True, blank=True)
    start_date = models.DateField(null=True, blank=True)
    completion_date = models.DateField(null=True, blank=True)
    
    # Results
    performance_rating = models.FloatField(null=True, blank=True)
    certificate_issued = models.BooleanField(default=False)
    employment_outcome = models.CharField(max_length=100, blank=True)
    feedback = models.TextField(blank=True)
    
    # System
    processed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    notes = models.TextField(blank=True)
    
    class Meta:
        db_table = 'program_applications'
        unique_together = ['youth', 'program']
        ordering = ['-application_date']
    
    def __str__(self):
        return f"{self.youth} - {self.program}"
    
    def save(self, *args, **kwargs):
        # Update program participant count
        if self.status == 'APPROVED' and not self.start_date:
            self.program.current_participants += 1
            self.program.save()
            self.start_date = datetime.date.today()
        
        super().save(*args, **kwargs)

class AIModel(models.Model):
    MODEL_TYPES = [
        ('RECOMMENDATION', 'Recommendation System'),
        ('PREDICTIVE', 'Predictive Analytics'),
        ('CLASSIFICATION', 'Classification'),
        ('CLUSTERING', 'Clustering'),
    ]
    
    name = models.CharField(max_length=100)
    version = models.CharField(max_length=20)
    model_type = models.CharField(max_length=20, choices=MODEL_TYPES)
    description = models.TextField()
    
    # Performance Metrics
    accuracy_score = models.FloatField(validators=[MinValueValidator(0.0), MaxValueValidator(1.0)], default=0.85)  # Added default
    precision_score = models.FloatField(validators=[MinValueValidator(0.0), MaxValueValidator(1.0)], default=0.82)  # Added default
    recall_score = models.FloatField(validators=[MinValueValidator(0.0), MaxValueValidator(1.0)], default=0.83)  # Added default
    f1_score = models.FloatField(validators=[MinValueValidator(0.0), MaxValueValidator(1.0)], default=0.84)  # Added default
    
    # Configuration
    parameters = models.JSONField(default=dict)
    features_used = models.JSONField(default=list)
    is_active = models.BooleanField(default=True)
    created_date = models.DateTimeField(auto_now_add=True)
    last_trained = models.DateTimeField(auto_now=True)
    
    # Storage
    model_file = models.FileField(upload_to='ai_models/', blank=True, null=True)
    training_data = models.JSONField(default=dict, blank=True)
    
    class Meta:
        db_table = 'ai_models'
        ordering = ['-created_date']
    
    def __str__(self):
        return f"{self.name} v{self.version}"

class IndividualRecommendation(models.Model):
    youth = models.ForeignKey(YouthProfile, on_delete=models.CASCADE)
    program = models.ForeignKey(Program, on_delete=models.CASCADE)
    ai_model = models.ForeignKey(AIModel, on_delete=models.CASCADE)
    
    # Scores
    match_score = models.FloatField(validators=[MinValueValidator(0.0), MaxValueValidator(1.0)])
    confidence_level = models.FloatField(validators=[MinValueValidator(0.0), MaxValueValidator(1.0)], default=0.85)  # Added default
    
    # Reasons
    reason = models.TextField()
    strengths = models.JSONField(default=list, blank=True)
    weaknesses = models.JSONField(default=list, blank=True)
    
    # Status
    status = models.CharField(max_length=20, choices=[
        ('PENDING', 'Pending Review'),
        ('ACCEPTED', 'Accepted'),
        ('REJECTED', 'Rejected'),
        ('APPLIED', 'Applied'),
        ('COMPLETED', 'Completed'),
    ], default='PENDING')
    # Source of recommendation: AI, Manual, or Group assignment
    RECOMMENDATION_SOURCES = [
        ('AI', 'AI'),
        ('MANUAL', 'Manual'),
        ('GROUP', 'Group'),
    ]
    recommendation_source = models.CharField(max_length=20, choices=RECOMMENDATION_SOURCES, default='AI')
    # Visibility flag: recommendations generated but not yet confirmed can be hidden
    is_visible = models.BooleanField(default=True)
    
    # Timeline
    date_generated = models.DateTimeField(auto_now_add=True)
    date_reviewed = models.DateTimeField(null=True, blank=True)
    date_actioned = models.DateTimeField(null=True, blank=True)
    
    # Feedback
    feedback_score = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(1), MaxValueValidator(5)])
    feedback_comment = models.TextField(blank=True)
    
    class Meta:
        db_table = 'individual_recommendations'
        unique_together = ['youth', 'program', 'ai_model']
        ordering = ['-match_score']
    
    def __str__(self):
        return f"{self.youth} -> {self.program} ({self.match_score:.2f})"

class GroupRecommendation(models.Model):
    """Group-level program recommendations that list multiple youth for a single program."""
    program = models.ForeignKey(Program, on_delete=models.CASCADE)
    youths = models.ManyToManyField(YouthProfile)
    ai_model = models.ForeignKey(AIModel, on_delete=models.SET_NULL, null=True, blank=True)
    overall_score = models.FloatField(validators=[MinValueValidator(0.0), MaxValueValidator(1.0)], default=0.0)
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('CONFIRMED', 'Confirmed'),
        ('ARCHIVED', 'Archived'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    date_generated = models.DateTimeField(auto_now_add=True)
    generated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        db_table = 'group_recommendations'
        ordering = ['-date_generated']

    def __str__(self):
        return f"Group Rec: {self.program} ({self.youths.count()} youths)"


class ProgramSignoff(models.Model):
    """Audit log for barangay sign-offs on program completion or confirmations."""
    SIGNATURE_TYPES = [
        ('BUTTON', 'Button Approval'),
        ('TEXT', 'Typed Signature'),
        ('DATA', 'Canvas Data (base64)'),
        ('FILE', 'Uploaded File'),
    ]

    program = models.ForeignKey(Program, on_delete=models.CASCADE)
    application = models.ForeignKey('ProgramApplication', on_delete=models.SET_NULL, null=True, blank=True)
    youth = models.ForeignKey(YouthProfile, on_delete=models.SET_NULL, null=True, blank=True)
    signed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    signer_position = models.CharField(max_length=50, blank=True)
    signature_type = models.CharField(max_length=20, choices=SIGNATURE_TYPES, default='BUTTON')
    signature_data = models.TextField(blank=True, help_text='Base64 or typed signature content')
    notes = models.TextField(blank=True)
    ip_address = models.CharField(max_length=50, blank=True)
    signed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'program_signoffs'
        ordering = ['-signed_at']

    def __str__(self):
        who = self.signed_by.get_full_name() if self.signed_by else 'Unknown'
        return f"Signoff: {self.program.name} by {who} @ {self.signed_at.strftime('%Y-%m-%d %H:%M')}"

class PredictiveOutcome(models.Model):
    youth = models.ForeignKey(YouthProfile, on_delete=models.CASCADE)
    program = models.ForeignKey(Program, on_delete=models.CASCADE)
    ai_model = models.ForeignKey(AIModel, on_delete=models.CASCADE)
    
    # Predictions
    success_probability = models.FloatField(validators=[MinValueValidator(0.0), MaxValueValidator(1.0)], default=0.7)  # Added default
    completion_probability = models.FloatField(validators=[MinValueValidator(0.0), MaxValueValidator(1.0)], default=0.7)  # Added default
    employment_probability = models.FloatField(validators=[MinValueValidator(0.0), MaxValueValidator(1.0)], default=0.7)  # Added default
    
    # Timeline
    predicted_completion_date = models.DateField(null=True, blank=True)
    predicted_employment_date = models.DateField(null=True, blank=True)
    
    # Factors
    risk_factors = models.JSONField(default=list, blank=True)
    success_factors = models.JSONField(default=list, blank=True)
    improvement_suggestions = models.TextField(blank=True)
    
    # Metadata
    date_predicted = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'predictive_outcomes'
        unique_together = ['youth', 'program', 'ai_model']
        ordering = ['-success_probability']
    
    def __str__(self):
        return f"Prediction: {self.youth} - {self.program} ({self.success_probability:.2f})"

class AnalyticsSnapshot(models.Model):
    snapshot_date = models.DateTimeField(auto_now_add=True)
    
    # Youth Statistics
    total_youth = models.IntegerField(default=0)  # Added default
    active_youth = models.IntegerField(default=0)  # Added default
    youth_by_gender = models.JSONField(default=dict)  # Added default
    youth_by_age_group = models.JSONField(default=dict)  # Added default
    youth_by_education = models.JSONField(default=dict)  # Added default
    youth_by_occupation = models.JSONField(default=dict)  # Added default
    youth_by_income_level = models.JSONField(default=dict)  # Added default
    youth_by_barangay = models.JSONField(default=dict)  # Added default
    
    # Program Statistics
    total_programs = models.IntegerField(default=0)  # Added default
    active_programs = models.IntegerField(default=0)  # Added default
    programs_by_category = models.JSONField(default=dict)  # Added default
    program_participation = models.JSONField(default=dict)  # Added default
    
    # Application Statistics
    total_applications = models.IntegerField(default=0)  # Added default
    applications_by_status = models.JSONField(default=dict)  # Added default
    application_success_rate = models.FloatField(default=0.0)  # Added default
    
    # Recommendation Statistics
    total_recommendations = models.IntegerField(default=0)  # Added default
    recommendations_by_status = models.JSONField(default=dict)  # Added default
    recommendation_acceptance_rate = models.FloatField(default=0.0)  # Added default
    recommendation_effectiveness = models.JSONField(default=dict)  # Added default
    
    # Predictive Analytics
    predicted_needs = models.JSONField(default=dict, blank=True)
    trend_analysis = models.JSONField(default=dict, blank=True)
    forecast = models.JSONField(default=dict, blank=True)
    
    # System Metrics
    data_quality_score = models.FloatField(default=0.0)  # Added default
    system_uptime = models.FloatField(default=0.0)  # Added default
    user_engagement = models.FloatField(default=0.0)  # Added default
    
    class Meta:
        db_table = 'analytics_snapshots'
        ordering = ['-snapshot_date']
    
    def __str__(self):
        return f"Analytics Snapshot - {self.snapshot_date.strftime('%Y-%m-%d %H:%M')}"

class SystemLog(models.Model):
    LOG_LEVELS = [
        ('INFO', 'Information'),
        ('WARNING', 'Warning'),
        ('ERROR', 'Error'),
        ('CRITICAL', 'Critical'),
        ('DEBUG', 'Debug'),
    ]
    
    LOG_CATEGORIES = [
        ('AUTH', 'Authentication'),
        ('DATA', 'Data Management'),
        ('AI', 'AI Processing'),
        ('SYSTEM', 'System Operation'),
        ('SECURITY', 'Security'),
        ('BACKUP', 'Backup'),
    ]
    
    timestamp = models.DateTimeField(auto_now_add=True)
    level = models.CharField(max_length=10, choices=LOG_LEVELS, default='INFO')  # Added default
    category = models.CharField(max_length=20, choices=LOG_CATEGORIES, default='SYSTEM')  # Added default
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    
    # Log Details
    module = models.CharField(max_length=100, default='')  # Added default
    message = models.TextField(default='')  # Added default
    details = models.JSONField(default=dict, blank=True)
    
    # Error Information
    error_code = models.CharField(max_length=50, blank=True)
    stack_trace = models.TextField(blank=True)
    
    # Resolution
    is_resolved = models.BooleanField(default=False)
    resolved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='resolved_logs')
    resolution = models.TextField(blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'system_logs'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['timestamp']),
            models.Index(fields=['level']),
            models.Index(fields=['category']),
        ]
    
    def __str__(self):
        return f"[{self.level}] {self.module}: {self.message[:50]}"
    
class ConsolidatedRecommendation(models.Model):
    """Consolidated recommendations for a youth (Process 8)"""
    youth = models.ForeignKey(YouthProfile, on_delete=models.CASCADE)
    recommendations = models.ManyToManyField(IndividualRecommendation)
    overall_score = models.FloatField(validators=[MinValueValidator(0.0), MaxValueValidator(1.0)], default=0.5)  # Added default
    summary = models.TextField(default='')  # Added default
    date_generated = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'consolidated_recommendations'
        ordering = ['-date_generated']
    
    def __str__(self):
        return f"Consolidated Rec for {self.youth}"
    
class BackupRecord(models.Model):
    BACKUP_TYPES = [
        ('FULL', 'Full Backup'),
        ('INCREMENTAL', 'Incremental Backup'),
        ('DATABASE', 'Database Only'),
        ('MEDIA', 'Media Files'),
    ]
    
    backup_date = models.DateTimeField(auto_now_add=True)
    backup_type = models.CharField(max_length=20, choices=BACKUP_TYPES, default='FULL')  # Added default
    
    # Backup Details
    filename = models.CharField(max_length=200, default='')  # Added default
    file_size = models.BigIntegerField(default=0)  # Added default
    file_path = models.CharField(max_length=500, default='')  # Added default
    
    # Content
    tables_backed_up = models.JSONField(default=list)
    record_count = models.IntegerField(default=0)  # Added default
    
    # Status
    status = models.CharField(max_length=20, choices=[
        ('IN_PROGRESS', 'In Progress'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
        ('VERIFIED', 'Verified'),
    ], default='IN_PROGRESS')
    
    # Verification
    checksum = models.CharField(max_length=100, blank=True)
    verified_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    verified_at = models.DateTimeField(null=True, blank=True)
    
    # Recovery Info
    recovery_instructions = models.TextField(blank=True)
    last_recovered = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'backup_records'
        ordering = ['-backup_date']
    
    def __str__(self):
        return f"Backup {self.backup_date.strftime('%Y-%m-%d %H:%M')} - {self.backup_type}"