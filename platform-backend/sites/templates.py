"""Platform-owned, versioned website template definitions and validation.

Templates are reference definitions, never live tenant websites. A tenant's
``Site.content`` copies a template snapshot at creation and references the
template by ``(key, version)``; editing a tenant site never touches this module
and upgrading a template never rewrites an existing tenant's content.

The structure mirrors the AIEC landing page (hero + stats, about, 6-step
process, destinations, services, assessment CTA, testimonials, contact) on the
AIEC navy/crimson design language. All seeded copy is neutral placeholder
text — AIEC's brand name, logo, contact details and student data are never
placed into a tenant site.
"""
import copy
from urllib.parse import urlsplit
import re

THEME_FIELDS = ('primary', 'accent', 'ink', 'muted', 'surface', 'surface_soft')
URL_FIELDS = {'logo_url', 'image', 'primary_cta_href', 'secondary_cta_href', 'cta_href'}
AIEC_TEMPLATE_VERSION = 1

_eyebrow = 'Your guide to studying abroad'
AIEC_TEMPLATE = {
    'key': 'aiec-classic',
    'version': AIEC_TEMPLATE_VERSION,
    'name': 'AIEC Classic',
    'description': 'A reusable education consultancy layout, ready to make your own.',
    'defaults': {
        'theme': {
            'primary': '#0C3B5E',
            'accent': '#D9232D',
            'ink': '#1E293B',
            'muted': '#64748B',
            'surface': '#FFFFFF',
            'surface_soft': '#F8FAFC',
        },
        'brand': {
            'name': '',
            'tagline': 'Study abroad consultancy',
            'logo_url': '',
            'contact_email': '',
            'contact_phone': '',
            'city': '',
            'contact_address': '',
        },
        'nav': {
            'cta_label': 'Contact us',
            'cta_href': '#contact',
        },
        'hero': {
            'badge': _eyebrow,
            'title': 'Your Trusted Partner for Global Education',
            'highlight': 'Global Education',
            'subtitle': 'Personalized university matching and expert visa guidance for students.',
            'primary_cta': 'Start Free Assessment',
            'primary_cta_href': '#contact',
            'secondary_cta': 'Talk to an Expert',
            'secondary_cta_href': '#contact',
            'image': '',
            # Sample copy, never published until the owner enters their own content.
            'stats': [
                {'value': '1:1', 'label': 'Guidance format'},
                {'value': 'Your', 'label': 'Study destination'},
                {'value': 'Your', 'label': 'Preferred intake'},
                {'value': '3', 'label': 'Suggested next steps'},
            ],
        },
        'about': {
            'eyebrow': 'Who We Are',
            'title': 'Your Trusted Partner for Global Education',
            'body': 'We help students pursue world-class education with complete guidance from initial profile evaluation to university application and visa processing.',
            'body_secondary': 'We match your profile, budget, and career goals with the right universities and clear next steps.',
            'highlights': [
                'Personalized Recommendations',
                'Visa Success Prediction',
                'Document Verification',
                'End-to-End Support',
            ],
        },
        'process': {
            'eyebrow': 'Our Process',
            'title': 'From Dream to Destination',
            'subtitle': 'A clear step-by-step roadmap for your study abroad journey.',
            'steps': [
                {'step': '01', 'title': 'Free Consultation', 'description': 'Tell us your goals, marks, and budget. We listen first.'},
                {'step': '02', 'title': 'Profile Analysis', 'description': 'We match you with the best countries and universities.'},
                {'step': '03', 'title': 'Application & Docs', 'description': 'We handle SOPs, LORs, forms, and document verification.'},
                {'step': '04', 'title': 'Visa Processing', 'description': 'Expert visa guidance with mock interviews and checklists.'},
                {'step': '05', 'title': 'Pre-Departure', 'description': 'Accommodation, travel, banking — fully prepared to fly.'},
                {'step': '06', 'title': 'Post-Arrival Care', 'description': 'We support you even after you land at your destination.'},
            ],
        },
        'countries': {
            'eyebrow': 'Popular Hubs',
            'title': 'Where Will You Study?',
            'subtitle': 'University partner networks in top international destinations.',
            'items': [
                {'name': 'Australia', 'summary': 'Work-integrated degrees and post-study pathways.'},
                {'name': 'Canada', 'summary': 'World-class universities and a path to residency.'},
                {'name': 'United Kingdom', 'summary': "One-year master's degrees and rich academic heritage."},
                {'name': 'United States', 'summary': 'Flexible coursework and research opportunities.'},
            ],
        },
        'services': {
            'eyebrow': 'Our Services',
            'title': 'Everything you need to study abroad',
            'subtitle': 'From your first question to your first day on campus.',
            'items': [
                {'title': 'University Recommendations', 'description': 'We analyze your marks, budget, and goals to recommend the best-fit countries and universities.'},
                {'title': 'Visa Success Prediction', 'description': 'Get a realistic visa success probability based on your profile before you apply.'},
                {'title': 'University Application Support', 'description': 'End-to-end help with shortlisting, SOPs, LORs, essays, and submission.'},
                {'title': 'Documentation & Visa Processing', 'description': 'We prepare and verify every document so nothing gets rejected.'},
                {'title': 'Pre-Departure Briefing', 'description': 'Accommodation, travel, banking, and cultural orientation before you fly.'},
                {'title': 'Post-Arrival Support', 'description': 'We stay with you after landing — enrollment, local setup, and settling in.'},
            ],
        },
        'assessment': {
            'eyebrow': 'Visa Chance Check',
            'title': 'Know your chances before you apply',
            'body': 'Share your profile and our team will give you a realistic assessment of your visa chances and next steps.',
            'cta_label': 'Check My Visa Chances',
            'cta_href': '#contact',
            'points': ['Free profile review', 'Honest, evidence-based advice', 'No obligation'],
        },
        'testimonials': {
            'eyebrow': 'Student stories',
            'title': 'Student stories',
            'items': [
                {'quote': 'Replace this sample with a quote from a student who has agreed to share their experience.', 'name': 'Sample story', 'role': 'Edit before publishing'},
                {'quote': 'Share how your consultancy will guide students, in your own words.', 'name': 'Sample story', 'role': 'Edit before publishing'},
            ],
        },
        'contact': {
            'eyebrow': 'Get in touch',
            'title': "Let's plan your next step.",
            'body': 'Tell us about your goals and we will get back to you with a clear path forward.',
            'cta_label': 'Send us a message',
            'cta_href': '',
        },
        'footer': {
            'about': '',
            'tagline': '',
            'copyright': '',
        },
    },
    # Sections in default order: each one may be edited, reordered or removed.
    'section_order': ['hero', 'about', 'process', 'countries', 'services', 'assessment', 'testimonials', 'contact'],
}

