from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Count, Avg, Q
from datetime import timedelta
from django.utils import timezone
from .models import (
    YouthProfile, Program, ProgramApplication, 
    IndividualRecommendation, PredictiveOutcome, AIModel, AnalyticsSnapshot,
    BarangayOfficial, SystemLog, BackupRecord
)

# Ensure ContentType records exist for installed models (fixes ContentType creation DB issues)
try:
    from django.contrib.contenttypes.models import ContentType
    from django.apps import apps

    for model in apps.get_models():
        opts = model._meta
        try:
            ContentType.objects.get_or_create(
                app_label=opts.app_label,
                model=opts.model_name,
                defaults={'name': str(opts.verbose_name)}
            )
        except Exception:
            # Ignore failures (DB may be in migration/state) but avoid crashing admin import
            pass
except Exception:
    # If contenttypes or DB unavailable during startup, skip population
    pass

# Customize default admin site
admin.site.site_header = "IntelliYouth System Administration"
admin.site.site_title = "IntelliYouth Admin"
admin.site.index_title = "System Dashboard"

# Store original index method
original_index = admin.site.index

# Custom index view with dashboard
def custom_admin_index(request, extra_context=None):
    try:
        # Calculate key statistics
        total_youth = YouthProfile.objects.count()
        active_youth = YouthProfile.objects.filter(is_active=True).count()
        total_programs = Program.objects.count()
        active_programs = Program.objects.filter(status='ACTIVE').count()
        total_recommendations = IndividualRecommendation.objects.count()
        accepted_recommendations = IndividualRecommendation.objects.filter(status='ACCEPTED').count()

        # Calculate recommendation statistics
        avg_match_score = IndividualRecommendation.objects.aggregate(
            Avg('match_score')
        )['match_score__avg'] or 0
        # Normalize to 0-100 for display
        try:
            avg_match_score = float(avg_match_score) * 100 if avg_match_score <= 1 else float(avg_match_score)
        except Exception:
            avg_match_score = 0.0

        # Calculate recent activity (last 7 days)
        last_week = timezone.now() - timedelta(days=7)
        recent_recommendations = IndividualRecommendation.objects.filter(
            date_generated__gte=last_week
        ).count()
        # ProgramApplication uses 'application_date'
        recent_applications = ProgramApplication.objects.filter(
            application_date__gte=last_week
        ).count()

        # Youth status distribution
        youth_status = YouthProfile.objects.values('registration_status').annotate(
            count=Count('id')
        )

        # Program category distribution
        program_category = Program.objects.values('category').annotate(
            count=Count('id')
        )

        # Top performing programs (by application count)
        top_programs = Program.objects.annotate(
            total_applications=Count('programapplication')
        ).order_by('-total_applications')[:5]

        extra_context = extra_context or {}
        extra_context.update({
            'total_youth': total_youth,
            'active_youth': active_youth,
            'inactive_youth': total_youth - active_youth,
            'total_programs': total_programs,
            'active_programs': active_programs,
            'total_recommendations': total_recommendations,
            'accepted_recommendations': accepted_recommendations,
            'pending_recommendations': max(0, total_recommendations - accepted_recommendations),
            'avg_match_score': f'{avg_match_score:.0f}%',
            'recent_recommendations': recent_recommendations,
            'recent_applications': recent_applications,
            'youth_status_data': list(youth_status),
            'program_category_data': list(program_category),
            'top_programs': top_programs,
        })
    except Exception:
        # In case of any database errors, provide safe defaults so template renders
        extra_context = extra_context or {}
        extra_context.update({
            'total_youth': 0,
            'active_youth': 0,
            'inactive_youth': 0,
            'total_programs': 0,
            'active_programs': 0,
            'total_recommendations': 0,
            'accepted_recommendations': 0,
            'pending_recommendations': 0,
            'avg_match_score': '0%',
            'recent_recommendations': 0,
            'recent_applications': 0,
            'youth_status_data': [],
            'program_category_data': [],
            'top_programs': [],
        })
    
    return original_index(request, extra_context=extra_context)

# Override the index method
admin.site.index = custom_admin_index

