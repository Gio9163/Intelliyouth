from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from core.models import YouthProfile, Program

class Command(BaseCommand):
    help = 'Create user roles and permissions'
    
    def handle(self, *args, **kwargs):
        # Create groups
        admin_group, created = Group.objects.get_or_create(name='Administrator')
        barangay_group, created = Group.objects.get_or_create(name='Barangay Official')
        staff_group, created = Group.objects.get_or_create(name='Staff')
        
        # Get permissions
        youth_content_type = ContentType.objects.get_for_model(YouthProfile)
        program_content_type = ContentType.objects.get_for_model(Program)
        
        youth_permissions = Permission.objects.filter(content_type=youth_content_type)
        program_permissions = Permission.objects.filter(content_type=program_content_type)
        
        # Assign permissions to Administrator (all permissions)
        admin_group.permissions.set(youth_permissions | program_permissions)
        
        # Assign permissions to Barangay Official (view, add, change youth)
        barangay_perms = youth_permissions.filter(codename__in=['view_youthprofile', 'add_youthprofile', 'change_youthprofile'])
        barangay_group.permissions.set(barangay_perms)
        
        # Assign permissions to Staff (view only)
        staff_perms = youth_permissions.filter(codename='view_youthprofile')
        staff_group.permissions.set(staff_perms)
        
        self.stdout.write(self.style.SUCCESS('Successfully created user roles!'))