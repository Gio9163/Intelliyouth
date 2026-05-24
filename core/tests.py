from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from .models import YouthProfile, Program

class CoreAppTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin_user = User.objects.create_user(
            username='adminuser',
            password='TestPass123',
            is_staff=True,
        )
        self.youth = YouthProfile.objects.create(
            first_name='Test',
            last_name='Youth',
            age=20,
            gender='M',
            education='HIGH_SCHOOL',
            occupation='STUDENT',
            monthly_income=0,
            barangay='San Jose',
            registration_number='YTH-2026-00001',
            registered_by=self.admin_user,
            is_active=True,
            registration_status='APPROVED',
        )
        self.program = Program.objects.create(
            name='Livelihood Training Program',
            category='TRAINING',
            description='Skills development for youth',
            objectives='Improve livelihood skills',
            eligibility_criteria='Ages 15-30',
            status='ACTIVE',
            created_by=self.admin_user,
            min_age=15,
            max_age=30,
            slot_limit=50,
        )

    def test_login_valid(self):
        response = self.client.post(reverse('login'), {
            'username': self.admin_user.username,
            'password': 'TestPass123',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.endswith(reverse('dashboard')) or response.url == reverse('dashboard'))

    def test_login_invalid(self):
        response = self.client.post(reverse('login'), {
            'username': self.admin_user.username,
            'password': 'WrongPassword',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid username or password')

    def test_add_youth_profile(self):
        self.client.login(username='adminuser', password='TestPass123')
        response = self.client.post(reverse('add_youth'), {
            'first_name': 'Sample',
            'last_name': 'Profile',
            'age': 19,
            'gender': 'F',
            'education': 'HIGH_SCHOOL',
            'occupation': 'STUDENT',
            'monthly_income': 2000,
            'barangay': 'San Jose',
            'registration_status': 'PENDING',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(YouthProfile.objects.filter(first_name='Sample', last_name='Profile').exists())

    def test_search_youth(self):
        self.client.login(username='adminuser', password='TestPass123')
        response = self.client.get(reverse('search_youth'), {'q': 'Test'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Youth')

    def test_generate_recommendations_for_youth(self):
        self.client.login(username='adminuser', password='TestPass123')
        response = self.client.get(reverse('generate_recommendations'), {'youth_id': self.youth.id})
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.endswith(reverse('view_youth', args=[self.youth.id])))

    def test_add_program(self):
        self.client.login(username='adminuser', password='TestPass123')
        response = self.client.post(reverse('add_program'), {
            'name': 'Scholarship Support',
            'category': 'SCHOLARSHIP',
            'description': 'Support for top-performing youth in Norala.',
            'objectives': 'Provide tuition assistance',
            'eligibility_criteria': 'Ages 15-24 with good grades',
            'status': 'ACTIVE',
            'min_age': 15,
            'max_age': 24,
            'slot_limit': 30,
            'current_participants': 0,
            'budget': 100000.00,
            'target_demographics': '{}',
            'success_metrics': '{}',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Program.objects.filter(name='Scholarship Support').exists())

    def test_edit_program(self):
        self.client.login(username='adminuser', password='TestPass123')
        response = self.client.post(reverse('edit_program', args=[self.program.id]), {
            'name': 'Livelihood Training Program',
            'category': 'TRAINING',
            'description': 'Updated description',
            'objectives': 'Improve livelihood skills',
            'eligibility_criteria': 'Ages 15-30',
            'status': 'ACTIVE',
            'min_age': 15,
            'max_age': 30,
            'slot_limit': 50,
            'current_participants': 0,
            'budget': 0.00,
            'target_demographics': '{}',
            'success_metrics': '{}',
        })
        self.assertEqual(response.status_code, 302)
        self.program.refresh_from_db()
        self.assertEqual(self.program.description, 'Updated description')

    def test_delete_program(self):
        self.client.login(username='adminuser', password='TestPass123')
        response = self.client.post(reverse('delete_program', args=[self.program.id]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Program.objects.filter(id=self.program.id).exists())