@admin.register(YouthProfile)
class YouthProfileAdmin(admin.ModelAdmin):
    list_display = ['registration_number', 'full_name_display', 'age_display', 'gender', 
                   'education', 'occupation', 'barangay', 'registration_status_display', 
                   'active_status_display', 'recommendation_count']
    list_filter = ['gender', 'education', 'occupation', 'barangay', 
                  'registration_status', 'date_registered', 'is_active']
    search_fields = ['first_name', 'last_name', 'registration_number', 
                    'contact_number', 'email']
    readonly_fields = ['registration_number', 'date_registered', 'last_updated', 'recommendation_count']
    list_per_page = 50
    actions = ['mark_as_active', 'mark_as_inactive', 'mark_as_registered', 'mark_as_pending']
    
    fieldsets = (
        ('Registration Information', {
            'fields': ('registration_number', 'registration_status', 
                      'date_registered', 'registered_by')
        }),
        ('Personal Information', {
            'fields': ('first_name', 'last_name', 'middle_name', 'suffix',
                      'birth_date', 'age', 'gender', 'civil_status')
        }),
        ('Contact Information', {
            'fields': ('contact_number', 'email', 'facebook')
        }),
        ('Address Information', {
            'fields': ('house_number', 'street', 'purok', 'barangay',
                      'municipality', 'province', 'zip_code')
        }),
        ('Education Information', {
            'fields': ('education', 'school_name', 'course', 'year_level',
                      'last_grade_completed')
        }),
        ('Occupation Information', {
            'fields': ('occupation', 'employer', 'job_position', 
                      'monthly_income', 'income_level')
        }),
        ('Skills and Interests', {
            'fields': ('skills', 'interests', 'talents', 'aspirations')
        }),
        ('Family Background', {
            'fields': ('father_name', 'father_occupation',
                      'mother_name', 'mother_occupation',
                      'guardian_name', 'guardian_contact',
                      'family_income', 'number_of_siblings')
        }),
        ('Health Information', {
            'fields': ('disability', 'medical_conditions')
        }),
        ('Social Information', {
            'fields': ('organization_membership', 'volunteer_experience')
        }),
        ('System Information', {
            'fields': ('needs_assessment', 'is_active', 'last_updated', 'recommendation_count')
        }),
    )
    
    def full_name_display(self, obj):
        return format_html('<strong>{}</strong>', f"{obj.first_name} {obj.last_name}")
    full_name_display.short_description = 'Full Name'
    
    def age_display(self, obj):
        return format_html('<span style="font-weight: bold;">{} yrs</span>', obj.age)
    age_display.short_description = 'Age'
    
    def registration_status_display(self, obj):
        colors = {
            'APPROVED': '#28A745',
            'PENDING': '#FFC107',
            'INACTIVE': '#DC3545',
            'REJECTED': '#6C757D',
        }
        color = colors.get(obj.registration_status, '#6C757D')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 4px 8px; border-radius: 3px; font-weight: bold; font-size: 0.9em;">{}</span>',
            color, obj.registration_status
        )
    registration_status_display.short_description = 'Reg. Status'
    
    def active_status_display(self, obj):
        icon = '✓' if obj.is_active else '✗'
        color = 'green' if obj.is_active else 'red'
        return format_html(
            '<span style="color: {}; font-weight: bold; font-size: 1.3em;">{}</span>',
            color, icon
        )
    active_status_display.short_description = 'Active'
    
    def recommendation_count(self, obj):
        from .models import IndividualRecommendation
        count = IndividualRecommendation.objects.filter(youth=obj).count()
        return format_html(
            '<span style="background-color: #007BFF; color: white; padding: 4px 8px; border-radius: 3px; font-weight: bold;">{}</span>',
            count
        )
    recommendation_count.short_description = 'Recommendations'
    
    def view_on_site(self, obj):
        return format_html('<a href="/youth/{}/" target="_blank">View Profile</a>', obj.id)
    
    def mark_as_active(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f"{updated} profile(s) marked as active.")
    mark_as_active.short_description = "Mark selected as Active"
    
    def mark_as_inactive(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f"{updated} profile(s) marked as inactive.")
    mark_as_inactive.short_description = "Mark selected as Inactive"
    
    def mark_as_registered(self, request, queryset):
        updated = queryset.update(registration_status='APPROVED')
        self.message_user(request, f"{updated} profile(s) marked as registered.")
    mark_as_registered.short_description = "Mark selected as Registered"
    
    def mark_as_pending(self, request, queryset):
        updated = queryset.update(registration_status='PENDING')
        self.message_user(request, f"{updated} profile(s) marked as pending.")
    mark_as_pending.short_description = "Mark selected as Pending"

