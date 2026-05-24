from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from core.models import Program

PROGRAMS = [
    {
        'name': 'Norala Youth Scholarship Program',
        'category': 'SCHOLARSHIP',
        'description': 'Financial support for deserving youth pursuing senior high school or college.',
        'objectives': 'Provide scholarships, tuition assistance, and learning resources.',
        'eligibility_criteria': 'Ages 15-24, high school or college students, low-income households.',
        'duration': '12 months',
        'requirements': 'School ID, grades report, barangay residency certification.',
        'benefits': 'Tuition support, learning kits, mentorship sessions.',
        'start_date': None,
        'end_date': None,
        'venue': 'Barangay Hall Training Room',
        'schedule': 'Weekdays after school hours',
        'slot_limit': 50,
        'current_participants': 0,
        'min_age': 15,
        'max_age': 24,
        'budget': 250000.00,
        'funding_source': 'Municipal Youth Fund',
        'status': 'ACTIVE',
        'target_demographics': {
            'age_min': 15,
            'age_max': 24,
            'education': ['HIGH_SCHOOL', 'SHS', 'COLLEGE'],
            'income_level': ['BELOW_5K', '5K_10K'],
            'barangay': ['Norala', 'San Jose'],
            'interests': ['education', 'scholarship', 'learning']
        },
        'success_metrics': {
            'graduation_rate': 0.92,
            'attendance_rate': 0.95
        }
    },
    {
        'name': 'Barangay Livelihood and Skills Training',
        'category': 'TRAINING',
        'description': 'Hands-on livelihood training for out-of-school youth and unemployed young adults.',
        'objectives': 'Teach practical skills for livelihood, small business, and employment readiness.',
        'eligibility_criteria': 'Ages 16-30, unemployed or out-of-school, low-income youth.',
        'duration': '16 weeks',
        'requirements': 'Barangay certification, application form, basic interview.',
        'benefits': 'Tool kits, starter capital guidance, business planning support.',
        'start_date': None,
        'end_date': None,
        'venue': 'Community Multipurpose Hall',
        'schedule': 'Saturdays and Sundays',
        'slot_limit': 40,
        'current_participants': 0,
        'min_age': 16,
        'max_age': 30,
        'budget': 180000.00,
        'funding_source': 'Barangay Livelihood Fund',
        'status': 'ACTIVE',
        'target_demographics': {
            'age_min': 16,
            'age_max': 30,
            'occupation': ['UNEMPLOYED', 'OUT_OF_SCHOOL'],
            'income_level': ['BELOW_5K', '5K_10K'],
            'interests': ['livelihood', 'skills', 'entrepreneurship']
        },
        'success_metrics': {
            'placement_rate': 0.85,
            'business_startups': 0.25
        }
    },
    {
        'name': 'Youth Entrepreneurship Starter Pack',
        'category': 'ENTREPRENEURSHIP',
        'description': 'Business coaching and mentorship for young entrepreneurs and micro-venture starters.',
        'objectives': 'Support youth business ideas, teach business planning, and provide startup mentoring.',
        'eligibility_criteria': 'Ages 18-30, aspiring or existing micro-entrepreneurs.',
        'duration': '10 weeks',
        'requirements': 'Business concept note, barangay endorsement, motivation letter.',
        'benefits': 'Mentorship, business tools, market access support.',
        'start_date': None,
        'end_date': None,
        'venue': 'Barangay Conference Room',
        'schedule': 'Weekday evenings',
        'slot_limit': 35,
        'current_participants': 0,
        'min_age': 18,
        'max_age': 30,
        'budget': 200000.00,
        'funding_source': 'Youth Entrepreneurship Grant',
        'status': 'ACTIVE',
        'target_demographics': {
            'age_min': 18,
            'age_max': 30,
            'occupation': ['SELF_EMPLOYED', 'UNEMPLOYED'],
            'interests': ['business', 'entrepreneurship', 'marketing'],
            'education': ['HIGH_SCHOOL', 'SHS', 'COLLEGE']
        },
        'success_metrics': {
            'business_plan_completion': 0.9,
            'mentor_match_rate': 1.0
        }
    },
    {
        'name': 'Tech Skills Bootcamp for Youth',
        'category': 'TECHNOLOGY',
        'description': 'Introductory technology training for youth interested in digital skills and online jobs.',
        'objectives': 'Build coding, digital marketing, and remote work skills for youth.',
        'eligibility_criteria': 'Ages 15-28, high school or college students, interest in tech careers.',
        'duration': '12 weeks',
        'requirements': 'Application form, written statement of interest.',
        'benefits': 'Laptop access, certification, job referral assistance.',
        'start_date': None,
        'end_date': None,
        'venue': 'Barangay Computer Room',
        'schedule': 'Evenings and weekends',
        'slot_limit': 40,
        'current_participants': 0,
        'min_age': 15,
        'max_age': 28,
        'budget': 220000.00,
        'funding_source': 'Digital Youth Initiative',
        'status': 'ACTIVE',
        'target_demographics': {
            'age_min': 15,
            'age_max': 28,
            'education': ['HIGH_SCHOOL', 'SHS', 'COLLEGE'],
            'interests': ['technology', 'coding', 'digital', 'online'],
            'income_level': ['BELOW_5K', '5K_10K', '10K_20K']
        },
        'success_metrics': {
            'certification_rate': 0.88,
            'job_referral_rate': 0.45
        }
    },
    {
        'name': 'Community Health Ambassador Program',
        'category': 'HEALTH',
        'description': 'Health awareness and volunteer training for youth to support barangay health services.',
        'objectives': 'Train youth as health ambassadors for community outreach and support.',
        'eligibility_criteria': 'Ages 16-30, interest in health promotion and volunteer service.',
        'duration': '8 weeks',
        'requirements': 'Health history form, barangay clearance.',
        'benefits': 'Volunteer certification, community leadership experience.',
        'start_date': None,
        'end_date': None,
        'venue': 'Barangay Health Center',
        'schedule': 'Weekend sessions',
        'slot_limit': 30,
        'current_participants': 0,
        'min_age': 16,
        'max_age': 30,
        'budget': 120000.00,
        'funding_source': 'Health for Youth Fund',
        'status': 'ACTIVE',
        'target_demographics': {
            'age_min': 16,
            'age_max': 30,
            'interests': ['health', 'community service', 'volunteer'],
            'education': ['HIGH_SCHOOL', 'SHS', 'COLLEGE']
        },
        'success_metrics': {
            'community_outreach': 0.9,
            'volunteer_retention': 0.85
        }
    },
    {
        'name': 'Sports and Leadership Camp',
        'category': 'SPORTS',
        'description': 'Physical fitness and youth leadership development using sports activities.',
        'objectives': 'Develop leadership skills through team sports and active community engagement.',
        'eligibility_criteria': 'Ages 15-24, physically fit, interested in sports and leadership.',
        'duration': '6 weeks',
        'requirements': 'Medical clearance, sports interest statement.',
        'benefits': 'Certificate in leadership, team-building experience, health promotion.',
        'start_date': None,
        'end_date': None,
        'venue': 'Barangay Sports Complex',
        'schedule': 'Weekend afternoons',
        'slot_limit': 40,
        'current_participants': 0,
        'min_age': 15,
        'max_age': 24,
        'budget': 140000.00,
        'funding_source': 'Youth Sports Fund',
        'status': 'ACTIVE',
        'target_demographics': {
            'age_min': 15,
            'age_max': 24,
            'interests': ['sports', 'leadership', 'teamwork'],
            'education': ['HIGH_SCHOOL', 'SHS', 'COLLEGE']
        },
        'success_metrics': {
            'leadership_rating': 0.9,
            'participation_rate': 0.95
        }
    },
    {
        'name': 'Financial Literacy for Youth',
        'category': 'EDUCATION',
        'description': 'Savings, budgeting, and financial planning training designed for young people.',
        'objectives': 'Teach life skills around money management, savings, and responsible spending.',
        'eligibility_criteria': 'Ages 15-30, interested in financial independence.',
        'duration': '4 weeks',
        'requirements': 'Interest form.',
        'benefits': 'Personal budget plan, savings account guidance, financial coaching.',
        'start_date': None,
        'end_date': None,
        'venue': 'Barangay Learning Center',
        'schedule': 'Weekday evenings',
        'slot_limit': 45,
        'current_participants': 0,
        'min_age': 15,
        'max_age': 30,
        'budget': 100000.00,
        'funding_source': 'Financial Inclusion Grant',
        'status': 'ACTIVE',
        'target_demographics': {
            'age_min': 15,
            'age_max': 30,
            'income_level': ['BELOW_5K', '5K_10K', '10K_20K'],
            'interests': ['finance', 'savings', 'money management']
        },
        'success_metrics': {
            'budget_plan_completion': 0.95,
            'participant_satisfaction': 0.9
        }
    },
    {
        'name': 'Environmental Stewardship Training',
        'category': 'ENVIRONMENT',
        'description': 'Nature conservation and environmental project planning for youth leaders.',
        'objectives': 'Engage youth in environmental protection, cleanup drives, and community outreach.',
        'eligibility_criteria': 'Ages 15-28, interested in environmental work and community action.',
        'duration': '8 weeks',
        'requirements': 'Interest statement, barangay endorsement.',
        'benefits': 'Community service certificate, project support, environmental training.',
        'start_date': None,
        'end_date': None,
        'venue': 'Barangay Eco Center',
        'schedule': 'Weekend sessions',
        'slot_limit': 30,
        'current_participants': 0,
        'min_age': 15,
        'max_age': 28,
        'budget': 130000.00,
        'funding_source': 'Green Youth Fund',
        'status': 'ACTIVE',
        'target_demographics': {
            'age_min': 15,
            'age_max': 28,
            'interests': ['environment', 'conservation', 'sustainability'],
            'education': ['HIGH_SCHOOL', 'SHS', 'COLLEGE']
        },
        'success_metrics': {
            'project_completion_rate': 0.85,
            'community_participation': 0.9
        }
    }
]

