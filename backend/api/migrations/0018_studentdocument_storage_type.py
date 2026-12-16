from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('api', '0017_videotestimonial_consultancy'),
    ]

    operations = [
        migrations.AddField(
            model_name='studentdocument',
            name='storage_type',
            field=models.CharField(
                choices=[('legacy_public', 'Legacy public'), ('authenticated', 'Authenticated')],
                default='legacy_public',
                max_length=20,
            ),
        ),
    ]