@admin.register(Program)
class ProgramAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'status', 'availability', 
                   'start_date', 'created_date', 'created_by']
    list_filter = ['category', 'status', 'created_date']
    search_fields = ['name', 'description', 'objectives']
    readonly_fields = ['created_date', 'updated_date']
    list_per_page = 30
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'category', 'description', 'objectives')
        }),
        ('Eligibility & Requirements', {
            'fields': ('eligibility_criteria', 'requirements', 'benefits')
        }),
        ('Logistics', {
            'fields': ('duration', 'start_date', 'end_date', 'venue', 'schedule')
        }),
        ('Capacity', {
            'fields': ('slot_limit', 'current_participants', 'min_age', 'max_age')
        }),
        ('Financial', {
            'fields': ('budget', 'funding_source')
        }),
        ('AI Configuration', {
            'fields': ('target_demographics', 'success_metrics')
        }),
        ('Status', {
            'fields': ('status', 'created_by')
        }),
    )
    
    def availability(self, obj):
        return obj.availability
    availability.short_description = 'Availability'
    
    def save_model(self, request, obj, form, change):
        if not obj.created_by:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)

@admin.register(ProgramApplication)
class ProgramApplicationAdmin(admin.ModelAdmin):
    list_display = ['youth', 'program', 'application_date', 'status', 
                   'performance_rating', 'certificate_issued']
    list_filter = ['status', 'application_date', 'program__category']
    search_fields = ['youth__first_name', 'youth__last_name', 'program__name']
    readonly_fields = ['application_date']
    list_per_page = 50
    
    fieldsets = (
        ('Application Details', {
            'fields': ('youth', 'program', 'application_date', 'status')
        }),
        ('Application Materials', {
            'fields': ('motivation_letter', 'documents_submitted')
        }),
        ('Evaluation', {
            'fields': ('interview_score', 'final_rating')
        }),
        ('Timeline', {
            'fields': ('review_date', 'approved_date', 'start_date', 'completion_date')
        }),
        ('Results', {
            'fields': ('performance_rating', 'certificate_issued', 
                      'employment_outcome', 'feedback')
        }),
        ('Processing', {
            'fields': ('processed_by', 'notes')
        }),
    )
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if not request.user.is_superuser:
            qs = qs.filter(program__created_by=request.user)
        return qs

@admin.register(IndividualRecommendation)
class IndividualRecommendationAdmin(admin.ModelAdmin):
    list_display = ['youth_display', 'program_display', 'match_score_display', 
                   'confidence_level_display', 'status_display', 'date_generated']
    list_filter = ['status', 'date_generated', 'ai_model', 'program__category']
    search_fields = ['youth__first_name', 'youth__last_name', 'program__name', 'reason']
    readonly_fields = ['date_generated', 'match_score_display']
    list_per_page = 50
    actions = ['mark_accepted', 'mark_rejected', 'mark_pending']
    
    fieldsets = (
        ('Recommendation Details', {
            'fields': ('youth', 'program', 'ai_model', 'match_score', 'confidence_level')
        }),
        ('Analysis', {
            'fields': ('reason', 'strengths', 'weaknesses')
        }),
        ('Status', {
            'fields': ('status', 'date_reviewed', 'date_actioned')
        }),
        ('Feedback', {
            'fields': ('feedback_score', 'feedback_comment')
        }),
    )
    
    def youth_display(self, obj):
        return format_html(
            '<strong>{}</strong><br><small>{}</small>',
            obj.youth.full_name, f'Age: {obj.youth.age}'
        )
    youth_display.short_description = 'Youth'
    
    def program_display(self, obj):
        return format_html(
            '<strong>{}</strong><br><small>{}</small>',
            obj.program.name, f'{obj.program.category}'
        )
    program_display.short_description = 'Program'
    
    def match_score_display(self, obj):
        score = float(obj.match_score) * 100 if obj.match_score <= 1 else float(obj.match_score)
        color = 'green' if score > 70 else 'orange' if score > 50 else 'red'
        return format_html(
            '<span style="color: {}; font-weight: bold; font-size: 1.2em;">{:.0f}%</span>',
            color, score
        )
    match_score_display.short_description = 'Match Score'
    
    def confidence_level_display(self, obj):
        level = float(obj.confidence_level) * 100 if obj.confidence_level <= 1 else float(obj.confidence_level)
        return format_html(
            '<span style="font-weight: bold;">{:.0f}%</span>', level
        )
    confidence_level_display.short_description = 'Confidence'
    
    def status_display(self, obj):
        colors = {
            'PENDING': '#FFC107',
            'ACCEPTED': '#28A745',
            'REJECTED': '#DC3545',
            'APPLIED': '#007BFF',
            'COMPLETED': '#17A2B8',
        }
        color = colors.get(obj.status, '#6C757D')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 5px 10px; border-radius: 3px; font-weight: bold;">{}</span>',
            color, obj.status
        )
    status_display.short_description = 'Status'
    
    def mark_accepted(self, request, queryset):
        updated = queryset.update(status='ACCEPTED')
        self.message_user(request, f'{updated} recommendation(s) marked as accepted.')
    mark_accepted.short_description = 'Mark selected as Accepted'
    
    def mark_rejected(self, request, queryset):
        updated = queryset.update(status='REJECTED')
        self.message_user(request, f'{updated} recommendation(s) marked as rejected.')
    mark_rejected.short_description = 'Mark selected as Rejected'
    
    def mark_pending(self, request, queryset):
        updated = queryset.update(status='PENDING')
        self.message_user(request, f'{updated} recommendation(s) marked as pending.')
    mark_pending.short_description = 'Mark selected as Pending'
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related('youth', 'program', 'ai_model')

