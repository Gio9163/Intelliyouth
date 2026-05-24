# Generated migration to add recommendation fields and GroupRecommendation model
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):

    dependencies = [
        ('core', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='youthprofile',
            name='recommendation_run_at',
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='individualrecommendation',
            name='recommendation_source',
            field=models.CharField(default='AI', max_length=20),
        ),
        migrations.AddField(
            model_name='individualrecommendation',
            name='is_visible',
            field=models.BooleanField(default=True),
        ),
        migrations.CreateModel(
            name='GroupRecommendation',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('overall_score', models.FloatField(default=0.0)),
                ('status', models.CharField(default='PENDING', max_length=20, choices=[('PENDING', 'Pending'), ('CONFIRMED', 'Confirmed'), ('ARCHIVED', 'Archived')])),
                ('date_generated', models.DateTimeField(auto_now_add=True)),
                ('notes', models.TextField(blank=True)),
                ('ai_model', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='core.AIModel')),
                ('generated_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='auth.User')),
                ('program', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='core.Program')),
                ('youths', models.ManyToManyField(to='core.YouthProfile')),
            ],
            options={
                'db_table': 'group_recommendations',
                'ordering': ['-date_generated'],
            },
        ),
    ]