# Editable section names (the ones a tenant can reorder/remove).
EDITABLE_SECTIONS = list(AIEC_TEMPLATE['section_order'])

# Single source of approved templates. Keyed by template key.
# A second visual option shares the same editable page model, so switching themes
# never destroys a tenant's existing text, contact details, or section order.
MINIMAL_TEMPLATE = copy.deepcopy(AIEC_TEMPLATE)
MINIMAL_TEMPLATE.update({
    'key': 'minimal-slate',
    'name': 'Minimal Slate',
    'description': 'A lighter, minimal layout with a slate and teal colour palette.',
})
MINIMAL_TEMPLATE['defaults']['theme'] = {
    'primary': '#164E63',
    'accent': '#0F766E',
    'ink': '#0F172A',
    'muted': '#64748B',
    'surface': '#FFFFFF',
    'surface_soft': '#F1F5F9',
}

TEMPLATES = {
    AIEC_TEMPLATE['key']: AIEC_TEMPLATE,
    MINIMAL_TEMPLATE['key']: MINIMAL_TEMPLATE,
}
DEFAULT_TEMPLATE_KEY = AIEC_TEMPLATE['key']


def template_for(key=None, version=None):
    """Return an exact persisted template version. Never silently fall back."""
    key = key or DEFAULT_TEMPLATE_KEY
    template = TEMPLATES.get(key)
    if template is None:
        raise KeyError(key)
    if version is not None and (not isinstance(version, int) or isinstance(version, bool) or version != template['version']):
        raise LookupError(f'{key}@{version}')
    return template


def seed_content(template_key=None, display_name='', version=None):
    """A fresh, independent copy of the template with the workspace's own name."""
    template = template_for(template_key, version)
    content = normalise({'template_key': template['key'], 'template_version': template['version']})
    content['brand']['name'] = display_name
    return content


def public_template(template_key=None):
    """The catalogue view the builder exposes (no secrets, no tenant data)."""
    template = template_for(template_key)
    return {
        'key': template['key'],
        'version': template['version'],
        'name': template['name'],
        'description': template['description'],
        'defaults': copy.deepcopy(template['defaults']),
        'section_order': list(template['section_order']),
        'editable_sections': list(EDITABLE_SECTIONS),
    }


def public_templates():
    return [public_template(key) for key in TEMPLATES]


# ---------------------------------------------------------------------------
# Content validation. This is the allow-list for what a browser may write:
# theme, brand, nav and the editable sections. Unknown keys are rejected rather
# than silently dropped, so a tampered payload fails with a specific reason.
# ---------------------------------------------------------------------------