@admin.register(PredictiveOutcome)
class PredictiveOutcomeAdmin(admin.ModelAdmin):
    list_display = ['youth', 'program', 'success_probability_display', 
                   'completion_probability', 'date_predicted']
    list_filter = ['date_predicted', 'program__category']
    search_fields = ['youth__first_name', 'youth__last_name', 'program__name']
    readonly_fields = ['date_predicted']
    list_per_page = 50
    
    fieldsets = (
        ('Prediction Details', {
            'fields': ('youth', 'program', 'ai_model')
        }),
        ('Probability Predictions', {
            'fields': ('success_probability', 'completion_probability', 'employment_probability')
        }),
        ('Timeline Predictions', {
            'fields': ('predicted_completion_date', 'predicted_employment_date')
        }),
        ('Factors Analysis', {
            'fields': ('risk_factors', 'success_factors', 'improvement_suggestions')
        }),
        ('Metadata', {
            'fields': ('date_predicted', 'is_active')
        }),
    )
    
    def success_probability_display(self, obj):
        if obj.success_probability > 0.7:
            icon = '✅'
        elif obj.success_probability > 0.5:
            icon = '⚠️'
        else:
            icon = '❌'
        return format_html('{} {:.1%}', icon, obj.success_probability)
    success_probability_display.short_description = 'Success Probability'

@admin.register(AIModel)
class AIModelAdmin(admin.ModelAdmin):
    list_display = ['name', 'version', 'model_type', 'accuracy_score', 
                   'is_active', 'last_trained']
    list_filter = ['model_type', 'is_active', 'created_date']
    search_fields = ['name', 'description']
    readonly_fields = ['created_date', 'last_trained']
    
    fieldsets = (
        ('Model Information', {
            'fields': ('name', 'version', 'model_type', 'description')
        }),
        ('Performance Metrics', {
            'fields': ('accuracy_score', 'precision_score', 'recall_score', 'f1_score')
        }),
        ('Configuration', {
            'fields': ('parameters', 'features_used')
        }),
        ('Storage', {
            'fields': ('model_file', 'training_data')
        }),
        ('Status', {
            'fields': ('is_active', 'created_date', 'last_trained')
        }),
    )
    
    def performance_summary(self, obj):
        return f"Acc: {obj.accuracy_score:.2%}, F1: {obj.f1_score:.2%}"
    performance_summary.short_description = 'Performance'

