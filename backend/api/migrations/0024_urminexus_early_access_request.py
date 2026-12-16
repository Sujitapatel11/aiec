from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('api', '0023_consultancy_domains_website'),
    ]

    operations = [
        migrations.CreateModel(
            name='UrmiNexusEarlyAccessRequest',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('contact_name', models.CharField(max_length=120)),
                ('consultancy_name', models.CharField(max_length=180)),
                ('email', models.EmailField(max_length=254, unique=True)),
                ('role', models.CharField(max_length=80)),
                ('country', models.CharField(blank=True, max_length=80)),
                ('message', models.CharField(blank=True, max_length=1000)),
                ('consented_at', models.DateTimeField()),
                ('created_at', models.DateTimeField(auto_now_add=True)),
            ],
            options={'ordering': ['-created_at', '-id']},
        ),
    ]
