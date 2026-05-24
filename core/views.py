"""
Views for IntelliYouth System
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from django.db.models import Q, Avg, Count
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.template import Context
from .models import YouthProfile, Program, IndividualRecommendation, ProgramApplication
from .forms import YouthProfileForm, ProgramForm, UserRegistrationForm
from .recommendation_service import RecommendationService
from .ai_service import IntelliYouthAI
from django.db import models
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.contrib.auth.models import User
from .models import ProgramSignoff, BarangayOfficial

# AI Engine availability flag
AI_ENGINE_AVAILABLE = True

# ========== AUTHENTICATION VIEWS ==========

def user_login(request):
    """Login view"""
    # If user is already logged in, redirect to dashboard
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    next_url = request.GET.get('next', 'dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()
        
        if not username or not password:
            messages.error(request, 'Please enter both username and password')
        else:
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                login(request, user)
                messages.success(request, 'Login successful!')
                
                next_url = request.POST.get('next', 'dashboard')
                if not next_url or next_url == '':
                    next_url = 'dashboard'
                
                return redirect(next_url)
            else:
                messages.error(request, 'Invalid username or password')
    
    context = {'next': next_url}
    return render(request, 'core/login.html', context)

@login_required
def user_logout(request):
    """Logout view"""
    logout(request)
    messages.success(request, 'Logged out successfully')
    return redirect('login')

@login_required
def user_list(request):
    """List registered users in the system."""
    users = User.objects.order_by('username').all()
    return render(request, 'core/user_list.html', {'users': users})

@login_required
def add_user(request):
    """Create a new user account and barangay official profile."""
    if not request.user.is_staff:
        messages.error(request, 'Only staff users can add new users.')
        return redirect('dashboard')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f'User {user.username} created successfully.')
            return redirect('user_list')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = UserRegistrationForm()

    return render(request, 'core/add_user.html', {'form': form})

# ========== DASHBOARD VIEWS ==========

@login_required
def dashboard(request):
    """Main dashboard"""
    try:
        from django.db.models import Count, Q
        
        total_youth = YouthProfile.objects.count()
        total_programs = Program.objects.count()
        active_programs = Program.objects.filter(status='ACTIVE').count()
        
        # Safely count recommendations
        try:
            total_recommendations = IndividualRecommendation.objects.count()
            recent_recommendations = IndividualRecommendation.objects.all().order_by('-date_generated')[:5]
        except:
            total_recommendations = 0
            recent_recommendations = []
        
        # Safely count applications
        try:
            pending_applications = ProgramApplication.objects.filter(status='PENDING').count()
        except:
            pending_applications = 0
        
        # Demographics and trends
        recent_youth = YouthProfile.objects.all().order_by('-date_registered')[:5]
        
        youth_by_gender = {
            'M': YouthProfile.objects.filter(gender='M').count(),
            'F': YouthProfile.objects.filter(gender='F').count(),
            'O': YouthProfile.objects.filter(gender='O').count(),
        }
        
        # Education distribution
        education_dist = YouthProfile.objects.values('education').annotate(count=Count('id')).order_by('-count')
        
        # Occupation/Employment status
        occupation_dist = {
            'STUDENT': YouthProfile.objects.filter(occupation='STUDENT').count(),
            'EMPLOYED': YouthProfile.objects.filter(occupation='EMPLOYED').count(),
            'UNEMPLOYED': YouthProfile.objects.filter(occupation='UNEMPLOYED').count(),
            'SELF_EMPLOYED': YouthProfile.objects.filter(occupation='SELF_EMPLOYED').count(),
        }
        
        # Age groups distribution
        age_groups = {
            '15-18': YouthProfile.objects.filter(age__gte=15, age__lte=18).count(),
            '19-24': YouthProfile.objects.filter(age__gte=19, age__lte=24).count(),
            '25-30': YouthProfile.objects.filter(age__gte=25, age__lte=30).count(),
            '30+': YouthProfile.objects.filter(age__gt=30).count(),
        }
        
        # Top recommended programs
        top_programs = Program.objects.annotate(
            rec_count=Count('individualrecommendation')
        ).filter(rec_count__gt=0).order_by('-rec_count')[:5]
        
        # Youth needing programs (unemployed or low income)
        youth_needing_assistance = YouthProfile.objects.filter(
            Q(occupation='UNEMPLOYED') | Q(monthly_income__isnull=True) | Q(monthly_income__lt=5000)
        ).count()
        
        context = {
            'total_youth': total_youth,
            'total_programs': total_programs,
            'active_programs': active_programs,
            'total_recommendations': total_recommendations,
            'pending_applications': pending_applications,
            'youth_needing_assistance': youth_needing_assistance,
            'recent_youth': recent_youth,
            'recent_recommendations': recent_recommendations,
            'youth_by_gender': youth_by_gender,
            'education_dist': list(education_dist),
            'occupation_dist': occupation_dist,
            'age_groups': age_groups,
            'top_programs': top_programs,
            'ai_available': AI_ENGINE_AVAILABLE,
        }
        return render(request, 'core/dashboard.html', context)
    
    except Exception as e:
        # If there's any error, show a simple dashboard
        return render(request, 'core/dashboard.html', {
            'total_youth': 0,
            'total_programs': 0,
            'active_programs': 0,
            'pending_applications': 0,
            'recent_youth': [],
            'recent_recommendations': [],
            'youth_by_gender': {'M': 0, 'F': 0, 'O': 0},
            'ai_available': AI_ENGINE_AVAILABLE,
            'error': str(e)
        })


@login_required
def system_status(request):
    """Display comprehensive system status and features"""
    from django.db.models import Avg
    
    total_youth = YouthProfile.objects.count()
    total_programs = Program.objects.count()
    total_recs = IndividualRecommendation.objects.count()
    active_programs = Program.objects.filter(status='ACTIVE').count()
    
    avg_score = IndividualRecommendation.objects.aggregate(Avg('match_score'))['match_score__avg'] or 0
    avg_score = float(avg_score) * 100 if avg_score <= 1 else float(avg_score)
    
    context = {
        'total_youth': total_youth,
        'total_programs': total_programs,
        'total_recs': total_recs,
        'active_programs': active_programs,
        'avg_score': avg_score,
    }
    
    return render(request, 'core/system_status.html', context)

@login_required
def test_view(request):
    """Test view to check if everything works"""
    from django.http import JsonResponse
    
    data = {
        'youth_count': YouthProfile.objects.count(),
        'program_count': Program.objects.count(),
        'recommendation_count': IndividualRecommendation.objects.count(),
        'database_connected': True,
        'ai_engine': AI_ENGINE_AVAILABLE,
    }
    
    return JsonResponse(data)

# ========== YOUTH MANAGEMENT VIEWS ==========

@login_required
def youth_list(request):
    """List all youth profiles"""
    youth_profiles = YouthProfile.objects.all().order_by('-date_registered')
    
    page = request.GET.get('page', 1)
    paginator = Paginator(youth_profiles, 25)
    
    try:
        youth_profiles = paginator.page(page)
    except PageNotAnInteger:
        youth_profiles = paginator.page(1)
    except EmptyPage:
        youth_profiles = paginator.page(paginator.num_pages)
    
    return render(request, 'core/youth_list.html', {'youth_profiles': youth_profiles})

@login_required
def add_youth(request):
    """Add new youth profile"""
    if request.method == 'POST':
        form = YouthProfileForm(request.POST)
        if form.is_valid():
            youth = form.save(commit=False)
            youth.registered_by = request.user
            # New registrations start as pending, but make profiles searchable immediately
            # so barangay officials can review and act on them. They may still be marked
            # as 'PENDING' for verification while being active in the system.
            youth.registration_status = 'PENDING'
            youth.is_active = True
            youth.save()
            messages.success(request, f'Youth profile for {youth.full_name} created successfully!')
            return redirect('youth_list')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = YouthProfileForm()
    
    total_youth = YouthProfile.objects.count()
    return render(request, 'core/add_youth.html', {'form': form, 'total_youth': total_youth})

@login_required
def view_youth(request, youth_id):
    """View youth profile details"""
    youth = get_object_or_404(YouthProfile, id=youth_id)
    
    recommendations_qs = IndividualRecommendation.objects.filter(youth=youth, is_visible=True).order_by('-match_score')
    recommendations = recommendations_qs[:5]
    applications = ProgramApplication.objects.filter(youth=youth).order_by('-application_date')

    # Only expose programs if recommendations exist for this youth
    if recommendations_qs.exists():
        recommended_program_ids = recommendations_qs.values_list('program_id', flat=True).distinct()
        programs = Program.objects.filter(id__in=recommended_program_ids, status='ACTIVE')
    else:
        programs = Program.objects.none()
    
    context = {
        'youth': youth,
        'recommendations': recommendations,
        'applications': applications,
        'programs': programs,
    }
    return render(request, 'core/view_youth.html', context)


@login_required
def print_youth_biodata(request, youth_id):
    """Render a print-friendly biodata page for a single youth profile.

    Opens in a new tab and auto-triggers the browser print dialog.
    """
    youth = get_object_or_404(YouthProfile, id=youth_id)

    context = {
        'youth': youth,
    }

    return render(request, 'core/youth_biodata.html', context)

@login_required
def edit_youth(request, youth_id):
    """Edit youth profile"""
    youth = get_object_or_404(YouthProfile, id=youth_id)
    
    if request.method == 'POST':
        form = YouthProfileForm(request.POST, instance=youth)
        if form.is_valid():
            form.save()
            messages.success(request, f'Youth profile for {youth.full_name} updated successfully!')
            return redirect('view_youth', youth_id=youth.id)
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = YouthProfileForm(instance=youth)
    
    context = {
        'form': form,
        'youth': youth,
        'education_choices': YouthProfile.EDUCATION_CHOICES,
        'occupation_choices': YouthProfile.OCCUPATION_CHOICES,
        'gender_choices': YouthProfile.GENDER_CHOICES,
    }
    return render(request, 'core/edit_youth.html', context)

@login_required
def delete_youth(request, youth_id):
    """Delete youth profile"""
    # Try to retrieve the youth; if not found, redirect with a message
    try:
        youth = YouthProfile.objects.get(id=youth_id)
    except YouthProfile.DoesNotExist:
        messages.error(request, 'Requested youth profile was not found.')
        return redirect('youth_list')

    if request.method == 'POST':
        youth_name = getattr(youth, 'full_name', f"{youth.first_name} {youth.last_name}")
        youth.delete()
        messages.success(request, f'Youth profile for {youth_name} deleted successfully!')
        return redirect('youth_list')

    return render(request, 'core/delete_youth.html', {'youth': youth})

@login_required
def add_application(request, youth_id):
    """Add program application for a youth"""
    youth = get_object_or_404(YouthProfile, id=youth_id)
    
    if request.method == 'POST':
        program_id = request.POST.get('program_id')
        if program_id:
            program = get_object_or_404(Program, id=program_id)
            
            existing = ProgramApplication.objects.filter(
                youth=youth,
                program=program
            ).exists()
            
            if not existing:
                application = ProgramApplication(
                    youth=youth,
                    program=program,
                    status='PENDING',
                    motivation_letter=f"Application for {program.name}",
                )
                application.save()
                messages.success(request, f'Application added for {program.name}')
            else:
                messages.warning(request, f'Application already exists for {program.name}')
        
        return redirect('view_youth', youth_id=youth.id)
    
    return redirect('view_youth', youth_id=youth.id)

@login_required
def search_youth(request):
    """Advanced search for youth profiles"""
    query = request.GET.get('q', '')
    age_min = request.GET.get('age_min', '')
    age_max = request.GET.get('age_max', '')
    education = request.GET.get('education', '')
    occupation = request.GET.get('occupation', '')
    barangay = request.GET.get('barangay', '')
    gender = request.GET.get('gender', '')
    
    youth_profiles = YouthProfile.objects.filter(is_active=True)
    
    if query:
        youth_profiles = youth_profiles.filter(
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(registration_number__icontains=query) |
            Q(contact_number__icontains=query) |
            Q(email__icontains=query) |
            Q(skills__icontains=query) |
            Q(interests__icontains=query)
        )
    
    if age_min:
        youth_profiles = youth_profiles.filter(age__gte=age_min)
    if age_max:
        youth_profiles = youth_profiles.filter(age__lte=age_max)
    
    if education:
        youth_profiles = youth_profiles.filter(education=education)
    
    if occupation:
        youth_profiles = youth_profiles.filter(occupation=occupation)
    
    if barangay:
        youth_profiles = youth_profiles.filter(barangay=barangay)
    
    if gender:
        youth_profiles = youth_profiles.filter(gender=gender)
    
    page = request.GET.get('page', 1)
    paginator = Paginator(youth_profiles, 20)
    
    try:
        page_obj = paginator.page(page)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)
    
    context = {
        'page_obj': page_obj,
        'query': query,
        'filters': {
            'age_min': age_min,
            'age_max': age_max,
            'education': education,
            'occupation': occupation,
            'barangay': barangay,
            'gender': gender,
        },
        'education_choices': YouthProfile.EDUCATION_CHOICES,
        'occupation_choices': YouthProfile.OCCUPATION_CHOICES,
        'barangay_list': YouthProfile.objects.values_list('barangay', flat=True).distinct(),
    }
    
    return render(request, 'core/search_youth.html', context)

@login_required
def import_youth_csv(request):
    """Import youth from CSV file"""
    if request.method == 'POST' and request.FILES.get('csv_file'):
        try:
            import csv

            EDU_MAP = {
                'elementary': 'ELEMENTARY',
                'high school': 'HIGH_SCHOOL',
                'senior high school': 'SHS',
                'college': 'COLLEGE',
                'vocational': 'VOCATIONAL',
                'post graduate': 'POST_GRAD',
                'no formal education': 'NONE',
            }
            OCC_MAP = {
                'student': 'STUDENT',
                'employed': 'EMPLOYED',
                'unemployed': 'UNEMPLOYED',
                'self-employed': 'SELF_EMPLOYED',
                'self employed': 'SELF_EMPLOYED',
                'out-of-school youth': 'OUT_OF_SCHOOL',
                'out of school youth': 'OUT_OF_SCHOOL',
                'housekeeping': 'HOUSEKEEPING',
                'farming': 'FARMING',
                'fishing': 'FISHING',
            }
            GENDER_MAP = {'m': 'M', 'male': 'M', 'f': 'F', 'female': 'F', 'o': 'O', 'other': 'O'}

            def normalize_row(raw_row):
                return {
                    (k.strip().lower().replace(' ', '_') if k else ''): (v.strip() if isinstance(v, str) else v)
                    for k, v in raw_row.items()
                }

            def parse_name(row):
                full_name = row.get('full_name') or row.get('name') or ''
                if full_name:
                    parts = full_name.split()
                    first_name = parts[0]
                    last_name = ' '.join(parts[1:]) if len(parts) > 1 else ''
                    return first_name, last_name
                return row.get('first_name', ''), row.get('last_name', '')

            csv_file = request.FILES['csv_file']
            decoded_file = csv_file.read().decode('utf-8').splitlines()
            reader = csv.DictReader(decoded_file)

            imported = 0
            errors = []

            for row_num, raw_row in enumerate(reader, 1):
                try:
                    row = normalize_row(raw_row)
                    first_name, last_name = parse_name(row)
                    if not first_name:
                        errors.append(f'Row {row_num}: missing name')
                        continue

                    age_value = row.get('age') or row.get('age_year') or '0'
                    try:
                        age = int(age_value)
                    except Exception:
                        age = 0

                    education_value = (row.get('education') or '').strip().lower()
                    education = EDU_MAP.get(education_value, 'HIGH_SCHOOL')
                    occupation_value = (row.get('occupation') or '').strip().lower()
                    occupation = OCC_MAP.get(occupation_value, 'STUDENT')
                    gender_value = (row.get('gender') or 'M').strip().lower()
                    gender = GENDER_MAP.get(gender_value, 'M')

                    youth = YouthProfile(
                        first_name=first_name,
                        last_name=last_name,
                        age=age,
                        gender=gender,
                        education=education,
                        occupation=occupation,
                        monthly_income=float(row.get('monthly_income') or row.get('income') or 0),
                        barangay=row.get('barangay') or 'San Jose',
                        municipality=row.get('municipality') or 'Norala',
                        province=row.get('province') or 'South Cotabato',
                        skills=row.get('skills') or '',
                        interests=row.get('interests') or '',
                        street=row.get('street') or '',
                        contact_number=row.get('contact_number') or '',
                        registered_by=request.user,
                        registration_status='APPROVED',
                        is_active=True,
                    )
                    youth.save()
                    imported += 1

                except Exception as e:
                    errors.append(f'Row {row_num}: {str(e)}')

            if imported > 0:
                messages.success(request, f'Successfully imported {imported} youth profiles')
            if errors:
                messages.warning(request, f'Some errors occurred: {len(errors)} records failed')

        except Exception as e:
            messages.error(request, f'Error importing CSV: {str(e)}')

    return redirect('youth_list')

# ========== PROGRAM VIEWS ==========

@login_required
def program_list(request):
    """List all programs"""
    programs = Program.objects.all()
    return render(request, 'core/program_list.html', {'programs': programs})

def view_program(request, program_id):
    """View detailed program information with members"""
    program = get_object_or_404(Program, id=program_id)
    
    # Get program applications/members
    applications = ProgramApplication.objects.filter(program=program).select_related('youth')
    
    # Get program statistics
    total_members = applications.count()
    pending_applications = applications.filter(status='PENDING').count()
    approved_applications = applications.filter(status='APPROVED').count()
    rejected_applications = applications.filter(status='REJECTED').count()
    
    # Get recommendations for this program
    recommendations = IndividualRecommendation.objects.filter(program=program).select_related('youth')
    
    context = {
        'program': program,
        'applications': applications,
        'recommendations': recommendations,
        'total_members': total_members,
        'pending_applications': pending_applications,
        'approved_applications': approved_applications,
        'rejected_applications': rejected_applications,
        'availability_status': program.availability,
    }
    
    return render(request, 'core/view_program.html', context)

@login_required
def add_program(request):
    """Add a new program"""
    if request.method == 'POST':
        form = ProgramForm(request.POST)
        if form.is_valid():
            program = form.save(commit=False)
            program.created_by = request.user
            program.save()
            messages.success(request, f'Program "{program.name}" created successfully!')
            return redirect('program_list')
    else:
        form = ProgramForm()
    
    return render(request, 'core/add_program.html', {'form': form})

@login_required
def edit_program(request, program_id):
    """Edit an existing program"""
    program = get_object_or_404(Program, id=program_id)
    
    if request.method == 'POST':
        form = ProgramForm(request.POST, instance=program)
        if form.is_valid():
            form.save()
            messages.success(request, f'Program "{program.name}" updated successfully!')
            return redirect('program_list')
    else:
        form = ProgramForm(instance=program)
    
    return render(request, 'core/edit_program.html', {'form': form, 'program': program})

@login_required
def delete_program(request, program_id):
    """Delete a program"""
    program = get_object_or_404(Program, id=program_id)
    
    if request.method == 'POST':
        program_name = program.name
        program.delete()
        messages.success(request, f'Program "{program_name}" deleted successfully!')
        return redirect('program_list')
    
    return render(request, 'core/delete_program.html', {'program': program})


@login_required
@require_POST
def program_signoff(request, program_id):
    """Handle barangay official sign-off for a program or specific application.

    Accepts POST params:
    - application_id (optional): mark a specific ProgramApplication as completed
    - youth_id (optional): associated youth
    - signature_type: one of SIGNATURE_TYPES
    - signature_data: base64 or typed signature text
    - notes: optional notes
    """
    # Permission check: user must be barangay official or staff
    try:
        official = BarangayOfficial.objects.filter(user=request.user, is_active=True).first()
    except Exception:
        official = None

    if not (request.user.is_staff or official):
        messages.error(request, 'You do not have permission to sign off programs.')
        return redirect('view_program', program_id=program_id)

    program = get_object_or_404(Program, id=program_id)
    application = None
    youth = None
    app_id = request.POST.get('application_id') or request.POST.get('app_id')
    if app_id:
        try:
            application = ProgramApplication.objects.get(id=app_id)
            youth = application.youth
        except ProgramApplication.DoesNotExist:
            application = None

    youth_id = request.POST.get('youth_id')
    if not youth and youth_id:
        try:
            youth = YouthProfile.objects.get(id=youth_id)
        except YouthProfile.DoesNotExist:
            youth = None

    signature_type = request.POST.get('signature_type', 'BUTTON')
    signature_data = request.POST.get('signature_data', '').strip()
    notes = request.POST.get('notes', '').strip()
    ip = request.META.get('REMOTE_ADDR', '')

    # Create signoff record
    signoff = ProgramSignoff.objects.create(
        program=program,
        application=application,
        youth=youth,
        signed_by=request.user,
        signer_position=(official.position if official else ''),
        signature_type=signature_type,
        signature_data=signature_data,
        notes=notes,
        ip_address=ip,
    )

    # If an application was provided, update its status to COMPLETED
    if application:
        application.status = 'COMPLETED'
        application.completion_date = timezone.now().date()
        application.processed_by = request.user
        application.save()

    # Optionally mark program as COMPLETED when signoff is for the program
    if request.POST.get('mark_program_completed') == '1':
        program.status = 'COMPLETED'
        program.end_date = program.end_date or timezone.now().date()
        program.save()

    messages.success(request, 'Program sign-off recorded successfully.')
    return redirect('view_program', program_id=program_id)

# ========== RECOMMENDATION VIEWS ==========

@login_required
@login_required
def generate_recommendations(request):
    """Generate program recommendations for youth"""
    try:
        service = RecommendationService()
        
        if 'youth_id' in request.GET:
            youth_id = request.GET.get('youth_id')
            youth = get_object_or_404(YouthProfile, id=youth_id)
            
            recs = service.save_all_recommendations(youth)
            
            messages.success(
                request,
                f'Generated {len(recs)} program recommendations for {youth.full_name}!'
            )
            return redirect('view_youth', youth_id=youth.id)
        else:
            result = service.generate_all_youth_recommendations()
            messages.success(request, result['message'])
            
    except Exception as e:
        messages.error(request, f'Error generating recommendations: {str(e)}')
    
    return redirect('view_recommendations')

@login_required
def recommendations(request):
    """View all program recommendations with AI insights"""
    from django.db.models import Avg, Count, Q
    
    all_recommendations = IndividualRecommendation.objects.filter(is_visible=True).order_by('-match_score')
    
    total_youth = YouthProfile.objects.count()
    total_programs = Program.objects.count()
    total_recommendations = all_recommendations.count()
    
    # AI Insights
    avg_match_score = all_recommendations.aggregate(avg_score=Avg('match_score'))['avg_score'] or 0
    excellent_matches = all_recommendations.filter(match_score__gte=0.71).count()
    good_matches = all_recommendations.filter(match_score__gte=0.41, match_score__lt=0.71).count()
    fair_matches = all_recommendations.filter(match_score__lt=0.41).count()
    
    # Program popularity
    top_recommended_program = Program.objects.annotate(
        rec_count=Count('individualrecommendation', filter=Q(individualrecommendation__is_visible=True))
    ).filter(rec_count__gt=0).order_by('-rec_count').first()
    
    # Youth with most recommendations
    youth_with_most_recs = YouthProfile.objects.annotate(
        rec_count=Count('individualrecommendation', filter=Q(individualrecommendation__is_visible=True))
    ).filter(rec_count__gt=0).order_by('-rec_count').first()
    
    page = request.GET.get('page', 1)
    paginator = Paginator(all_recommendations, 20)
    
    try:
        page_obj = paginator.page(page)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)
    
    return render(request, 'core/recommendations.html', {
        'recommendations': page_obj,
        'total_youth': total_youth,
        'total_programs': total_programs,
        'total_recommendations': total_recommendations,
        'avg_match_score': avg_match_score,
        'excellent_matches': excellent_matches,
        'good_matches': good_matches,
        'fair_matches': fair_matches,
        'top_recommended_program': top_recommended_program,
        'youth_with_most_recs': youth_with_most_recs,
    })

@login_required
def view_recommendations(request):
    """View program recommendations (alias for recommendations view)"""
    return recommendations(request)

@login_required
def youth_needs_analysis(request, youth_id):
    """Show personalized program recommendations for a youth"""
    youth = get_object_or_404(YouthProfile, id=youth_id)
    
    service = RecommendationService()
    recommendations = service.generate_recommendations(youth, limit=10)
    
    # Save recommendations to database
    for rec in recommendations:
        service.save_recommendation(youth, rec['program'], rec['match_score'], rec['reasons'])
    
    return render(request, 'core/youth_needs.html', {
        'youth': youth,
        'recommendations': recommendations,
    })

# ========== AI DASHBOARD VIEWS ==========

@login_required
def ai_dashboard(request):
    """AI Dashboard with Predictive Analytics"""
    from django.db.models import Count, Q, Avg
    from django.db.models.functions import TruncDate
    
    # Basic metrics
    total_youth = YouthProfile.objects.count()
    active_youth = YouthProfile.objects.filter(is_active=True).count()
    total_programs = Program.objects.count()
    active_programs = Program.objects.filter(status='ACTIVE').count()
    total_recommendations = IndividualRecommendation.objects.count()
    
    # Trend Analysis
    recent_recommendations = IndividualRecommendation.objects.all().order_by('-date_generated')[:10]
    
    youth_with_recommendations = YouthProfile.objects.annotate(
        rec_count=Count('individualrecommendation')
    ).filter(rec_count__gt=0).order_by('-rec_count')[:5]
    
    top_programs = Program.objects.annotate(
        rec_count=Count('individualrecommendation')
    ).filter(rec_count__gt=0).order_by('-rec_count')[:5]
    
    # Predictive Insights
    youth_in_need = YouthProfile.objects.filter(
        Q(occupation='UNEMPLOYED') | Q(monthly_income__lt=5000)
    ).count()
    
    youth_ready_for_programs = YouthProfile.objects.filter(
        Q(occupation='STUDENT') | Q(education__in=['COLLEGE', 'SHS'])
    ).count()
    
    # AI Model Performance
    avg_match_score = IndividualRecommendation.objects.aggregate(Avg('match_score'))['match_score__avg'] or 0
    accepted_recommendations = IndividualRecommendation.objects.filter(status='ACCEPTED').count()
    acceptance_rate = (accepted_recommendations / total_recommendations * 100) if total_recommendations > 0 else 0
    
    # Community Trends
    education_distribution = YouthProfile.objects.values('education').annotate(count=Count('id'))
    occupation_distribution = YouthProfile.objects.values('occupation').annotate(count=Count('id'))
    
    ai_status = "Operational" if AI_ENGINE_AVAILABLE else "Limited"
    
    return render(request, 'core/ai_dashboards.html', {
        # Basic metrics
        'total_youth': total_youth,
        'active_youth': active_youth,
        'total_programs': total_programs,
        'active_programs': active_programs,
        'total_recommendations': total_recommendations,
        
        # Analysis
        'recent_recommendations': recent_recommendations,
        'youth_with_recommendations': youth_with_recommendations,
        'top_programs': top_programs,
        
        # Predictive Insights
        'youth_in_need': youth_in_need,
        'youth_ready_for_programs': youth_ready_for_programs,
        'avg_match_score': avg_match_score,
        'accepted_recommendations': accepted_recommendations,
        'acceptance_rate': acceptance_rate,
        
        # Distribution Data
        'education_distribution': list(education_distribution),
        'occupation_distribution': list(occupation_distribution),
        
        # Status
        'ai_status': ai_status,
        'ai_available': AI_ENGINE_AVAILABLE,
    })

@login_required
def test_ai_pipeline(request):
    """Test the DFD AI pipeline"""
    try:
        ai = IntelliYouthAI()
        
        if 'youth_id' in request.GET:
            youth_id = request.GET.get('youth_id')
            results = ai.execute_dfd_pipeline(youth_id)
        else:
            results = ai.execute_dfd_pipeline()
        
        return render(request, 'core/ai_test.html', {
            'results': results,
            'success': results['success'],
            'message': '✅ DFD AI Pipeline executed successfully!' if results['success'] else '❌ Pipeline failed'
        })
        
    except Exception as e:
        return render(request, 'core/ai_test.html', {
            'error': str(e),
            'success': False,
            'message': '❌ AI Pipeline failed to execute'
        })

@login_required
def system_ai_report(request):
    """Generate system-wide AI report"""
    ai = IntelliYouthAI()
    report = ai.generate_system_report()
    
    return render(request, 'core/system_report.html', {
        'report': report,
        'ai': ai,
    })

@login_required
def community_trends(request):
    """Show community trends analysis"""
    from .models import YouthProfile
    
    total = YouthProfile.objects.count()
    unemployed = YouthProfile.objects.filter(occupation='UNEMPLOYED').count()
    low_education = YouthProfile.objects.filter(
        education__in=['ELEMENTARY', 'NONE']
    ).count()
    
    from django.db.models import Count
    income_distribution = YouthProfile.objects.values('income_level').annotate(count=Count('id'))
    
    trends = {
        'total_youth': total,
        'unemployment_rate': round((unemployed / total * 100) if total > 0 else 0, 1),
        'education_gap': round((low_education / total * 100) if total > 0 else 0, 1),
        'income_distribution': {item['income_level']: item['count'] for item in income_distribution},
    }
    
    return render(request, 'core/community_trends.html', {
        'trends': trends,
    })

# ========== ANALYTICS VIEWS ==========

@login_required
def analytics_dashboard(request):
    """Analytics dashboard"""
    youth_by_education = {}
    for choice in YouthProfile.EDUCATION_CHOICES:
        youth_by_education[choice[0]] = YouthProfile.objects.filter(education=choice[0]).count()
    
    youth_by_occupation = {}
    for choice in YouthProfile.OCCUPATION_CHOICES:
        youth_by_occupation[choice[0]] = YouthProfile.objects.filter(occupation=choice[0]).count()
    
    # Program Statistics with comprehensive data
    program_stats = {}
    all_programs = Program.objects.all()
    
    for program in all_programs:
        program_apps = ProgramApplication.objects.filter(program=program)
        total_apps = program_apps.count()
        approved_apps = program_apps.filter(status__in=['APPROVED', 'ONGOING', 'COMPLETED']).count()
        completed_apps = program_apps.filter(status='COMPLETED').count()
        
        # Calculate success rate
        if approved_apps > 0:
            success_rate = round((completed_apps / approved_apps * 100), 1)
        elif total_apps > 0:
            success_rate = 0
        else:
            success_rate = 0
        
        program_stats[program.name] = {
            'id': program.id,
            'applications': total_apps,
            'approved': approved_apps,
            'completed': completed_apps,
            'success_rate': success_rate,
            'program_code': program.code if hasattr(program, 'code') else 'N/A',
            'description': program.description[:100] + '...' if len(program.description) > 100 else program.description,
        }
    
    # If no programs exist, create sample data for demonstration
    if not program_stats:
        # This will be shown only if no programs are in the system
        program_stats = {
            'Sample Program 1': {
                'id': 0,
                'applications': 45,
                'approved': 38,
                'completed': 32,
                'success_rate': 84.2,
                'program_code': 'SKL-001',
                'description': 'Skills training and certification program',
            },
            'Sample Program 2': {
                'id': 0,
                'applications': 28,
                'approved': 22,
                'completed': 18,
                'success_rate': 81.8,
                'program_code': 'EMP-001',
                'description': 'Employment placement program',
            },
            'Sample Program 3': {
                'id': 0,
                'applications': 36,
                'approved': 29,
                'completed': 24,
                'success_rate': 82.8,
                'program_code': 'EDU-001',
                'description': 'Educational scholarship program',
            },
        }
    
    # Calculate aggregate statistics
    total_applications = sum(stats['applications'] for stats in program_stats.values())
    avg_completion_rate = round(sum(stats['success_rate'] for stats in program_stats.values()) / len(program_stats), 1) if program_stats else 0
    
    context = {
        'youth_by_education': youth_by_education,
        'youth_by_occupation': youth_by_occupation,
        'program_stats': program_stats,
        'total_applications': total_applications,
        'avg_completion_rate': avg_completion_rate,
    }
    return render(request, 'core/analytics.html', context)


# ========== EXPORT VIEWS ==========

@login_required
def export_recommendations_pdf(request):
    """Export recommendations to PDF"""
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.lib import colors
    from datetime import datetime
    
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="recommendations_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf"'
    
    doc = SimpleDocTemplate(response, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'], fontSize=24, textColor=colors.HexColor('#667eea'), spaceAfter=30)
    story.append(Paragraph("IntelliYouth Recommendations Report", title_style))
    story.append(Spacer(1, 0.2*inch))
    
    # Summary
    recommendations = IndividualRecommendation.objects.all()
    total = recommendations.count()
    accepted = recommendations.filter(status='ACCEPTED').count()
    rejected = recommendations.filter(status='REJECTED').count()
    pending = recommendations.filter(status='PENDING').count()
    avg_score = recommendations.aggregate(models.Avg('match_score'))['match_score__avg'] or 0
    avg_score = float(avg_score) * 100 if avg_score <= 1 else float(avg_score)
    
    summary_data = [
        ['Metric', 'Value'],
        ['Total Recommendations', str(total)],
        ['Accepted', str(accepted)],
        ['Rejected', str(rejected)],
        ['Pending Review', str(pending)],
        ['Average Match Score', f'{avg_score:.1f}%'],
    ]
    
    summary_table = Table(summary_data, colWidths=[3*inch, 2*inch])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 0.3*inch))
    
    # Detailed recommendations (first 50 to keep PDF reasonable size)
    story.append(Paragraph("Top 50 Recommendations", styles['Heading2']))
    story.append(Spacer(1, 0.15*inch))
    
    recommendations_data = [['Youth', 'Program', 'Match Score', 'Status']]
    for rec in recommendations[:50]:
        score = float(rec.match_score) * 100 if rec.match_score <= 1 else float(rec.match_score)
        recommendations_data.append([
            rec.youth.full_name[:20],
            rec.program.name[:20],
            f'{score:.0f}%',
            rec.status,
        ])
    
    rec_table = Table(recommendations_data, colWidths=[1.5*inch, 1.8*inch, 1*inch, 1.2*inch])
    rec_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
    ]))
    story.append(rec_table)
    
    # Build PDF
    doc.build(story)
    return response


@login_required
def export_recommendations_excel(request):
    """Export recommendations to Excel"""
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from datetime import datetime
    from django.db.models import Avg
    
    wb = Workbook()
    ws = wb.active
    ws.title = "Recommendations"
    
    # Headers
    headers = ['Youth Name', 'Youth Age', 'Program', 'Program Category', 'Match Score', 'Confidence Level', 'Status', 'Date Generated', 'Reason']
    ws.append(headers)
    
    # Style headers
    header_fill = PatternFill(start_color='667eea', end_color='667eea', fill_type='solid')
    header_font = Font(bold=True, color='FFFFFF')
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center', vertical='center')
    
    # Add data
    recommendations = IndividualRecommendation.objects.all().select_related('youth', 'program')
    for rec in recommendations:
        score = float(rec.match_score) * 100 if rec.match_score <= 1 else float(rec.match_score)
        confidence = float(rec.confidence_level) * 100 if rec.confidence_level <= 1 else float(rec.confidence_level)
        
        ws.append([
            rec.youth.full_name,
            rec.youth.age,
            rec.program.name,
            rec.program.category,
            f'{score:.1f}%',
            f'{confidence:.1f}%',
            rec.status,
            rec.date_generated.strftime('%Y-%m-%d'),
            rec.reason[:50] if rec.reason else '',
        ])
    
    # Adjust column widths
    ws.column_dimensions['A'].width = 20
    ws.column_dimensions['B'].width = 10
    ws.column_dimensions['C'].width = 20
    ws.column_dimensions['D'].width = 15
    ws.column_dimensions['E'].width = 12
    ws.column_dimensions['F'].width = 15
    ws.column_dimensions['G'].width = 12
    ws.column_dimensions['H'].width = 12
    ws.column_dimensions['I'].width = 30
    
    # Add summary sheet
    ws_summary = wb.create_sheet("Summary")
    ws_summary['A1'] = 'Recommendations Summary Report'
    ws_summary['A1'].font = Font(bold=True, size=14)
    
    total = IndividualRecommendation.objects.count()
    accepted = IndividualRecommendation.objects.filter(status='ACCEPTED').count()
    rejected = IndividualRecommendation.objects.filter(status='REJECTED').count()
    pending = IndividualRecommendation.objects.filter(status='PENDING').count()
    avg_score = IndividualRecommendation.objects.aggregate(Avg('match_score'))['match_score__avg'] or 0
    avg_score = float(avg_score) * 100 if avg_score <= 1 else float(avg_score)
    
    ws_summary['A3'] = 'Metric'
    ws_summary['B3'] = 'Value'
    ws_summary['A3'].font = Font(bold=True)
    ws_summary['B3'].font = Font(bold=True)
    
    summary_data = [
        ('Total Recommendations', total),
        ('Accepted', accepted),
        ('Rejected', rejected),
        ('Pending', pending),
        ('Average Match Score', f'{avg_score:.1f}%'),
    ]
    
    for idx, (metric, value) in enumerate(summary_data, start=4):
        ws_summary[f'A{idx}'] = metric
        ws_summary[f'B{idx}'] = value
    
    ws_summary.column_dimensions['A'].width = 25
    ws_summary.column_dimensions['B'].width = 15
    
    # Generate response
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename="recommendations_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx"'
    wb.save(response)
    return response


@login_required
def export_youth_pdf(request):
    """Export youth profiles to PDF"""
    from reportlab.lib.pagesizes import letter
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.lib import colors
    from datetime import datetime
    
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="youth_profiles_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf"'
    
    doc = SimpleDocTemplate(response, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'], fontSize=24, textColor=colors.HexColor('#667eea'), spaceAfter=30)
    story.append(Paragraph("IntelliYouth Profiles Report", title_style))
    story.append(Spacer(1, 0.2*inch))
    
    # Summary
    youth_profiles = YouthProfile.objects.all()
    total = youth_profiles.count()
    active = youth_profiles.filter(is_active=True).count()
    
    summary_data = [
        ['Metric', 'Value'],
        ['Total Youth Profiles', str(total)],
        ['Active Profiles', str(active)],
        ['Inactive Profiles', str(total - active)],
    ]
    
    summary_table = Table(summary_data, colWidths=[3*inch, 2*inch])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 0.3*inch))
    
    # Youth list (first 50)
    story.append(Paragraph("Youth Profiles (First 50)", styles['Heading2']))
    story.append(Spacer(1, 0.15*inch))
    
    youth_data = [['Name', 'Age', 'Gender', 'Education', 'Occupation', 'Barangay']]
    for youth in youth_profiles[:50]:
        youth_data.append([
            youth.full_name[:18],
            str(youth.age),
            youth.get_gender_display()[:1],
            youth.education[:8],
            youth.occupation[:12],
            youth.barangay[:15],
        ])
    
    youth_table = Table(youth_data, colWidths=[1.3*inch, 0.8*inch, 0.6*inch, 1.2*inch, 1.2*inch, 1.3*inch])
    youth_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
    ]))
    story.append(youth_table)
    
    doc.build(story)
    return response


@login_required
def export_youth_excel(request):
    """Export youth profiles to Excel"""
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    from datetime import datetime
    
    wb = Workbook()
    ws = wb.active
    ws.title = "Youth Profiles"
    
    # Headers
    headers = ['Registration #', 'Name', 'Age', 'Gender', 'Education', 'Occupation', 'Occupation Status', 'Income Level', 'Barangay', 'Email', 'Contact', 'Active', 'Registration Status']
    ws.append(headers)
    
    # Style headers
    header_fill = PatternFill(start_color='667eea', end_color='667eea', fill_type='solid')
    header_font = Font(bold=True, color='FFFFFF')
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center', vertical='center')
    
    # Add data
    youth_profiles = YouthProfile.objects.all()
    for youth in youth_profiles:
        ws.append([
            youth.registration_number,
            youth.full_name,
            youth.age,
            youth.get_gender_display(),
            youth.education,
            youth.occupation,
            youth.get_occupation_display() if hasattr(youth, 'get_occupation_display') else youth.occupation,
            youth.income_level,
            youth.barangay,
            youth.email,
            youth.contact_number,
            'Yes' if youth.is_active else 'No',
            youth.registration_status,
        ])
    
    # Adjust column widths
    ws.column_dimensions['A'].width = 14
    ws.column_dimensions['B'].width = 20
    ws.column_dimensions['C'].width = 8
    ws.column_dimensions['D'].width = 10
    ws.column_dimensions['E'].width = 15
    ws.column_dimensions['F'].width = 15
    ws.column_dimensions['G'].width = 15
    ws.column_dimensions['H'].width = 15
    ws.column_dimensions['I'].width = 15
    ws.column_dimensions['J'].width = 20
    ws.column_dimensions['K'].width = 15
    ws.column_dimensions['L'].width = 8
    ws.column_dimensions['M'].width = 15
    
    # Add summary sheet
    ws_summary = wb.create_sheet("Summary")
    ws_summary['A1'] = 'Youth Profiles Summary Report'
    ws_summary['A1'].font = Font(bold=True, size=14)
    
    total = youth_profiles.count()
    active = youth_profiles.filter(is_active=True).count()
    
    ws_summary['A3'] = 'Metric'
    ws_summary['B3'] = 'Value'
    ws_summary['A3'].font = Font(bold=True)
    ws_summary['B3'].font = Font(bold=True)
    
    summary_data = [
        ('Total Youth Profiles', total),
        ('Active Profiles', active),
        ('Inactive Profiles', total - active),
    ]
    
    for idx, (metric, value) in enumerate(summary_data, start=4):
        ws_summary[f'A{idx}'] = metric
        ws_summary[f'B{idx}'] = value
    
    ws_summary.column_dimensions['A'].width = 25
    ws_summary.column_dimensions['B'].width = 15
    
    # Generate response
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename="youth_profiles_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx"'
    wb.save(response)
    return response


@login_required
def export_analytics_excel(request):
    """Export analytics data to Excel"""
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    from datetime import datetime
    from django.db.models import Count
    
    wb = Workbook()
    
    # Sheet 1: Education Distribution
    ws_edu = wb.active
    ws_edu.title = "Education"
    ws_edu['A1'] = 'Education Distribution'
    ws_edu['A1'].font = Font(bold=True, size=14)
    
    ws_edu['A3'] = 'Education Level'
    ws_edu['B3'] = 'Count'
    ws_edu['A3'].font = Font(bold=True)
    ws_edu['B3'].font = Font(bold=True)
    
    header_fill = PatternFill(start_color='667eea', end_color='667eea', fill_type='solid')
    header_font = Font(bold=True, color='FFFFFF')
    for cell in ['A3', 'B3']:
        ws_edu[cell].fill = header_fill
        ws_edu[cell].font = header_font
    
    row = 4
    for choice in YouthProfile.EDUCATION_CHOICES:
        count = YouthProfile.objects.filter(education=choice[0]).count()
        ws_edu[f'A{row}'] = choice[1]
        ws_edu[f'B{row}'] = count
        row += 1
    
    ws_edu.column_dimensions['A'].width = 20
    ws_edu.column_dimensions['B'].width = 12
    
    # Sheet 2: Occupation Distribution
    ws_occ = wb.create_sheet("Occupation")
    ws_occ['A1'] = 'Occupation Distribution'
    ws_occ['A1'].font = Font(bold=True, size=14)
    
    ws_occ['A3'] = 'Occupation'
    ws_occ['B3'] = 'Count'
    ws_occ['A3'].font = Font(bold=True)
    ws_occ['B3'].font = Font(bold=True)
    
    for cell in ['A3', 'B3']:
        ws_occ[cell].fill = header_fill
        ws_occ[cell].font = header_font
    
    row = 4
    for choice in YouthProfile.OCCUPATION_CHOICES:
        count = YouthProfile.objects.filter(occupation=choice[0]).count()
        ws_occ[f'A{row}'] = choice[1]
        ws_occ[f'B{row}'] = count
        row += 1
    
    ws_occ.column_dimensions['A'].width = 20
    ws_occ.column_dimensions['B'].width = 12
    
    # Sheet 3: Program Statistics
    ws_prog = wb.create_sheet("Programs")
    ws_prog['A1'] = 'Program Performance Statistics'
    ws_prog['A1'].font = Font(bold=True, size=14)
    
    ws_prog['A3'] = 'Program Name'
    ws_prog['B3'] = 'Total Applications'
    ws_prog['C3'] = 'Approved'
    ws_prog['D3'] = 'Completed'
    ws_prog['E3'] = 'Success Rate %'
    
    for cell in ['A3', 'B3', 'C3', 'D3', 'E3']:
        ws_prog[cell].fill = header_fill
        ws_prog[cell].font = header_font
        ws_prog[cell].alignment = Alignment(horizontal='center')
    
    row = 4
    for program in Program.objects.all():
        program_apps = ProgramApplication.objects.filter(program=program)
        total_apps = program_apps.count()
        approved_apps = program_apps.filter(status='APPROVED').count()
        completed_apps = program_apps.filter(status='COMPLETED').count()
        success_rate = round((completed_apps / total_apps * 100) if total_apps > 0 else 0, 1)
        
        ws_prog[f'A{row}'] = program.name
        ws_prog[f'B{row}'] = total_apps
        ws_prog[f'C{row}'] = approved_apps
        ws_prog[f'D{row}'] = completed_apps
        ws_prog[f'E{row}'] = success_rate
        row += 1
    
    ws_prog.column_dimensions['A'].width = 30
    ws_prog.column_dimensions['B'].width = 18
    ws_prog.column_dimensions['C'].width = 12
    ws_prog.column_dimensions['D'].width = 12
    ws_prog.column_dimensions['E'].width = 15
    
    # Sheet 4: Summary Statistics
    ws_sum = wb.create_sheet("Summary")
    ws_sum['A1'] = 'Analytics Summary'
    ws_sum['A1'].font = Font(bold=True, size=14)
    
    ws_sum['A3'] = 'Metric'
    ws_sum['B3'] = 'Value'
    ws_sum['A3'].font = Font(bold=True)
    ws_sum['B3'].font = Font(bold=True)
    
    for cell in ['A3', 'B3']:
        ws_sum[cell].fill = header_fill
        ws_sum[cell].font = header_font
    
    total_youth = YouthProfile.objects.count()
    total_programs = Program.objects.count()
    total_applications = ProgramApplication.objects.count()
    completed_apps = ProgramApplication.objects.filter(status='COMPLETED').count()
    success_rate = round((completed_apps / total_applications * 100) if total_applications > 0 else 0, 1)
    
    summary_data = [
        ('Total Youth Profiles', total_youth),
        ('Total Programs', total_programs),
        ('Total Applications', total_applications),
        ('Completed Applications', completed_apps),
        ('Overall Success Rate %', success_rate),
    ]
    
    row = 4
    for metric, value in summary_data:
        ws_sum[f'A{row}'] = metric
        ws_sum[f'B{row}'] = value
        row += 1
    
    ws_sum.column_dimensions['A'].width = 30
    ws_sum.column_dimensions['B'].width = 15
    
    # Generate response
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename="analytics_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx"'
    wb.save(response)
    return response


@login_required
def export_system_report_pdf(request):
    """Export complete system report to PDF"""
    from reportlab.lib.pagesizes import letter
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.lib import colors
    from datetime import datetime
    from django.db.models import Avg, Count
    
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="system_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf"'
    
    doc = SimpleDocTemplate(response, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'], fontSize=24, textColor=colors.HexColor('#667eea'), spaceAfter=30)
    story.append(Paragraph("IntelliYouth System Report", title_style))
    story.append(Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
    story.append(Spacer(1, 0.2*inch))
    
    # System overview
    story.append(Paragraph("1. System Overview", styles['Heading2']))
    
    youth_count = YouthProfile.objects.count()
    program_count = Program.objects.count()
    recommendation_count = IndividualRecommendation.objects.count()
    avg_match = IndividualRecommendation.objects.aggregate(Avg('match_score'))['match_score__avg'] or 0
    avg_match = float(avg_match) * 100 if avg_match <= 1 else float(avg_match)
    
    overview_data = [
        ['Metric', 'Value'],
        ['Total Youth Profiles', str(youth_count)],
        ['Total Programs', str(program_count)],
        ['Total Recommendations', str(recommendation_count)],
        ['Average Match Score', f'{avg_match:.1f}%'],
    ]
    
    overview_table = Table(overview_data, colWidths=[3*inch, 2*inch])
    overview_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))
    story.append(overview_table)
    story.append(Spacer(1, 0.3*inch))
    
    # Recommendations by status
    story.append(Paragraph("2. Recommendations Status", styles['Heading2']))
    
    accepted = IndividualRecommendation.objects.filter(status='ACCEPTED').count()
    rejected = IndividualRecommendation.objects.filter(status='REJECTED').count()
    pending = IndividualRecommendation.objects.filter(status='PENDING').count()
    
    status_data = [
        ['Status', 'Count', 'Percentage'],
        ['Accepted', str(accepted), f'{(accepted/recommendation_count*100 if recommendation_count > 0 else 0):.1f}%'],
        ['Rejected', str(rejected), f'{(rejected/recommendation_count*100 if recommendation_count > 0 else 0):.1f}%'],
        ['Pending', str(pending), f'{(pending/recommendation_count*100 if recommendation_count > 0 else 0):.1f}%'],
    ]
    
    status_table = Table(status_data, colWidths=[2*inch, 1.5*inch, 1.5*inch])
    status_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f5576c')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.lightblue, colors.lightcyan]),
    ]))
    story.append(status_table)
    story.append(Spacer(1, 0.3*inch))
    
    # Top programs
    story.append(Paragraph("3. Top Programs", styles['Heading2']))
    
    top_programs = Program.objects.annotate(total_apps=Count('programapplication')).order_by('-total_apps')[:5]
    program_data = [['Program Name', 'Applications', 'Category']]
    for prog in top_programs:
        program_data.append([prog.name[:25], str(prog.total_apps), prog.category])
    
    prog_table = Table(program_data, colWidths=[2.5*inch, 1.5*inch, 1.5*inch])
    prog_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#43e97b')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
    ]))
    story.append(prog_table)
    
    doc.build(story)
    return response


@login_required
def export_system_report_excel(request):
    """Export system report analytics to Excel"""
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    from datetime import datetime
    from django.db.models import Avg, Count
    
    wb = Workbook()
    
    # Sheet 1: System Overview
    ws_overview = wb.active
    ws_overview.title = "Overview"
    ws_overview['A1'] = 'IntelliYouth System Report'
    ws_overview['A1'].font = Font(bold=True, size=14)
    ws_overview['A2'] = f'Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}'
    
    header_fill = PatternFill(start_color='667eea', end_color='667eea', fill_type='solid')
    header_font = Font(bold=True, color='FFFFFF')
    
    ws_overview['A4'] = 'Metric'
    ws_overview['B4'] = 'Value'
    ws_overview['A4'].fill = header_fill
    ws_overview['B4'].fill = header_fill
    ws_overview['A4'].font = header_font
    ws_overview['B4'].font = header_font
    
    youth_count = YouthProfile.objects.count()
    program_count = Program.objects.count()
    recommendation_count = IndividualRecommendation.objects.count()
    avg_match = IndividualRecommendation.objects.aggregate(Avg('match_score'))['match_score__avg'] or 0
    avg_match = float(avg_match) * 100 if avg_match <= 1 else float(avg_match)
    
    overview_data = [
        ('Total Youth Profiles', youth_count),
        ('Total Programs', program_count),
        ('Total Recommendations', recommendation_count),
        ('Average Match Score %', f'{avg_match:.1f}'),
    ]
    
    row = 5
    for metric, value in overview_data:
        ws_overview[f'A{row}'] = metric
        ws_overview[f'B{row}'] = value
        row += 1
    
    ws_overview.column_dimensions['A'].width = 30
    ws_overview.column_dimensions['B'].width = 20
    
    # Sheet 2: Recommendation Status
    ws_rec = wb.create_sheet("Recommendations")
    ws_rec['A1'] = 'Recommendations Status'
    ws_rec['A1'].font = Font(bold=True, size=14)
    
    ws_rec['A3'] = 'Status'
    ws_rec['B3'] = 'Count'
    ws_rec['C3'] = 'Percentage %'
    
    for cell in ['A3', 'B3', 'C3']:
        ws_rec[cell].fill = header_fill
        ws_rec[cell].font = header_font
    
    accepted = IndividualRecommendation.objects.filter(status='ACCEPTED').count()
    rejected = IndividualRecommendation.objects.filter(status='REJECTED').count()
    pending = IndividualRecommendation.objects.filter(status='PENDING').count()
    
    status_data = [
        ('Accepted', accepted),
        ('Rejected', rejected),
        ('Pending', pending),
    ]
    
    row = 4
    for status, count in status_data:
        percentage = round((count / recommendation_count * 100) if recommendation_count > 0 else 0, 1)
        ws_rec[f'A{row}'] = status
        ws_rec[f'B{row}'] = count
        ws_rec[f'C{row}'] = percentage
        row += 1
    
    ws_rec.column_dimensions['A'].width = 20
    ws_rec.column_dimensions['B'].width = 12
    ws_rec.column_dimensions['C'].width = 15
    
    # Sheet 3: Top Programs
    ws_prog = wb.create_sheet("Top Programs")
    ws_prog['A1'] = 'Top Programs by Applications'
    ws_prog['A1'].font = Font(bold=True, size=14)
    
    ws_prog['A3'] = 'Program Name'
    ws_prog['B3'] = 'Applications'
    ws_prog['C3'] = 'Category'
    
    for cell in ['A3', 'B3', 'C3']:
        ws_prog[cell].fill = header_fill
        ws_prog[cell].font = header_font
    
    top_programs = Program.objects.annotate(total_apps=Count('programapplication')).order_by('-total_apps')[:10]
    
    row = 4
    for prog in top_programs:
        ws_prog[f'A{row}'] = prog.name
        ws_prog[f'B{row}'] = prog.total_apps
        ws_prog[f'C{row}'] = prog.category or 'N/A'
        row += 1
    
    ws_prog.column_dimensions['A'].width = 35
    ws_prog.column_dimensions['B'].width = 15
    ws_prog.column_dimensions['C'].width = 20
    
    # Generate response
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename="system_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx"'
    wb.save(response)
    return response


# ===========================
# HELP & DOCUMENTATION VIEWS
# ===========================

@login_required
def help_guide(request):
    """User guide and documentation"""
    context = {
        'page_title': 'User Guide',
        'guide_sections': [
            {
                'title': 'Getting Started',
                'icon': 'play-circle',
                'content': [
                    {'step': '1. Dashboard Overview', 'description': 'The dashboard shows system statistics, recent activities, and quick links to main features.'},
                    {'step': '2. Youth Management', 'description': 'Add, edit, and manage youth profiles. Each profile includes personal information, education, skills, and family details.'},
                    {'step': '3. Programs', 'description': 'View and manage available programs. You can add new programs and track program applications.'},
                    {'step': '4. AI Recommendations', 'description': 'Generate intelligent recommendations matching youth with suitable programs based on their profile.'},
                ]
            },
            {
                'title': 'Youth Profiles',
                'icon': 'people-fill',
                'content': [
                    {'step': 'Adding Youth', 'description': 'Click "Youth" → "Add Youth" and fill in the profile form with accurate information.'},
                    {'step': 'Editing Profiles', 'description': 'Click on a youth profile to view details, then click "Edit" to update information.'},
                    {'step': 'Deleting Profiles', 'description': 'Use the delete button with caution - this action cannot be undone.'},
                    {'step': 'Printing Biodata', 'description': 'Generate a printable version of a youth\'s profile for documentation purposes.'},
                ]
            },
            {
                'title': 'Recommendations',
                'icon': 'lightbulb-fill',
                'content': [
                    {'step': 'Generate Recommendations', 'description': 'The system analyzes youth profiles and suggests matching programs based on skills, interests, and needs.'},
                    {'step': 'View Recommendations', 'description': 'See all generated recommendations with match scores and detailed analysis.'},
                    {'step': 'Accept/Reject', 'description': 'Barangay officials can approve or reject recommendations for their respective youth.'},
                    {'step': 'Tracking', 'description': 'Monitor recommendation status and follow-up with matched programs.'},
                ]
            },
            {
                'title': 'Analytics & Reports',
                'icon': 'bar-chart-fill',
                'content': [
                    {'step': 'Dashboard Analytics', 'description': 'View system-wide statistics including youth demographics, program utilization, and recommendation performance.'},
                    {'step': 'Exporting Data', 'description': 'Export youth profiles, recommendations, and reports in PDF or Excel format for further analysis.'},
                    {'step': 'Trend Analysis', 'description': 'Analyze community trends and program effectiveness using interactive charts and reports.'},
                    {'step': 'System Reports', 'description': 'Generate comprehensive system reports including all activities and metrics.'},
                ]
            },
        ]
    }
    return render(request, 'core/help_guide.html', context)


@login_required
def help_faq(request):
    """Frequently Asked Questions"""
    context = {
        'page_title': 'FAQ',
        'faqs': [
            {
                'question': 'How do I add a new youth profile?',
                'answer': 'Go to Youth → Add Youth, fill in all required fields (name, age, gender, contact info, education, skills, interests), and click Save. The system will assign a unique registration number.',
                'category': 'Youth Management'
            },
            {
                'question': 'What information should I include in a youth profile?',
                'answer': 'Include: full name, age, gender, contact number, email, address, education level, skills, interests, family situation, and employment status. The more complete the profile, the better the recommendations.',
                'category': 'Youth Management'
            },
            {
                'question': 'How are recommendations generated?',
                'answer': 'The AI system uses machine learning and rule-based algorithms to match youth profiles with programs. It considers skills, interests, education level, age, and community needs.',
                'category': 'AI Features'
            },
            {
                'question': 'Can I edit a recommendation once generated?',
                'answer': 'Recommendations are automatically generated by the system. You can accept, reject, or mark them as pending based on your assessment, but you cannot manually edit the match score.',
                'category': 'Recommendations'
            },
            {
                'question': 'How do I export youth profiles?',
                'answer': 'Go to Youth page, click the Export dropdown, and select PDF or Excel. The file will download with all youth profile data.',
                'category': 'Export & Reports'
            },
            {
                'question': 'What does the match score mean?',
                'answer': 'The match score (0-100%) indicates how well a youth\'s profile aligns with a program. Higher scores mean better fit based on skills, interests, and program requirements.',
                'category': 'Recommendations'
            },
            {
                'question': 'Who can approve recommendations?',
                'answer': 'Barangay officials and system administrators can approve, reject, or mark recommendations as pending. Contact your system administrator for access setup.',
                'category': 'Permissions'
            },
            {
                'question': 'Can I delete a youth profile?',
                'answer': 'Yes, but be careful - deletion is permanent. Use the delete button on a youth\'s profile page. Consider exporting data first for records.',
                'category': 'Youth Management'
            },
            {
                'question': 'How often should I update youth profiles?',
                'answer': 'Update profiles when there are significant changes: new skills learned, education completed, employment status changed, or when preparing recommendations.',
                'category': 'Best Practices'
            },
            {
                'question': 'What if a recommendation doesn\'t seem right?',
                'answer': 'If a match score seems incorrect, review the youth profile for accuracy. Incomplete or incorrect information may affect recommendations. Update the profile and regenerate recommendations.',
                'category': 'Troubleshooting'
            },
        ]
    }
    return render(request, 'core/help_faq.html', context)


@login_required
def help_contact(request):
    """Contact & Support"""
    context = {
        'page_title': 'Contact Support',
        'support_channels': [
            {
                'title': 'Email Support',
                'icon': 'envelope-fill',
                'contact': 'support@intelliyouth.gov.ph',
                'hours': 'Available Monday - Friday, 8:00 AM - 5:00 PM'
            },
            {
                'title': 'Hotline',
                'icon': 'telephone-fill',
                'contact': '+63 (2) 8888-8888',
                'hours': 'Available Monday - Friday, 9:00 AM - 6:00 PM'
            },
            {
                'title': 'System Admin',
                'icon': 'person-badge-fill',
                'contact': 'admin@intelliyouth.gov.ph',
                'hours': 'For technical issues and account management'
            },
            {
                'title': 'Feedback Form',
                'icon': 'chat-dots-fill',
                'contact': 'Submit through the system',
                'hours': 'Available anytime - responses within 48 hours'
            },
        ]
    }
    return render(request, 'core/help_contact.html', context)


@login_required
def help_about(request):
    """About IntelliYouth System"""
    context = {
        'page_title': 'About IntelliYouth',
        'system_info': {
            'name': 'IntelliYouth System',
            'version': '1.0.0',
            'release_date': 'December 2025',
            'description': 'An intelligent youth profiling and program recommendation system designed to match young people with suitable development programs based on their skills, interests, and community needs.',
            'features': [
                'Comprehensive Youth Profiling',
                'AI-Powered Recommendations',
                'Analytics & Reporting',
                'Multi-user Access Control',
                'Data Export & Import',
                'Community Analysis',
                'Program Tracking',
                'Performance Metrics'
            ]
        },
        'features': [
            {
                'title': 'Youth Management',
                'description': 'Create and maintain comprehensive profiles for each youth including personal, educational, and skill information.',
                'icon': 'people-fill'
            },
            {
                'title': 'Smart Recommendations',
                'description': 'AI-powered system that intelligently matches youth with programs based on comprehensive profile analysis.',
                'icon': 'lightbulb-fill'
            },
            {
                'title': 'Analytics Dashboard',
                'description': 'Visual insights into system usage, program effectiveness, and community trends.',
                'icon': 'bar-chart-fill'
            },
            {
                'title': 'Export & Reports',
                'description': 'Generate detailed PDF and Excel reports for documentation and analysis.',
                'icon': 'file-earmark-pdf-fill'
            },
            {
                'title': 'User Management',
                'description': 'Role-based access control for different user types and permissions.',
                'icon': 'shield-check'
            },
            {
                'title': 'Real-time Data',
                'description': 'Up-to-date information accessible to authorized users across the system.',
                'icon': 'lightning-charge-fill'
            },
        ]
    }
    return render(request, 'core/help_about.html', context)