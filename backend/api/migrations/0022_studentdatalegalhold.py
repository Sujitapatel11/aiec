import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models
import django.utils.timezone


class Migration(migrations.Migration):
    dependencies = [
        ('api', '0021_studentdataretentionrequest'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='StudentDataLegalHold',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('reason', models.TextField(max_length=1000)),
                ('placed_at', models.DateTimeField(default=django.utils.timezone.now)),
                ('active', models.BooleanField(db_index=True, default=True)),
                ('release_reason', models.TextField(blank=True, max_length=1000)),
                ('released_at', models.DateTimeField(blank=True, null=True)),
                ('consultancy', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='student_legal_holds', to='api.consultancy')),
                ('placed_by', models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='placed_student_legal_holds', to=settings.AUTH_USER_MODEL)),
                ('released_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='released_student_legal_holds', to=settings.AUTH_USER_MODEL)),
                ('student', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='legal_holds', to='api.studentprofile')),
            ],
            options={
                'ordering': ['-placed_at', '-id'],
                'indexes': [
                    models.Index(fields=['consultancy', 'active', '-placed_at'], name='legal_hold_tenant_active_idx'),
                    models.Index(fields=['student', 'active'], name='legal_hold_student_active_idx'),
                ],
            },
        ),
        migrations.AddConstraint(
            model_name='studentdatalegalhold',
            constraint=models.UniqueConstraint(condition=models.Q(active=True), fields=('student',), name='uniq_active_student_legal_hold'),
        ),
    ]
