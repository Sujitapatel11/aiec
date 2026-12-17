from decimal import Decimal
from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone


def seed_plans(apps, schema_editor):
    Plan = apps.get_model('api', 'Plan')
    Entitlement = apps.get_model('api', 'PlanEntitlement')
    Consultancy = apps.get_model('api', 'Consultancy')
    Subscription = apps.get_model('api', 'Subscription')
    definitions = {
        'free': ('Free', '0.00', {'website.publish': True, 'website.custom_domain': False, 'crm.leads': False, 'crm.followups.basic': False, 'crm.followups.advanced': False, 'crm.students': False, 'crm.applications': False, 'crm.documents': False, 'crm.student_portal': False, 'staff.seats': 1, 'staff.roles.advanced': False, 'finance.records': False, 'analytics.level': 'website', 'automation.level': 'none'}),
        'starter': ('Starter', '500.00', {'website.publish': True, 'website.custom_domain': True, 'crm.leads': True, 'crm.followups.basic': True, 'crm.followups.advanced': False, 'crm.students': False, 'crm.applications': False, 'crm.documents': False, 'crm.student_portal': False, 'staff.seats': 3, 'staff.roles.advanced': False, 'finance.records': False, 'analytics.level': 'leads', 'automation.level': 'none'}),
        'growth': ('Growth', '750.00', {'website.publish': True, 'website.custom_domain': True, 'crm.leads': True, 'crm.followups.basic': True, 'crm.followups.advanced': True, 'crm.students': True, 'crm.applications': True, 'crm.documents': True, 'crm.student_portal': True, 'staff.seats': 10, 'staff.roles.advanced': False, 'finance.records': False, 'analytics.level': 'operations', 'automation.level': 'basic'}),
        'pro': ('Pro', '1100.00', {'website.publish': True, 'website.custom_domain': True, 'crm.leads': True, 'crm.followups.basic': True, 'crm.followups.advanced': True, 'crm.students': True, 'crm.applications': True, 'crm.documents': True, 'crm.student_portal': True, 'staff.seats': 25, 'staff.roles.advanced': True, 'finance.records': True, 'analytics.level': 'advanced', 'automation.level': 'advanced'}),
    }
    for key, (name, price, entitlements) in definitions.items():
        plan, _ = Plan.objects.update_or_create(key=key, defaults={'name': name, 'currency': 'NPR', 'monthly_price': Decimal(price), 'version': 1, 'is_active': True})
        for entitlement_key, value in entitlements.items():
            Entitlement.objects.update_or_create(plan=plan, key=entitlement_key, defaults={'value': value})
    # Grandfather every currently active workspace so this rollout does not change existing access.
    pro = Plan.objects.get(key='pro')
    for tenant in Consultancy.objects.filter(is_active=True).iterator():
        Subscription.objects.get_or_create(consultancy=tenant, status='grandfathered', defaults={'plan': pro, 'starts_at': django.utils.timezone.now()})


def reverse_seed_plans(apps, schema_editor):
    # Keep subscription history and plan records if the schema migration is reversed.
    pass


class Migration(migrations.Migration):
    dependencies = [('api', '0024_urminexus_early_access_request')]
    operations = [
        migrations.CreateModel(name='Plan', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('key', models.SlugField(max_length=40, unique=True)), ('name', models.CharField(max_length=80)),
            ('currency', models.CharField(default='NPR', max_length=3)), ('monthly_price', models.DecimalField(decimal_places=2, default=0, max_digits=10)),
            ('version', models.PositiveIntegerField(default=1)), ('is_active', models.BooleanField(default=True)),
            ('created_at', models.DateTimeField(auto_now_add=True)),
        ], options={'ordering': ['monthly_price', 'key']}),
        migrations.CreateModel(name='PlanEntitlement', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('key', models.SlugField(max_length=80)), ('value', models.JSONField(default=False)),
            ('plan', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='entitlements', to='api.plan')),
        ], options={'ordering': ['key']}),
        migrations.CreateModel(name='Subscription', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('status', models.CharField(choices=[('trialing', 'Trialing'), ('active', 'Active'), ('past_due', 'Past due'), ('canceled', 'Canceled'), ('expired', 'Expired'), ('grandfathered', 'Grandfathered')], default='active', max_length=20)),
            ('starts_at', models.DateTimeField(default=django.utils.timezone.now)), ('current_period_start', models.DateTimeField(blank=True, null=True)),
            ('current_period_end', models.DateTimeField(blank=True, null=True)), ('grace_period_end', models.DateTimeField(blank=True, null=True)),
            ('canceled_at', models.DateTimeField(blank=True, null=True)), ('provider', models.CharField(blank=True, max_length=40)),
            ('provider_customer_id', models.CharField(blank=True, max_length=160)), ('provider_subscription_id', models.CharField(blank=True, max_length=160)),
            ('created_at', models.DateTimeField(auto_now_add=True)), ('updated_at', models.DateTimeField(auto_now=True)),
            ('consultancy', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='subscriptions', to='api.consultancy')),
            ('plan', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='subscriptions', to='api.plan')),
        ], options={'ordering': ['-created_at', '-id']}),
        migrations.CreateModel(name='SubscriptionEvent', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('event_type', models.CharField(max_length=60)), ('source', models.CharField(default='system', max_length=40)),
            ('idempotency_key', models.CharField(blank=True, max_length=160)), ('metadata', models.JSONField(blank=True, default=dict)),
            ('created_at', models.DateTimeField(auto_now_add=True)),
            ('subscription', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='events', to='api.subscription')),
        ], options={'ordering': ['-created_at', '-id']}),
        migrations.AddConstraint(model_name='planentitlement', constraint=models.UniqueConstraint(fields=('plan', 'key'), name='uniq_plan_entitlement_key')),
        migrations.AddConstraint(model_name='subscription', constraint=models.UniqueConstraint(condition=models.Q(status__in=['trialing', 'active', 'past_due', 'grandfathered']), fields=('consultancy',), name='uniq_current_consultancy_subscription')),
        migrations.AddIndex(model_name='subscription', index=models.Index(fields=['consultancy', 'status'], name='idx_sub_tenant_status')),
        migrations.AddConstraint(model_name='subscriptionevent', constraint=models.UniqueConstraint(condition=~models.Q(idempotency_key=''), fields=('subscription', 'idempotency_key'), name='uniq_subscription_event_idempotency')),
        migrations.RunPython(seed_plans, reverse_seed_plans),
    ]
