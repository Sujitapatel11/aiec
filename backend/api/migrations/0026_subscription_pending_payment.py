from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('api', '0025_subscription_plans')]

    operations = [
        migrations.AlterField(
            model_name='subscription',
            name='status',
            field=models.CharField(
                choices=[
                    ('trialing', 'Trialing'), ('active', 'Active'),
                    ('past_due', 'Past due'), ('pending_payment', 'Pending payment'),
                    ('canceled', 'Canceled'), ('expired', 'Expired'),
                    ('grandfathered', 'Grandfathered'),
                ],
                default='active',
                max_length=20,
            ),
        ),
    ]
