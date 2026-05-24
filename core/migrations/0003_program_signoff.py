# Migration for ProgramSignoff model
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):

    dependencies = [
        ('core', '0002_recommendations_update'),
    ]

    operations = [
        migrations.CreateModel(
            name='ProgramSignoff',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('signer_position', models.CharField(blank=True, max_length=50)),
                ('signature_type', models.CharField(default='BUTTON', max_length=20, choices=[('BUTTON', 'Button Approval'), ('TEXT', 'Typed Signature'), ('DATA', 'Canvas Data (base64)'), ('FILE', 'Uploaded File')])),
                ('signature_data', models.TextField(blank=True, help_text='Base64 or typed signature content')),
                ('notes', models.TextField(blank=True)),
                ('ip_address', models.CharField(blank=True, max_length=50)),
                ('signed_at', models.DateTimeField(auto_now_add=True)),
                ('application', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='core.ProgramApplication')),
                ('program', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='core.Program')),
                ('signed_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='auth.User')),
                ('youth', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='core.YouthProfile')),
            ],
            options={
                'db_table': 'program_signoffs',
                'ordering': ['-signed_at'],
            },
        ),
    ]
