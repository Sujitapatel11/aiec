import React, { useEffect, useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  ArrowLeft, Eye, Globe2, LayoutTemplate, Monitor, Palette, Plus, Save,
  Smartphone, Trash2, ExternalLink, CheckCircle2, AlertCircle,
} from 'lucide-react'
import { getTenantDomains, getTenantWebsiteSettings, updateTenantWebsiteSettings } from '../api'

const TEMPLATES = [
  { id: 'education-consultancy', name: 'Education Pro', description: 'Trust-focused layout for study-abroad consultancies.', primary: '#173B57', accent: '#D9A441', hero: 'Your future starts here', highlight: 'Guidance for every step.' },
  { id: 'modern-academy', name: 'Modern Academy', description: 'Bright, clean layout with a strong call to action.', primary: '#183B35', accent: '#78B89A', hero: 'Make your next move count', highlight: 'A clearer path to your future.' },
  { id: 'global-pathways', name: 'Global Pathways', description: 'Premium editorial look for international education brands.', primary: '#29234D', accent: '#C69BE8', hero: 'Your world. Your possibilities.', highlight: 'Global opportunities, personal guidance.' },
]

const EMPTY = {
  tagline: '', logo_url: '', primary_color: '#173B57', accent_color: '#D9A441',
  contact_email: '', contact_phone: '', city: '', is_published: false,
  content: {
    template: 'education-consultancy',
    hero_title: 'Your future starts here',
    hero_description: 'Personal guidance for your international education journey.',
    highlight_title: 'Guidance for every step.',
    highlight_description: 'Talk to our team about courses, universities and applications.',
    sections: [
      { id: 'services', title: 'Our Services', body: 'University selection, application guidance and student support.' },
      { id: 'about', title: 'About Us', body: 'We help students make confident decisions about their future.' },
    ],
  },
}

function Field({ label, value, onChange, multiline = false, placeholder = '' }) {
  const common = { value: value || '', onChange: e => onChange(e.target.value), placeholder, className: 'mt-1.5 w-full rounded-xl border border-slate-200 bg-white px-3.5 py-3 text-sm text-slate-800 outline-none transition focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100' }
  return <label className="block text-sm font-semibold text-slate-700">{label}{multiline ? <textarea rows={3} {...common}/> : <input {...common}/>}</label>
}

function WebsitePreview({ website, consultancyName, compact = false }) {
  const content = website.content || {}
  const sections = Array.isArray(content.sections) ? content.sections : []
  const primary = website.primary_color || '#173B57'
  const accent = website.accent_color || '#D9A441'
  return (
    <div className="min-h-full bg-white text-slate-800" style={{ fontFamily: 'Inter, ui-sans-serif, system-ui' }}>
      <header className="flex items-center justify-between gap-3 border-b border-slate-100 px-5 py-4">
        <div className="flex min-w-0 items-center gap-2 font-bold" style={{ color: primary }}>
          {website.logo_url ? <img src={website.logo_url} alt="" className="h-8 w-8 rounded-lg object-contain"/> : <span className="grid h-8 w-8 place-items-center rounded-lg text-white" style={{ background: primary }}>✦</span>}
          <span className="truncate">{consultancyName || 'Your Consultancy'}</span>
        </div>
        <a href={website.contact_email ? 'mailto:' + website.contact_email : '#preview-contact'} className="rounded-full px-4 py-2 text-xs font-bold text-white" style={{ background: primary }}>Contact</a>
      </header>
      <main>
        <section className={`grid gap-7 px-6 ${compact ? 'py-10' : 'py-14'} md:grid-cols-2 md:items-center`}>
          <div>
            <p className="mb-3 text-[10px] font-extrabold uppercase tracking-[.2em]" style={{ color: accent }}>{website.city || 'Your education journey'}</p>
            <h1 className={`font-black leading-tight tracking-tight ${compact ? 'text-3xl' : 'text-4xl'}`}>{content.hero_title || consultancyName || 'Your future starts here'}</h1>
            <p className="mt-4 text-sm leading-7 text-slate-600">{website.tagline || content.hero_description || 'Guidance for your next step.'}</p>
            <a href={website.contact_email ? 'mailto:' + website.contact_email : '#preview-contact'} className="mt-6 inline-flex rounded-full px-5 py-3 text-xs font-bold text-white" style={{ background: primary }}>Talk to our team</a>
          </div>
          <div className="rounded-[1.5rem] p-5" style={{ background: primary + '12' }}>
            <div className="rounded-2xl bg-white p-6 shadow-sm">
              <div className="mb-4 h-1.5 w-12 rounded-full" style={{ background: accent }}/>
              <h2 className="text-xl font-extrabold">{content.highlight_title || 'Guidance for every step.'}</h2>
              <p className="mt-3 text-sm leading-6 text-slate-600">{content.highlight_description || 'Personal guidance for your education journey.'}</p>
            </div>
          </div>
        </section>
        {sections.filter(Boolean).map((section, index) => <section key={section.id || index} className="border-t border-slate-100 px-6 py-9">
          <h2 className="text-2xl font-extrabold" style={{ color: primary }}>{section.title || 'Section title'}</h2>
          <p className="mt-3 whitespace-pre-wrap text-sm leading-7 text-slate-600">{section.body || ''}</p>
        </section>)}
      </main>
      <footer id="preview-contact" className="px-6 py-9 text-white" style={{ background: primary }}>
        <h2 className="text-xl font-extrabold">Let’s plan your next step.</h2>
        <p className="mt-2 text-sm text-white/75">{website.city || consultancyName || 'Your consultancy'}</p>
        <div className="mt-4 flex flex-wrap gap-4 text-xs">
          {website.contact_email && <a className="underline" href={'mailto:' + website.contact_email}>{website.contact_email}</a>}
          {website.contact_phone && <a className="underline" href={'tel:' + website.contact_phone}>{website.contact_phone}</a>}
        </div>
      </footer>
    </div>
  )
}

