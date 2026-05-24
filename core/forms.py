from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import YouthProfile, Program, BarangayOfficial

class YouthProfileForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        optional_fields = [
            'middle_name', 'suffix', 'birth_date', 'civil_status',
            'contact_number', 'email', 'facebook',
            'house_number', 'street', 'purok', 'barangay',
            'municipality', 'province', 'zip_code',
            'school_name', 'course', 'year_level', 'last_grade_completed',
            'employer', 'job_position', 'monthly_income',
            'skills', 'interests', 'talents', 'aspirations',
            'father_name', 'father_occupation', 'mother_name', 'mother_occupation',
            'guardian_name', 'guardian_contact', 'family_income', 'number_of_siblings',
            'disability', 'medical_conditions',
            'organization_membership', 'volunteer_experience',
            'registration_status',
        ]
        for field_name in optional_fields:
            if field_name in self.fields:
                self.fields[field_name].required = False

    class Meta:
        model = YouthProfile
        fields = [
            # Personal Information
            'first_name', 'last_name', 'middle_name', 'suffix',
            'birth_date', 'age', 'gender', 'civil_status',
            # Contact Information
            'contact_number', 'email', 'facebook',
            # Address Information
            'house_number', 'street', 'purok', 'barangay', 
            'municipality', 'province', 'zip_code',
            # Education Information
            'education', 'school_name', 'course', 'year_level', 'last_grade_completed',
            # Occupation Information
            'occupation', 'employer', 'job_position', 'monthly_income',
            # Skills and Interests
            'skills', 'interests', 'talents', 'aspirations',
            # Family Background
            'father_name', 'father_occupation', 'mother_name', 'mother_occupation',
            'guardian_name', 'guardian_contact', 'family_income', 'number_of_siblings',
            # Health Information
            'disability', 'medical_conditions',
            # Social Information
            'organization_membership', 'volunteer_experience',
            # Registration Status
            'registration_status',
        ]
        widgets = {
            'birth_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'skills': forms.Textarea(attrs={'rows': 2, 'class': 'form-control', 'placeholder': 'Separate skills with commas'}),
            'interests': forms.Textarea(attrs={'rows': 2, 'class': 'form-control', 'placeholder': 'Separate interests with commas'}),
            'talents': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
            'aspirations': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
            'medical_conditions': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
            'organization_membership': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
            'volunteer_experience': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'middle_name': forms.TextInput(attrs={'class': 'form-control'}),
            'suffix': forms.TextInput(attrs={'class': 'form-control'}),
            'contact_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '09XXXXXXXXX'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'facebook': forms.TextInput(attrs={'class': 'form-control'}),
            'house_number': forms.TextInput(attrs={'class': 'form-control'}),
            'street': forms.TextInput(attrs={'class': 'form-control'}),
            'purok': forms.TextInput(attrs={'class': 'form-control'}),
            'barangay': forms.TextInput(attrs={'class': 'form-control'}),
            'municipality': forms.TextInput(attrs={'class': 'form-control'}),
            'province': forms.TextInput(attrs={'class': 'form-control'}),
            'zip_code': forms.TextInput(attrs={'class': 'form-control'}),
            'school_name': forms.TextInput(attrs={'class': 'form-control'}),
            'course': forms.TextInput(attrs={'class': 'form-control'}),
            'year_level': forms.TextInput(attrs={'class': 'form-control'}),
            'last_grade_completed': forms.TextInput(attrs={'class': 'form-control'}),
            'employer': forms.TextInput(attrs={'class': 'form-control'}),
            'job_position': forms.TextInput(attrs={'class': 'form-control'}),
            'monthly_income': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'family_income': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'number_of_siblings': forms.NumberInput(attrs={'class': 'form-control'}),
            'disability': forms.TextInput(attrs={'class': 'form-control'}),
            'age': forms.NumberInput(attrs={'class': 'form-control'}),
            'education': forms.Select(attrs={'class': 'form-control'}),
            'occupation': forms.Select(attrs={'class': 'form-control'}),
            'gender': forms.Select(attrs={'class': 'form-control'}),
            'civil_status': forms.Select(attrs={'class': 'form-control'}),
            'registration_status': forms.Select(attrs={'class': 'form-control'}),
            'father_name': forms.TextInput(attrs={'class': 'form-control'}),
            'father_occupation': forms.TextInput(attrs={'class': 'form-control'}),
            'mother_name': forms.TextInput(attrs={'class': 'form-control'}),
            'mother_occupation': forms.TextInput(attrs={'class': 'form-control'}),
            'guardian_name': forms.TextInput(attrs={'class': 'form-control'}),
            'guardian_contact': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '09XXXXXXXXX'}),
        }
        labels = {
            'monthly_income': 'Monthly Income (₱)',
            'family_income': 'Family Income (₱)',
            'contact_number': 'Contact Number',
            'guardian_contact': 'Guardian Contact Number',
            'registration_status': 'Registration Status',
        }

class ProgramForm(forms.ModelForm):
    class Meta:
        model = Program
        fields = [
            'name', 'category', 'description', 'objectives', 'eligibility_criteria',
            'duration', 'requirements', 'benefits',
            'start_date', 'end_date', 'venue', 'schedule',
            'slot_limit', 'current_participants', 'min_age', 'max_age',
            'budget', 'funding_source', 'status',
            'target_demographics', 'success_metrics'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'rows': 4, 'class': 'form-control'}),
            'objectives': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'eligibility_criteria': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'duration': forms.TextInput(attrs={'class': 'form-control'}),
            'requirements': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'benefits': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'venue': forms.TextInput(attrs={'class': 'form-control'}),
            'schedule': forms.TextInput(attrs={'class': 'form-control'}),
            'slot_limit': forms.NumberInput(attrs={'class': 'form-control'}),
            'current_participants': forms.NumberInput(attrs={'class': 'form-control'}),
            'min_age': forms.NumberInput(attrs={'class': 'form-control'}),
            'max_age': forms.NumberInput(attrs={'class': 'form-control'}),
            'budget': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'funding_source': forms.TextInput(attrs={'class': 'form-control'}),
            'start_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'end_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'target_demographics': forms.Textarea(attrs={'rows': 3, 'class': 'form-control', 'placeholder': 'JSON format'}),
            'success_metrics': forms.Textarea(attrs={'rows': 3, 'class': 'form-control', 'placeholder': 'JSON format'}),
        }

class UserRegistrationForm(UserCreationForm):
    position = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class': 'form-control'}))
    contact_number = forms.CharField(max_length=15, widget=forms.TextInput(attrs={'class': 'form-control'}))
    
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
        }
    
    def save(self, commit=True):
        user = super().save(commit=False)
        if commit:
            user.save()
            # Assign to Barangay Official group by default
            from django.contrib.auth.models import Group
            barangay_group, _ = Group.objects.get_or_create(name='Barangay Official')
            user.groups.add(barangay_group)
            
            # Create BarangayOfficial profile
            BarangayOfficial.objects.create(
                user=user,
                position=self.cleaned_data['position'],
                contact_number=self.cleaned_data['contact_number']
            )
        return user