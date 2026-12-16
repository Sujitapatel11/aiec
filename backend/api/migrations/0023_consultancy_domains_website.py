import django.db.models
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ('api', '0022_studentdatalegalhold'),
    ]

    operations = [
        migrations.CreateModel(
            name='ConsultancyDomain',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('domain', models.CharField(max_length=253, unique=True)),
                ('is_verified', models.BooleanField(default=False)),
                ('is_primary', models.BooleanField(default=False)),
                ('verification_token', models.CharField(max_length=64, unique=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('consultancy', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='domains', to='api.consultancy')),
            ],
            options={'ordering': ['domain']},
        ),
        migrations.AddConstraint(
            model_name='consultancydomain',
            constraint=models.UniqueConstraint(
                condition=models.Q(('is_primary', True)),
                fields=('consultancy',),
                name='uniq_primary_domain_per_consultancy',
            ),
        ),
        migrations.CreateModel(
            name='ConsultancyWebsite',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('tagline', models.CharField(blank=True, max_length=240)),
                ('logo_url', models.URLField(blank=True, max_length=500)),
                ('primary_color', models.CharField(default='#173B57', max_length=7)),
                ('accent_color', models.CharField(default='#D9A441', max_length=7)),
                ('contact_email', models.EmailField(blank=True, max_length=254)),
                ('contact_phone', models.CharField(blank=True, max_length=40)),
                ('city', models.CharField(blank=True, max_length=120)),
                ('content', models.JSONField(blank=True, default=dict)),
                ('is_published', models.BooleanField(default=False)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('consultancy', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='website', to='api.consultancy')),
            ],
        ),
    ]
