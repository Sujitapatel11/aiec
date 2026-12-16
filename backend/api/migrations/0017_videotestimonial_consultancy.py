import api.models
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('api', '0016_consultancy_tenancy'),
    ]

    operations = [
        migrations.AddField(
            model_name='videotestimonial',
            name='consultancy',
            field=models.ForeignKey(
                default=api.models.get_default_consultancy,
                on_delete=django.db.models.deletion.PROTECT,
                related_name='video_testimonials',
                to='api.consultancy',
            ),
        ),
    ]
