from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('api', '0018_studentdocument_storage_type'),
    ]

    operations = [
        migrations.AlterField(
            model_name='studentdocument',
            name='file_url',
            field=models.URLField(blank=True, default='', max_length=500),
        ),
    ]