TEXT_LIMITS = {
    'badge': 120, 'title': 160, 'highlight': 80, 'subtitle': 400,
    'eyebrow': 80, 'body': 1200, 'body_secondary': 1200, 'name': 120,
    'label': 120, 'description': 600, 'summary': 400, 'quote': 600,
    'role': 120, 'value': 40, 'step': 8,
    'cta_label': 60, 'cta_href': 300, 'primary_cta': 60, 'secondary_cta': 60,
    'primary_cta_href': 300, 'secondary_cta_href': 300,
    'tagline': 200, 'about': 600, 'copyright': 200,
    'contact_email': 254, 'contact_phone': 60, 'city': 80, 'contact_address': 300,
}

# key -> (limit, item schema or None). Item schemas are key -> text limit.
SECTION_SPECS = {
    'hero': {'text': ['badge', 'title', 'highlight', 'subtitle', 'primary_cta', 'primary_cta_href',
                      'secondary_cta', 'secondary_cta_href', 'image'],
             'lists': {'stats': {'value': 40, 'label': 120}}},
    'about': {'text': ['eyebrow', 'title', 'body', 'body_secondary'],
              'lists': {'highlights': None}},
    'process': {'text': ['eyebrow', 'title', 'subtitle'],
                'lists': {'steps': {'step': 8, 'title': 160, 'description': 600}}},
    'countries': {'text': ['eyebrow', 'title', 'subtitle'],
                  'lists': {'items': {'name': 120, 'summary': 400}}},
    'services': {'text': ['eyebrow', 'title', 'subtitle'],
                 'lists': {'items': {'title': 160, 'description': 600}}},
    'assessment': {'text': ['eyebrow', 'title', 'body', 'cta_label', 'cta_href'],
                   'lists': {'points': None}},
    'testimonials': {'text': ['eyebrow', 'title'],
                     'lists': {'items': {'quote': 600, 'name': 120, 'role': 120}}},
    'contact': {'text': ['eyebrow', 'title', 'body', 'cta_label', 'cta_href']},
}

BRAND_TEXT = ['name', 'tagline', 'logo_url', 'contact_email', 'contact_phone', 'city', 'contact_address']
NAV_TEXT = ['cta_label', 'cta_href']
FOOTER_TEXT = ['about', 'tagline', 'copyright']
MAX_LIST_ITEMS = 24
SITE_SECTIONS = ('section_order', 'theme', 'brand', 'nav', 'hero', 'about', 'process', 'countries',
                 'services', 'assessment', 'testimonials', 'contact', 'footer')


def _text(value, limit, path, problems):
    if not isinstance(value, str):
        problems.append(f'{path}: must be text')
        return
    if any(ord(c) < 32 and c not in '\n\r\t' for c in value):
        problems.append(f'{path}: contains a control character')
    elif len(value.strip()) > limit:
        problems.append(f'{path}: longer than {limit} characters')
    elif path.rsplit('.', 1)[-1] in URL_FIELDS and value.strip():
        link = value.strip()
        asset = path.rsplit('.', 1)[-1] in {'logo_url', 'image'}
        if not valid_url(link) or (asset and not link.startswith('https://')):
            problems.append(f'{path}: use an absolute HTTPS link' if asset else f'{path}: use HTTPS, mailto, tel or a local #section link')


