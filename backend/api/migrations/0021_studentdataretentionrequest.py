import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('api', '0020_securityauditevent'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='StudentDataRetentionRequest',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('reason', models.TextField(max_length=1000)),
                ('status', models.CharField(choices=[('pending', 'Pending Review'), ('approved', 'Approved for Controlled Processing'), ('rejected', 'Rejected'), ('on_hold', 'On Legal Hold')], db_index=True, default='pending', max_length=16)),
                ('review_note', models.TextField(blank=True, max_length=1000)),
                ('reviewed_at', models.DateTimeField(blank=True, null=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('consultancy', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='retention_requests', to='api.consultancy')),
                ('requested_by', models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='student_retention_requests', to=settings.AUTH_USER_MODEL)),
                ('reviewed_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='reviewed_student_retention_requests', to=settings.AUTH_USER_MODEL)),
                ('student', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='retention_requests', to='api.studentprofile')),
            ],
            options={
                'ordering': ['-created_at', '-id'],
                'indexes': [
                    models.Index(fields=['consultancy', 'status', '-created_at'], name='retention_tenant_status_idx'),
                    models.Index(fields=['student', 'status'], name='retention_student_status_idx'),
                ],
            },
        ),
        migrations.AddConstraint(
            model_name='studentdataretentionrequest',
            constraint=models.UniqueConstraint(condition=models.Q(status='pending'), fields=('student',), name='uniq_pending_student_retention'),
        ),
    ]