export default function WebsiteBuilder() {
  const [website, setWebsite] = useState(EMPTY)
  const [domains, setDomains] = useState([])
  const [consultancyName, setConsultancyName] = useState('Your Consultancy')
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [device, setDevice] = useState('desktop')
  const [tab, setTab] = useState('content')

  useEffect(() => {
    let alive = true
    Promise.all([getTenantWebsiteSettings(), getTenantDomains()])
      .then(([siteResponse, domainResponse]) => {
        if (!alive) return
        const data = siteResponse.data || {}
        setConsultancyName(data.consultancy?.name || 'Your Consultancy')
        setWebsite({ ...EMPTY, ...data, content: { ...EMPTY.content, ...(data.content || {}), sections: Array.isArray(data.content?.sections) ? data.content.sections : EMPTY.content.sections } })
        setDomains(domainResponse.data || [])
      })
      .catch(err => { if (alive) setError(err.response?.data?.error || 'Could not load your website workspace. Please sign in with the consultancy owner account.') })
      .finally(() => { if (alive) setLoading(false) })
    return () => { alive = false }
  }, [])

  const selectedTemplate = useMemo(() => TEMPLATES.find(item => item.id === website.content.template) || TEMPLATES[0], [website.content.template])
  const primaryDomain = domains.find(domain => domain.is_verified && domain.is_primary)
  const verifiedDomain = domains.find(domain => domain.is_verified)
  const setContent = (key, value) => setWebsite(current => ({ ...current, content: { ...current.content, [key]: value } }))
  const chooseTemplate = template => {
    setWebsite(current => ({ ...current, primary_color: template.primary, accent_color: template.accent, content: { ...current.content, template: template.id, hero_title: template.hero, highlight_title: template.highlight } }))
  }
  const updateSection = (index, key, value) => setWebsite(current => {
    const sections = [...(current.content.sections || [])]
    sections[index] = { ...sections[index], [key]: value }
    return { ...current, content: { ...current.content, sections } }
  })
  const addSection = () => setWebsite(current => ({ ...current, content: { ...current.content, sections: [...(current.content.sections || []), { id: 'section-' + Date.now(), title: 'New section', body: 'Add your content here.' }] } }))
  const removeSection = index => setWebsite(current => ({ ...current, content: { ...current.content, sections: current.content.sections.filter((_, i) => i !== index) } }))

  const save = async (publish = false) => {
    setSaving(true); setError(''); setNotice('')
    try {
      if (publish && !primaryDomain) {
        setError('Publishing requires a verified primary custom domain. Add, verify and set one as primary in Domain settings first. Your draft can still be saved and previewed now.')
        return
      }
      const payload = { ...website, is_published: publish ? true : Boolean(website.is_published) }
      const response = await updateTenantWebsiteSettings(payload)
      setWebsite(current => ({ ...current, ...response.data }))
      setNotice(publish ? 'Website published. Your verified primary domain is ready to serve it.' : 'Draft saved successfully.')
    } catch (err) {
      setError(err.response?.data?.error || 'Could not save your website. Please retry.')
    } finally { setSaving(false) }
  }

  if (loading) return <div className="grid min-h-screen place-items-center bg-slate-50 text-slate-500">Loading website builder…</div>

  return (
    <div className="min-h-screen bg-slate-100 text-slate-900">
      <header className="sticky top-0 z-20 border-b border-slate-200 bg-white/95 backdrop-blur">
        <div className="mx-auto flex max-w-[1500px] flex-wrap items-center justify-between gap-3 px-4 py-3">
          <div className="flex items-center gap-3">
            <Link to="/dashboard" className="rounded-xl border border-slate-200 p-2 text-slate-600 hover:bg-slate-50" aria-label="Back to dashboard"><ArrowLeft size={18}/></Link>
            <div><p className="text-xs font-bold uppercase tracking-[.18em] text-indigo-600">UrmiNexus Website Builder</p><h1 className="text-lg font-extrabold">Build your website</h1></div>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <Link to="/tenant-settings" className="rounded-xl border border-slate-200 px-3 py-2 text-xs font-bold text-slate-700">Domain settings</Link>
            <button onClick={() => setTab('preview')} className="inline-flex items-center gap-2 rounded-xl border border-slate-200 px-3 py-2 text-xs font-bold"><Eye size={15}/> Preview</button>
            <button onClick={() => save(false)} disabled={saving} className="inline-flex items-center gap-2 rounded-xl bg-slate-900 px-4 py-2 text-xs font-bold text-white disabled:opacity-50"><Save size={15}/>{saving ? 'Saving…' : 'Save draft'}</button>
            <button onClick={() => save(true)} disabled={saving || Boolean(website.is_published)} className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-4 py-2 text-xs font-bold text-white disabled:opacity-50"><Globe2 size={15}/>{website.is_published ? 'Published' : 'Publish'}</button>
          </div>
        </div>
      </header>

      <main className="mx-auto grid max-w-[1500px] gap-5 px-4 py-5 xl:grid-cols-[390px_minmax(0,1fr)]">
        <section className="space-y-4">
          <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
            <div className="mb-3 flex items-center gap-2"><LayoutTemplate size={18} className="text-indigo-600"/><h2 className="font-extrabold">Choose a template</h2></div>
            <div className="grid gap-2">
              {TEMPLATES.map(template => <button key={template.id} onClick={() => chooseTemplate(template)} className={`rounded-xl border p-3 text-left transition ${selectedTemplate.id === template.id ? 'border-indigo-500 bg-indigo-50 ring-1 ring-indigo-200' : 'border-slate-200 hover:border-slate-300'}`}>
                <div className="flex items-center justify-between"><span className="text-sm font-bold">{template.name}</span>{selectedTemplate.id === template.id && <CheckCircle2 size={16} className="text-indigo-600"/>}</div>
                <p className="mt-1 text-xs leading-5 text-slate-500">{template.description}</p>
                <div className="mt-2 flex gap-1.5"><span className="h-3 w-8 rounded-full" style={{ background: template.primary }}/><span className="h-3 w-8 rounded-full" style={{ background: template.accent }}/></div>
              </button>)}
            </div>
          </div>

          <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
            <div className="mb-4 flex gap-2 border-b border-slate-100 pb-3">
              <button onClick={() => setTab('content')} className={`rounded-lg px-3 py-2 text-xs font-bold ${tab === 'content' ? 'bg-indigo-600 text-white' : 'bg-slate-100 text-slate-600'}`}>Content</button>
              <button onClick={() => setTab('design')} className={`rounded-lg px-3 py-2 text-xs font-bold ${tab === 'design' ? 'bg-indigo-600 text-white' : 'bg-slate-100 text-slate-600'}`}><Palette size={13} className="mr-1 inline"/> Design</button>
              <button onClick={() => setTab('preview')} className={`rounded-lg px-3 py-2 text-xs font-bold ${tab === 'preview' ? 'bg-indigo-600 text-white' : 'bg-slate-100 text-slate-600'}`}><Eye size={13} className="mr-1 inline"/> Preview</button>
            </div>

            {tab === 'content' && <div className="space-y-4">
              <Field label="Website tagline" value={website.tagline} onChange={value => setWebsite({ ...website, tagline: value })} placeholder="Your trusted study abroad partner"/>
              <Field label="Hero heading" value={website.content.hero_title} onChange={value => setContent('hero_title', value)}/>
              <Field label="Hero description" value={website.content.hero_description} onChange={value => setContent('hero_description', value)} multiline/>
              <Field label="Highlight heading" value={website.content.highlight_title} onChange={value => setContent('highlight_title', value)}/>
              <Field label="Highlight description" value={website.content.highlight_description} onChange={value => setContent('highlight_description', value)} multiline/>
              <div className="border-t border-slate-100 pt-4">
                <div className="mb-3 flex items-center justify-between"><h3 className="text-sm font-extrabold">Website sections</h3><button onClick={addSection} className="inline-flex items-center gap-1 rounded-lg bg-indigo-50 px-2.5 py-2 text-xs font-bold text-indigo-700"><Plus size={14}/> Add section</button></div>
                <div className="space-y-3">{(website.content.sections || []).map((section, index) => <div key={section.id || index} className="rounded-xl border border-slate-200 p-3">
                  <div className="mb-2 flex items-center justify-between"><span className="text-xs font-bold text-slate-500">SECTION {index + 1}</span><button onClick={() => removeSection(index)} aria-label="Remove section" className="rounded-lg p-1.5 text-rose-500 hover:bg-rose-50"><Trash2 size={14}/></button></div>
                  <Field label="Section title" value={section.title} onChange={value => updateSection(index, 'title', value)}/>
                  <div className="mt-3"><Field label="Section text" value={section.body} onChange={value => updateSection(index, 'body', value)} multiline/></div>
                </div>)}</div>
              </div>
            </div>}

            {tab === 'design' && <div className="space-y-4">
              <Field label="Logo image URL" value={website.logo_url} onChange={value => setWebsite({ ...website, logo_url: value })} placeholder="https://example.com/logo.png"/>
              <Field label="Contact email" value={website.contact_email} onChange={value => setWebsite({ ...website, contact_email: value })} placeholder="hello@example.com"/>
              <Field label="Contact phone" value={website.contact_phone} onChange={value => setWebsite({ ...website, contact_phone: value })} placeholder="+977 ..."/>
              <Field label="City / location" value={website.city} onChange={value => setWebsite({ ...website, city: value })} placeholder="Kathmandu"/>
              <div className="grid grid-cols-2 gap-3">
                <label className="text-sm font-semibold text-slate-700">Primary color<input type="color" value={website.primary_color} onChange={e => setWebsite({ ...website, primary_color: e.target.value })} className="mt-2 h-12 w-full rounded-xl border border-slate-200 p-1"/></label>
                <label className="text-sm font-semibold text-slate-700">Accent color<input type="color" value={website.accent_color} onChange={e => setWebsite({ ...website, accent_color: e.target.value })} className="mt-2 h-12 w-full rounded-xl border border-slate-200 p-1"/></label>
              </div>
            </div>}

            {tab === 'preview' && <div className="space-y-3">
              <p className="text-sm leading-6 text-slate-600">This preview uses your current unsaved edits. Save the draft when you are happy with it.</p>
              <div className="flex gap-2">
                <button onClick={() => setDevice('desktop')} className={`rounded-lg px-3 py-2 text-xs font-bold ${device === 'desktop' ? 'bg-slate-900 text-white' : 'bg-slate-100 text-slate-600'}`}><Monitor size={14} className="mr-1 inline"/> Desktop</button>
                <button onClick={() => setDevice('mobile')} className={`rounded-lg px-3 py-2 text-xs font-bold ${device === 'mobile' ? 'bg-slate-900 text-white' : 'bg-slate-100 text-slate-600'}`}><Smartphone size={14} className="mr-1 inline"/> Mobile</button>
              </div>
              <p className="text-xs text-slate-500">Preview is shown on the right. This is not public until published.</p>
            </div>}
          </div>

          <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
            <div className="flex items-start gap-3">
              {verifiedDomain ? <CheckCircle2 size={19} className="mt-0.5 text-emerald-600"/> : <AlertCircle size={19} className="mt-0.5 text-amber-600"/>}
              <div><h3 className="text-sm font-extrabold">Publishing status</h3>
                <p className="mt-1 text-xs leading-5 text-slate-600">{primaryDomain ? `Primary domain: ${primaryDomain.domain}` : verifiedDomain ? `Verified domain found: ${verifiedDomain.domain}. Set it as primary in Domain settings before launch.` : 'You can build, edit, save and preview without a domain. To publish, add and verify your own domain.'}</p>
                {!primaryDomain && <Link to="/tenant-settings" className="mt-2 inline-flex items-center gap-1 text-xs font-bold text-indigo-700">Configure domain <ExternalLink size={12}/></Link>}
              </div>
            </div>
          </div>
          {error && <div role="alert" className="rounded-xl border border-rose-200 bg-rose-50 p-3 text-sm text-rose-700">{error}</div>}
          {notice && <div role="status" className="rounded-xl border border-emerald-200 bg-emerald-50 p-3 text-sm text-emerald-700">{notice}</div>}
        </section>

        <section className="min-w-0 overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
          <div className="flex items-center justify-between border-b border-slate-200 bg-white px-4 py-3">
            <div><p className="text-xs font-bold text-slate-500">LIVE PREVIEW</p><p className="text-sm font-bold text-slate-800">{consultancyName}</p></div>
            <div className="flex items-center gap-2 text-xs text-slate-500"><span className="h-2 w-2 rounded-full bg-emerald-500"/>{website.is_published ? 'Published version' : 'Draft · not public'}</div>
          </div>
          <div className="overflow-auto bg-slate-100 p-3 sm:p-5">
            <div className={`mx-auto overflow-hidden rounded-xl border border-slate-200 bg-white shadow-lg transition-all ${device === 'mobile' ? 'max-w-[390px]' : 'max-w-[980px]'}`}>
              <WebsitePreview website={website} consultancyName={consultancyName}/>
            </div>
          </div>
        </section>
      </main>
    </div>
  )
}