class Command(BaseCommand):
    help = 'Seed default youth programs for IntelliYouth recommendations.'

    def handle(self, *args, **options):
        admin_user = User.objects.filter(is_superuser=True).first()
        if not admin_user:
            admin_user = User.objects.create_superuser('admin', 'admin@localhost', 'Admin123!')

        created = 0
        updated = 0

        for program_data in PROGRAMS:
            program, created_flag = Program.objects.update_or_create(
                name=program_data['name'],
                defaults={
                    'category': program_data['category'],
                    'description': program_data['description'],
                    'objectives': program_data['objectives'],
                    'eligibility_criteria': program_data['eligibility_criteria'],
                    'duration': program_data['duration'],
                    'requirements': program_data['requirements'],
                    'benefits': program_data['benefits'],
                    'venue': program_data['venue'],
                    'schedule': program_data['schedule'],
                    'slot_limit': program_data['slot_limit'],
                    'current_participants': program_data['current_participants'],
                    'min_age': program_data['min_age'],
                    'max_age': program_data['max_age'],
                    'budget': program_data['budget'],
                    'funding_source': program_data['funding_source'],
                    'status': program_data['status'],
                    'created_by': admin_user,
                    'target_demographics': program_data['target_demographics'],
                    'success_metrics': program_data['success_metrics'],
                }
            )
            if created_flag:
                created += 1
            else:
                updated += 1

        self.stdout.write(self.style.SUCCESS(
            f'Seeded {len(PROGRAMS)} programs: created={created}, updated={updated}.'
        ))
