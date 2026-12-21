from django.db import migrations, models
from django.db.models import Q
import django.utils.timezone


def seed_default_template(apps, schema_editor):
    """Give existing sites the same starting structure new ones get.

    Purely additive: a site whose content is still the old free-form starter
    gets the AIEC Classic structure with its existing brand name and copy kept.
    """
    Site = apps.get_model('sites', 'Site')
    from sites.templates import seed_content, normalise
    for site in Site.objects.using(schema_editor.connection.alias).all().iterator():
        # Preserve every pre-migration JSON value, not only the mapped starter fields.
        site.legacy_content = {'version': site.version, 'content': site.content}
        existing = site.content if isinstance(site.content, dict) else {}
        brand = existing.get('brand') if isinstance(existing.get('brand'), dict) else {}
        brand_name = brand.get('name') or site.tenant.name
        content = seed_content('aiec-classic', brand_name, version=1)
        home = existing.get('home') if isinstance(existing.get('home'), dict) else {}
        if home.get('headline'):
            content['hero']['title'] = home['headline']
        if home.get('summary'):
            content['hero']['subtitle'] = home['summary']
        site.content = normalise(content)
        site.template_key = 'aiec-classic'
        site.template_version = 1
        site.save(using=schema_editor.connection.alias, update_fields=['content', 'template_key', 'template_version', 'legacy_content'])


def restore_starter_content(apps, schema_editor):
    Site = apps.get_model('sites', 'Site')
    sites = Site.objects.using(schema_editor.connection.alias)
    # A downgrade must not silently discard websites created/edited after this migration.
    for site in sites.all().iterator():
        archive = site.legacy_content
        if not isinstance(archive, dict) or archive.get('version') != site.version or site.is_published:
            raise RuntimeError('Cannot downgrade sites with post-migration changes. Back up and reconcile their content first.')
    for site in sites.all().iterator():
        site.content = site.legacy_content['content']
        site.save(using=schema_editor.connection.alias, update_fields=['content'])


class Migration(migrations.Migration):

    dependencies = [
        ('sites', '0001_initial'),
    ]

    operations = [
        migrations.AlterField(
            model_name='site',
            name='is_published',
            field=models.BooleanField(default=False),
        ),
        migrations.RemoveField(
            model_name='site',
            name='publication_state',
        ),
        migrations.AddField(
            model_name='site',
            name='template_key',
            field=models.SlugField(default='aiec-classic', max_length=64),
        ),
        migrations.AddField(
            model_name='site',
            name='template_version',
            field=models.PositiveIntegerField(default=1),
        ),
        migrations.AddField(
            model_name='site',
            name='publication_version',
            field=models.PositiveIntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='site',
            name='published_at',
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='site',
            name='legacy_content',
            field=models.JSONField(blank=True, editable=False, null=True),
        ),
        migrations.AddField(
            model_name='site',
            name='published_content',
            field=models.JSONField(blank=True, null=True),
        ),
        migrations.RemoveConstraint(
            model_name='site',
            name='site_publication_not_implemented',
        ),
        migrations.AddConstraint(
            model_name='site',
            constraint=models.CheckConstraint(
                check=Q(is_published=False) | Q(published_content__isnull=False),
                name='site_published_has_content',
            ),
        ),
        migrations.AddConstraint(
            model_name='site',
            constraint=models.CheckConstraint(
                check=(Q(is_published=False, publication_version__isnull=True, published_at__isnull=True)
                       | Q(is_published=True, publication_version__isnull=False, published_at__isnull=False)),
                name='site_publication_metadata_consistent',
            ),
        ),
        migrations.RunPython(seed_default_template, restore_starter_content),
    ]