@admin.register(AnalyticsSnapshot)
class AnalyticsSnapshotAdmin(admin.ModelAdmin):
    list_display = ['snapshot_date', 'total_youth', 'total_programs', 
                   'application_success_rate', 'data_quality_score']
    list_filter = ['snapshot_date']
    readonly_fields = ['snapshot_date']
    date_hierarchy = 'snapshot_date'
    
    fieldsets = (
        ('Youth Statistics', {
            'fields': ('total_youth', 'active_youth', 'youth_by_gender',
                      'youth_by_age_group', 'youth_by_education',
                      'youth_by_occupation', 'youth_by_income_level',
                      'youth_by_barangay')
        }),
        ('Program Statistics', {
            'fields': ('total_programs', 'active_programs',
                      'programs_by_category', 'program_participation')
        }),
        ('Application Statistics', {
            'fields': ('total_applications', 'applications_by_status',
                      'application_success_rate')
        }),
        ('Recommendation Statistics', {
            'fields': ('total_recommendations', 'recommendations_by_status',
                      'recommendation_acceptance_rate', 'recommendation_effectiveness')
        }),
        ('Predictive Analytics', {
            'fields': ('predicted_needs', 'trend_analysis', 'forecast')
        }),
        ('System Metrics', {
            'fields': ('data_quality_score', 'system_uptime', 'user_engagement')
        }),
    )
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser

@admin.register(BarangayOfficial)
class BarangayOfficialAdmin(admin.ModelAdmin):
    list_display = ['user', 'position', 'barangay', 'is_active', 'date_registered']
    list_filter = ['position', 'barangay', 'is_active']
    search_fields = ['user__username', 'user__first_name', 'user__last_name', 'position']
    readonly_fields = ['date_registered']
    
    fieldsets = (
        ('User Account', {
            'fields': ('user',)
        }),
        ('Official Information', {
            'fields': ('position', 'contact_number')
        }),
        ('Location', {
            'fields': ('barangay', 'municipality', 'province')
        }),
        ('Status', {
            'fields': ('is_active', 'date_registered')
        }),
    )
    
    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        if obj is None:
            # When creating new, only show users who aren't already officials
            from django.contrib.auth.models import User
            existing_officials = BarangayOfficial.objects.values_list('user_id', flat=True)
            form.base_fields['user'].queryset = User.objects.exclude(id__in=existing_officials)
        return form

@admin.register(SystemLog)
class SystemLogAdmin(admin.ModelAdmin):
    list_display = ['timestamp', 'level_display', 'category', 'module', 
                   'message_short', 'is_resolved']
    list_filter = ['level', 'category', 'is_resolved', 'timestamp']
    search_fields = ['message', 'module', 'error_code']
    readonly_fields = ['timestamp']
    date_hierarchy = 'timestamp'
    list_per_page = 100
    
    fieldsets = (
        ('Log Information', {
            'fields': ('timestamp', 'level', 'category', 'module', 'message', 'user')
        }),
        ('Details', {
            'fields': ('details', 'error_code', 'stack_trace')
        }),
        ('Resolution', {
            'fields': ('is_resolved', 'resolved_by', 'resolution', 'resolved_at')
        }),
    )
    
    def level_display(self, obj):
        colors = {
            'INFO': 'blue',
            'WARNING': 'orange',
            'ERROR': 'red',
            'CRITICAL': 'darkred',
            'DEBUG': 'gray',
        }
        color = colors.get(obj.level, 'black')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color, obj.get_level_display()
        )
    level_display.short_description = 'Level'
    
    def message_short(self, obj):
        return obj.message[:100] + '...' if len(obj.message) > 100 else obj.message
    message_short.short_description = 'Message'
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser or (obj and obj.is_resolved is False)

@admin.register(BackupRecord)
class BackupRecordAdmin(admin.ModelAdmin):
    list_display = ['backup_date', 'backup_type', 'filename', 'file_size_mb', 
                   'status', 'verified_by']
    list_filter = ['backup_type', 'status', 'backup_date']
    search_fields = ['filename', 'file_path']
    readonly_fields = ['backup_date', 'file_size']
    date_hierarchy = 'backup_date'
    
    fieldsets = (
        ('Backup Information', {
            'fields': ('backup_date', 'backup_type', 'status')
        }),
        ('File Details', {
            'fields': ('filename', 'file_path', 'file_size')
        }),
        ('Content', {
            'fields': ('tables_backed_up', 'record_count')
        }),
        ('Verification', {
            'fields': ('checksum', 'verified_by', 'verified_at')
        }),
        ('Recovery', {
            'fields': ('recovery_instructions', 'last_recovered')
        }),
    )
    
    def file_size_mb(self, obj):
        return f"{obj.file_size / (1024*1024):.2f} MB"
    file_size_mb.short_description = 'Size'
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser

admin.site.site_header = "IntelliYouth Administration"
admin.site.site_title = "IntelliYouth Admin Portal"
admin.site.index_title = "Welcome to IntelliYouth Administration"