def valid_url(value):
    """Allow contact links and approved remote assets, never embeddable HTML or scripts."""
    if not isinstance(value, str) or len(value) > 300 or not value:
        return False
    if value.startswith('#'):
        return len(value) > 1 and all(c.isalnum() or c in '-_' for c in value[1:])
    if value.startswith('mailto:'):
        return bool(re.fullmatch(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', value[7:]))
    if value.startswith('tel:'):
        return bool(re.fullmatch(r'\+?[0-9 ()-]{6,36}', value[4:]))
    if any(ord(c) <= 32 or c in '\\' for c in value):
        return False
    try:
        url = urlsplit(value)
        return url.scheme == 'https' and bool(url.hostname) and not url.username and not url.password and url.port in (None, 443)
    except ValueError:
        return False


def _list(value, path, item_spec, problems):
    if not isinstance(value, list):
        problems.append(f'{path}: must be a list')
        return
    if len(value) > MAX_LIST_ITEMS:
        problems.append(f'{path}: at most {MAX_LIST_ITEMS} items')
    for index, item in enumerate(value):
        item_path = f'{path}[{index}]'
        if item_spec is None:
            _text(item, 200, item_path, problems)
        elif not isinstance(item, dict):
            problems.append(f'{item_path}: must be an object')
        else:
            for key in sorted(set(item).difference(item_spec)):
                problems.append(f'{item_path}.{key}: unknown field')
            for key, limit in item_spec.items():
                if key in item:
                    _text(item[key], limit, f'{item_path}.{key}', problems)
                else:
                    problems.append(f'{item_path}.{key}: is required')


def _object(value, path, allowed, problems):
    if not isinstance(value, dict):
        problems.append(f'{path}: must be an object')
        return {}
    for key in sorted(set(value).difference(allowed)):
        problems.append(f'{path}.{key}: unknown field')
    return {key: item for key, item in value.items() if key in allowed}


def validate_content(content):
    """Return specific errors. Never insert defaults for malformed/null sections."""
    if not isinstance(content, dict):
        return ['content: must be an object']
    problems = []
    unknown = set(content).difference((*SITE_SECTIONS, 'schema_version'))
    if unknown:
        problems.append('content: unknown fields ' + ', '.join(sorted(unknown)))
    if 'schema_version' in content and (type(content['schema_version']) is not int or content['schema_version'] != 2):
        problems.append('schema_version: must be 2')
    theme = _object(content.get('theme'), 'theme', THEME_FIELDS, problems)
    for key, value in theme.items():
        if not _hex(value):
            problems.append(f'theme.{key}: use a 6-digit hex colour like #0C3B5E')
    brand = _object(content.get('brand'), 'brand', BRAND_TEXT, problems)
    for key, value in brand.items():
        _text(value, TEXT_LIMITS.get(key, 300), f'brand.{key}', problems)
    nav = _object(content.get('nav', {}), 'nav', NAV_TEXT, problems)
    for key, value in nav.items():
        _text(value, TEXT_LIMITS.get(key, 300), f'nav.{key}', problems)
    footer = _object(content.get('footer', {}), 'footer', FOOTER_TEXT, problems)
    for key, value in footer.items():
        _text(value, TEXT_LIMITS.get(key, 300), f'footer.{key}', problems)
    order = content.get('section_order', EDITABLE_SECTIONS)
    if not isinstance(order, list) or not all(isinstance(item, str) for item in order):
        problems.append('section_order: must be a list of section names')
    else:
        if len(set(order)) != len(order):
            problems.append('section_order: a section is listed twice')
        if set(order).difference(EDITABLE_SECTIONS):
            problems.append('section_order: unknown section')
    for name, spec in SECTION_SPECS.items():
        section = _object(content.get(name), name, set(spec.get('text', [])) | set(spec.get('lists', {})), problems)
        for key, value in section.items():
            if key in spec.get('text', []):
                _text(value, TEXT_LIMITS.get(key, 300), f'{name}.{key}', problems)
            else:
                _list(value, f'{name}.{key}', spec['lists'][key], problems)
    return problems


def _hex(value):
    return isinstance(value, str) and bool(re.fullmatch(r'#[0-9a-fA-F]{6}', value))


def normalise(content, template_key=None, version=None):
    """Normalise a validated draft against the exact selected template version."""
    selected_key = template_key or content.get('template_key') or DEFAULT_TEMPLATE_KEY
    selected_version = version if version is not None else content.get('template_version')
    template = template_for(selected_key, selected_version)
    base = copy.deepcopy(template['defaults'])
    source = copy.deepcopy(content)

    for name, spec in SECTION_SPECS.items():
        section = source.get(name, {})
        cleaned = {}
        for key in spec.get('text', []):
            raw = section.get(key, base.get(name, {}).get(key, ''))
            cleaned[key] = raw.strip() if isinstance(raw, str) else raw
        for key, item_spec in spec.get('lists', {}).items():
            items = section.get(key, base.get(name, {}).get(key, []))
            if item_spec is None:
                cleaned[key] = [item.strip() for item in items]
            else:
                cleaned[key] = [{k: item.get(k, '').strip() for k in item_spec} for item in items]
        base[name] = cleaned

    theme = dict(base['theme'], **source.get('theme', {}))
    brand = dict(base['brand'], **{key: source.get('brand', {}).get(key, base['brand'][key]).strip() for key in BRAND_TEXT})
    for key, value in brand.items():
        if key not in URL_FIELDS and value:
            if any(ord(c) < 32 and c not in '\n\r\t' for c in value):
                raise ValueError(f'brand.{key}: contains a control character')
    nav = dict(base['nav'], **{key: source.get('nav', {}).get(key, base['nav'][key]).strip() for key in NAV_TEXT})
    footer = dict(base['footer'], **{key: source.get('footer', {}).get(key, base['footer'][key]).strip() for key in FOOTER_TEXT})
    order = list(source.get('section_order', template['section_order']))
    return {
        'schema_version': 2, 'template_key': template['key'], 'template_version': template['version'],
        'section_order': order, 'theme': theme, 'brand': brand, 'nav': nav, 'footer': footer,
        **{name: base[name] for name in EDITABLE_SECTIONS},
    }
