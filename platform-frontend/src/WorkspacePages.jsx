import { useEffect, useRef, useState } from 'react'
import { Link, Navigate, useNavigate, useParams, useSearchParams } from 'react-router-dom'
import { api } from './api'
import { useAuth } from './auth'
import { Field, Notice, Shell } from './AuthPages'

export const zones = ['UTC', 'Asia/Kolkata', 'Asia/Kathmandu', 'Asia/Dhaka', 'Asia/Dubai', 'Asia/Singapore', 'Australia/Sydney', 'Europe/London', 'America/Toronto']

export function Onboarding() {
  const { account, refresh } = useAuth()
  const navigate = useNavigate()
  const [form, setForm] = useState({ name: '', slug: '', timezone: 'Asia/Kathmandu' })
  const [availability, setAvailability] = useState({ slug: '', available: null, suggestions: [] })
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const intent = useRef(crypto.randomUUID())
  function update(field, value) { intent.current = crypto.randomUUID(); setForm((old) => ({ ...old, [field]: value })) }
  useEffect(() => {
    const slug = form.slug
    if (!/^[a-z0-9](?:[a-z0-9-]{1,46}[a-z0-9])$/.test(slug) || slug.includes('--')) { setAvailability({ slug, available: null, suggestions: [] }); return }
    const controller = new AbortController()
    const timer = setTimeout(async () => {
      try {
        const result = await api(`slug-availability?slug=${encodeURIComponent(slug)}`, { signal: controller.signal })
        if (!controller.signal.aborted) setAvailability({ ...result, slug })
      } catch (failure) { if (failure.name !== 'AbortError') setAvailability({ slug, available: null, suggestions: [], error: true }) }
    }, 350)
    return () => { clearTimeout(timer); controller.abort() }
  }, [form.slug])
  async function submit(event) {
    event.preventDefault(); setError('')
    if (form.name.trim().length < 2) { setError('Enter a workspace name of at least 2 characters.'); return }
    if (form.slug.includes('--') || !/^[a-z0-9](?:[a-z0-9-]{1,46}[a-z0-9])$/.test(form.slug)) { setError('Use 3–48 lowercase letters, digits and single hyphens for the address.'); return }
    setBusy(true)
    try {
      const result = await api('workspaces', { method: 'POST', body: { ...form, request_key: intent.current } })
      await refresh(); navigate(`/app/${result.workspace.id}/setup`, { replace: true })
    } catch (failure) {
      if (failure.status === 0 || failure.status >= 500) await refresh()
      setError(failure.message)
    } finally { setBusy(false) }
  }
  return <Shell><p className="eyebrow">Consultancy profile</p><h1>Create your workspace.</h1>
    <p className="lede">Creating a workspace saves a private website draft. It does not publish anything.</p>
    <p className="stepline">Account verified · Workspace profile · Website setup</p>
    {account.workspaces.length > 0 ? <Notice><strong>{account.workspaces[0].name}</strong> is ready. <Link to={`/app/${account.workspaces[0].id}/setup`}>Continue setup</Link> or <Link to={`/app/${account.workspaces[0].id}`}>open your workspace</Link>.</Notice> : <>
      {error && <Notice tone="danger">{error}</Notice>}
      <form onSubmit={submit} noValidate className="card stack">
        <Field id="name" label="Workspace name" autoComplete="organization" value={form.name} onChange={(e) => update('name', e.target.value)} />
        <Field id="slug" label="Website address" autoComplete="off" hint="Lowercase letters, digits and single hyphens." value={form.slug} onChange={(e) => update('slug', e.target.value.toLowerCase())} />
        <p className="small">Public path after publishing: <code>/sites/{form.slug || 'your-consultancy'}/</code>. Custom subdomains are not connected.</p>
        {availability.slug === form.slug && <div className="small" aria-live="polite">{availability.available === true ? 'Address available.' : availability.available === false ? <>Address taken. {availability.suggestions.map((suggestion) => <button type="button" className="linkbutton" key={suggestion} onClick={() => update('slug', suggestion)}>{suggestion}</button>)}</> : availability.error ? 'Could not check availability. The server will check when you continue.' : 'Checking availability…'}</div>}
        <div className="field"><label htmlFor="timezone">Timezone</label><select id="timezone" value={form.timezone} onChange={(e) => update('timezone', e.target.value)}>{zones.map((zone) => <option key={zone}>{zone}</option>)}</select></div>
        <button className="button primary" disabled={busy || (availability.slug === form.slug && availability.available === false)}>{busy ? 'Creating workspace…' : 'Create workspace'}</button>
        <p className="small">If the connection is interrupted, retry with the same details or reload to check your workspace list.</p>
      </form>
    </>}
    <button className="button" onClick={async () => { await api('auth/sign-out', { method: 'POST' }); navigate('/sign-in', { replace: true }) }}>Sign out</button>
  </Shell>
}

const editorText = (value, onChange, multiline = false, label = '') => multiline
  ? <textarea className="builder-input" aria-label={label} value={value} onChange={(e) => onChange(e.target.value)} />
  : <input className="builder-input" aria-label={label} value={value} onChange={(e) => onChange(e.target.value)} />

// The preview and public page share only serialised data and fixed rendering logic.
function SiteView({ content: c, preview }) {
  const label = { hero: 'Introduction', about: 'About', process: 'Our process', countries: 'Destinations', services: 'Services', assessment: 'Assessment', testimonials: 'Testimonials', contact: 'Contact' }
  const heading = (name) => <><p className="eyebrow">{c[name].eyebrow}</p><h2>{c[name].title}</h2>{c[name].subtitle && <p>{c[name].subtitle}</p>}</>
  const items = (list, fields) => list.map((item, i) => <article className="tenant-mini" key={i}>{fields.map(([key, title]) => title ? <h3 key={key}>{item[key]}</h3> : <p key={key}>{item[key]}</p>)}</article>)
  return <div className="public-site" style={{ '--tenant-primary': c.theme.primary, '--tenant-accent': c.theme.accent, '--tenant-ink': c.theme.ink, '--tenant-muted': c.theme.muted, '--tenant-surface': c.theme.surface, '--tenant-soft': c.theme.surface_soft }}>
    <header className="tenant-header"><span className="tenant-brand">{c.brand.logo_url && <img src={c.brand.logo_url} alt="" width="36" height="36" />}{c.brand.name}</span><span>{c.nav.cta_label}</span></header>
    <div className="shell tenant-wrap">
      {preview && <p className="small">Private preview · Saved draft version. Links do not open external sites in preview.</p>}
      {c.section_order.map((name) => {
        if (name === 'hero') return <section key={name} className="tenant-hero" aria-label={label[name]}><p className="eyebrow">{c.hero.badge}</p><h1>{c.hero.title}</h1><p>{c.hero.subtitle}</p><div className="actions"><span>{c.hero.primary_cta}</span><span>{c.hero.secondary_cta}</span></div>{c.hero.image && <img className="tenant-photo" src={c.hero.image} alt="" width="640" height="300" />}<div className="tenant-card-grid">{c.hero.stats.map((row, i) => <div className="tenant-stat" key={i}><strong>{row.value}</strong><span>{row.label}</span></div>)}</div></section>
        if (name === 'about') return <section key={name} className="tenant-section" aria-label={label[name]}>{heading(name)}<p>{c.about.body}</p><p>{c.about.body_secondary}</p><ul className="tenant-checklist">{c.about.highlights.map((v, i) => <li key={i}>{v}</li>)}</ul></section>
        if (name === 'process') return <section key={name} className="tenant-section" aria-label={label[name]}>{heading(name)}<div className="tenant-card-grid">{c.process.steps.map((row, i) => <div className="tenant-mini" key={i}><p>{row.step}</p><h3>{row.title}</h3><p>{row.description}</p></div>)}</div></section>
        if (name === 'countries') return <section key={name} className="tenant-section" aria-label={label[name]}>{heading(name)}<div className="tenant-card-grid">{items(c.countries.items, [['name', true], ['summary', false]])}</div></section>
        if (name === 'services') return <section key={name} className="tenant-section" aria-label={label[name]}>{heading(name)}<div className="tenant-card-grid">{items(c.services.items, [['title', true], ['description', false]])}</div></section>
        if (name === 'assessment') return <section key={name} className="tenant-section tenant-cta" aria-label={label[name]}>{heading(name)}<p>{c.assessment.body}</p><ul className="tenant-checklist">{c.assessment.points.map((v, i) => <li key={i}>{v}</li>)}</ul><p>{c.assessment.cta_label}</p></section>
        if (name === 'testimonials') return <section key={name} className="tenant-section" aria-label={label[name]}>{heading(name)}<div className="tenant-card-grid">{items(c.testimonials.items, [['quote', false], ['name', true], ['role', false]])}</div></section>
        if (name === 'contact') return <section key={name} className="tenant-section tenant-cta" aria-label={label[name]}>{heading(name)}<p>{c.contact.body}</p>{c.brand.contact_email && <p>{c.brand.contact_email}</p>}{c.brand.contact_phone && <p>{c.brand.contact_phone}</p>}{c.brand.contact_address && <p>{c.brand.contact_address}</p>}<p>{c.contact.cta_label}</p></section>
        return null
      })}
    </div>
    <footer className="tenant-footer">{c.brand.name}{c.footer.about && <span>{c.footer.about}</span>}{c.footer.tagline && <span>{c.footer.tagline}</span>}{c.footer.copyright && <span>{c.footer.copyright}</span>}</footer>
  </div>
}

const sections = ['hero', 'about', 'process', 'countries', 'services', 'assessment', 'testimonials', 'contact']
const labels = { hero: 'Hero', about: 'About', process: 'Process', countries: 'Destinations', services: 'Services', assessment: 'Assessment', testimonials: 'Testimonials', contact: 'Contact' }
const copy = (value) => structuredClone(value)

function SectionEditor({ content, change }) {
  const [selected, setSelected] = useState('hero')
  const c = content
  const set = (fn) => { const next = copy(c); fn(next); change(next) }
  const input = (section, key, text = false, label = key) => <div key={key}><label className="builder-label">{label}{text ? editorText(c[section][key], (value) => set((d) => { d[section][key] = value }), true) : editorText(c[section][key], (value) => set((d) => { d[section][key] = value }))}</label></div>
  const list = (section, key, fields) => <div><label className="builder-label">{key}</label> {c[section][key].map((item, i) => <div key={i} className="builder-list-item"><div className="builder-row">{fields.map(([field, text, long, name]) => <label key={field} className="small">{name}{editorText(item[field], (value) => set((d) => { d[section][key][i][field] = value }), long, `${name} ${i + 1}`)}</label>)}</div><button type="button" className="linkbutton" onClick={() => set((d) => { d[section][key].splice(i, 1) })}>Remove item {i + 1}</button></div>)}<button type="button" className="button" onClick={() => set((d) => { if (d[section][key].length < 24) d[section][key].push(Object.fromEntries(fields.map(([field]) => [field, '']))) })}>Add item</button></div>
  const reorder = (index, offset) => set((d) => { const order = d.section_order; if (index + offset < 0 || index + offset >= order.length) return; ;[order[index], order[index + offset]] = [order[index + offset], order[index]] })
  return <div className="stack">
    <div className="field"><label htmlFor="builder-section">Edit section</label><select id="builder-section" value={selected} onChange={(e) => setSelected(e.target.value)}>{sections.map((name) => <option key={name} value={name}>{labels[name]}</option>)}</select></div>
    <p className="small">Choose which sections to show and their order. Editing content here does not save it.</p>
    <ol>{c.section_order.map((name, i) => <li key={name}><button type="button" className="linkbutton" onClick={() => setSelected(name)}>{labels[name]}</button><button type="button" className="button" aria-label={`Move ${labels[name]} up`} disabled={i === 0} onClick={() => reorder(i, -1)}>↑</button><button type="button" className="button" aria-label={`Move ${labels[name]} down`} disabled={i === c.section_order.length - 1} onClick={() => reorder(i, 1)}>↓</button><button type="button" className="linkbutton" onClick={() => set((d) => { d.section_order = d.section_order.filter((s) => s !== name) })}>Hide {labels[name]}</button></li>)}</ol>
    <div className="actions">{sections.filter((name) => !c.section_order.includes(name)).map((name) => <button key={name} type="button" className="linkbutton" onClick={() => set((d) => { d.section_order.push(name) })}>Show {labels[name]}</button>)}</div>
    {selected === 'hero' && <>{input('hero', 'title')}{input('hero', 'highlight')}{input('hero', 'badge')}{input('hero', 'subtitle', true)}{input('hero', 'primary_cta', false, 'Primary button label')}{input('hero', 'primary_cta_href', false, 'Primary link (HTTPS or #contact)')}{input('hero', 'secondary_cta', false, 'Secondary button label')}{input('hero', 'secondary_cta_href', false, 'Secondary link')}{input('hero', 'image', false, 'Hero image link (HTTPS)')}{list('hero', 'stats', [['value', false, false, 'Value'], ['label', false, false, 'Label']])}</>}
    {selected === 'about' && <>{input('about', 'eyebrow')}{input('about', 'title')}{input('about', 'body', true)}{input('about', 'body_secondary', true)}<div><label className="builder-label">Highlights (one per line)</label>{editorText(c.about.highlights.join('\n'), (value) => set((d) => { d.about.highlights = value ? value.split('\n') : [] }), true, 'Highlights, one per line')}</div></>}
    {(selected === 'process' || selected === 'countries' || selected === 'services') && <>{input(selected, 'eyebrow')}{input(selected, 'title')}{input(selected, 'subtitle', true)}{selected === 'process' && list('process', 'steps', [['step', false, false, 'Step'], ['title', false, false, 'Title'], ['description', true, true, 'Description']])}{selected === 'countries' && list('countries', 'items', [['name', false, false, 'Destination'], ['summary', true, true, 'Summary']])}{selected === 'services' && list('services', 'items', [['title', false, false, 'Service'], ['description', true, true, 'Description']])}</>}
    {(selected === 'assessment' || selected === 'contact') && <>{input(selected, 'eyebrow')}{input(selected, 'title')}{input(selected, 'body', true)}{input(selected, 'cta_label', false, 'Button label')}{input(selected, 'cta_href', false, 'Button link (HTTPS, mailto, tel or #contact)')}{selected === 'assessment' && <div><label className="builder-label">Points (one per line)</label>{editorText(c.assessment.points.join('\n'), (value) => set((d) => { d.assessment.points = value ? value.split('\n') : [] }), true, 'Assessment points, one per line')}</div>}</>}
    {selected === 'testimonials' && <>{input(selected, 'eyebrow')}{input(selected, 'title')}{list('testimonials', 'items', [['quote', true, true, 'Quote'], ['name', false, false, 'Name'], ['role', false, false, 'Role']])}<p className="small">Only publish stories you have permission to share.</p></>}
  </div>
}

export function Workspace({ setup = false, draft = false }) {
  const [query] = useSearchParams()
  const { account, refresh } = useAuth()
  const { workspace } = useParams()
  const navigate = useNavigate()
  const workspaceData = account.workspaces.find((item) => item.id === workspace)
  const [saved, setSaved] = useState(null)
  const [form, setForm] = useState(null)
  const [templates, setTemplates] = useState([])
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)
  const [publishing, setPublishing] = useState(false)
  const [saveResult, setSaveResult] = useState('')
  const [conflict, setConflict] = useState(false)
  const [publication, setPublication] = useState(null)
  const [fieldErrors, setFieldErrors] = useState([])
  const change = (content) => { setSaveResult(''); setFieldErrors([]); setForm(content) }
  const dirty = !!form && !!saved && JSON.stringify(form) !== JSON.stringify(saved.content)
  const reload = async () => {
    setError('')
    try {
      const data = await api(`workspaces/${workspace}/site`)
      setSaved(data)
      setForm(copy(data.content))
      setConflict(false)
      setFieldErrors([])
    } catch (failure) {
      if (failure.status === 403) await refresh()
      setError(failure.message)
    }
  }
  useEffect(() => {
    if (!workspaceData) return
    let active = true
    api(`workspaces/${workspace}/site`).then((data) => {
      if (!active) return
      setSaved(data); setForm(copy(data.content)); setError(''); setConflict(false); setFieldErrors([])
    }).catch((failure) => { if (active) setError(failure.message) })
    api('templates').then((data) => {
      if (active) setTemplates(Array.isArray(data.templates) ? data.templates : [])
    }).catch(() => { if (active) setTemplates([]) })
    return () => { active = false }
  }, [workspaceData, workspace])
  async function save(event) {
    event.preventDefault()
    if (!dirty && !conflict) return
    setSaving(true); setError(''); setSaveResult(''); setFieldErrors([])
    try {
      const result = await api(`workspaces/${workspace}/site`, { method: 'PUT', body: { version: saved.version, content: form } })
      setSaved(result); setForm(copy(result.content)); setConflict(false)
      setSaveResult('Draft saved. This does not change the published website.')
    } catch (failure) {
      if (failure.status === 409) setConflict(true)
      setError(failure.message)
      if (failure.data?.error?.fields) setFieldErrors(failure.data.error.fields)
    } finally { setSaving(false) }
  }
  async function updatePublication(action) {
    if (action === 'unpublish' && !window.confirm('Take the published website offline? The saved draft will remain.')) return
    setPublishing(true); setError(''); setSaveResult(''); setPublication(null)
    try {
      const result = await api(`workspaces/${workspace}/site/publish`, { method: 'POST', body: { action } })
      setSaved(result.site); setPublication(result)
      setSaveResult(action === 'publish' ? 'Website published from the saved draft.' : 'Website unpublished. The saved draft remains.')
    } catch (failure) { setError(failure.message) } finally { setPublishing(false) }
  }
  if (!workspaceData) return <Shell><p className="eyebrow">Workspace access</p><h1>This workspace is not available.</h1><p>It is not an active workspace for the signed-in account. No workspace data has been loaded.</p><Link to="/onboarding">Return to your workspaces</Link></Shell>
  if (!saved || !form) return <Shell><h1>{workspaceData.name}</h1><p role="status">Loading your workspace…</p>{error && <><Notice tone="danger">{error}</Notice><button className="button" onClick={reload}>Retry</button></>}</Shell>
  const website = saved.publication_state === 'published'
  const overview = setup || !draft
  if (draft && query.get('preview') === '1') return <Shell wide><h1>Private saved-draft preview</h1><p>Draft v{saved.version}. This preview is not public.</p><Link className="button" to={`/app/${workspace}/draft`}>Return to website builder</Link><SiteView content={saved.content} preview /></Shell>
  return <Shell wide><div className="context"><div><p className="eyebrow">Consultancy workspace · Owner</p><h1>{workspaceData.name}</h1><p className="small">{website ? (saved.version !== saved.publication_version ? 'Published website · Has unpublished changes' : 'Published website · Up to date') : 'Private draft · Not published'} · {workspaceData.timezone}</p></div><button className="button" onClick={async () => { await api('auth/sign-out', { method: 'POST' }); navigate('/sign-in', { replace: true }) }}>Sign out</button></div>
    <nav className="tabs" aria-label="Workspace sections">
      <Link to={`/app/${workspace}`} aria-current={overview ? 'page' : undefined}>Website overview</Link>
      <Link to={`/app/${workspace}/draft`} aria-current={draft ? 'page' : undefined}>Website builder</Link>
    </nav>
    {overview && <div className="workspace-grid"><div className="stack">
      {dirty && <Notice tone="warning">You have unsaved changes. <Link to={`/app/${workspace}/draft`}>Continue editing</Link></Notice>}
      <section className="card stack"><p className="eyebrow">Website</p><h2>{saved.brand.name}</h2><p>Choose and edit the template, then preview and publish it. Drafts and the live website are saved separately.</p><div className="actions"><Link className="button primary" to={`/app/${workspace}/draft`}>Open website builder</Link>{website && <a className="button" href={`/sites/${workspaceData.slug}/`} target="_blank" rel="noopener noreferrer">View published website</a>}{saved.preview.available && <Link className="button" to={`/app/${workspace}/draft?preview=1`}>Open private preview</Link>}</div></section>
      <section className="card"><h2>How publishing works</h2><ul><li>Your saved draft is private until you explicitly publish it.</li><li>Published visitors see the last published version. Saving a newer draft does not update the website until you publish again.</li><li>Unpublishing takes the website offline but keeps your draft.</li></ul><p className="small">Custom domains, uploaded media and lead collection are not connected. Image and logo fields accept HTTPS links. Your workspace receives its own copy of the selected template; it does not share editable content with AIEC or another consultancy.</p></section>
      <section className="card"><h2>Operations</h2><p>Lead, enquiry and follow-up management are not connected to this workspace. No CRM records are shown.</p></section>
    </div><aside className="card site-summary"><p className="eyebrow">{website ? 'Published website' : 'Private draft'}</p><h2>{saved.brand.name}</h2><h3>{saved.home.headline}</h3><p>{saved.home.summary}</p><p><span className="badge">{website ? 'Published' : 'Not published'}</span></p><p className="small">{saved.template.key} · Template version {saved.template.version}</p>{saved.published_at && <p className="small">Published {new Date(saved.published_at).toLocaleString()}.</p>}</aside></div>}
    {draft && <div className="builder-layout">
      <section className="card stack builder-panel" aria-labelledby="builder-title"><div><p className="eyebrow">Website builder</p><h2 id="builder-title">Edit your saved draft</h2><p className="small">Template: {saved.template.key} · version {saved.template.version} · saved draft v{saved.version}</p></div>
        {!dirty && !conflict && <Notice>All changes are saved on the server.</Notice>}
        {dirty && <Notice tone="warning">Unsaved changes. Save your draft to keep them.</Notice>}
        {saveResult && <Notice tone="success">{saveResult}</Notice>}
        {error && <Notice tone="danger">{error}</Notice>}
        {!saved.publication_enabled && <Notice tone="warning">Public website hosting is disabled on this server. You can still edit, save and preview; publishing is unavailable until hosting is enabled.</Notice>}
        {conflict && <div className="stack"><p>Another session saved a newer draft. Copy any text you need before reloading; reloading replaces this unsaved form with the latest version.</p><button type="button" className="button" onClick={reload}>Load latest saved draft</button></div>}
        {fieldErrors.length > 0 && <ul className="small" aria-label="Draft validation details">{fieldErrors.map((line, i) => <li key={i}>{line}</li>)}</ul>}
        <form className="stack" onSubmit={save}>
          <fieldset><legend><strong>Brand &amp; contact</strong></legend><div className="builder-row"><label className="small">Website name{editorText(form.brand.name, (v) => change({ ...form, brand: { ...form.brand, name: v } }), false, 'Website name')}</label><label className="small">Tagline{editorText(form.brand.tagline, (v) => change({ ...form, brand: { ...form.brand, tagline: v } }), false, 'Tagline')}</label></div><label className="small">Logo URL (HTTPS){editorText(form.brand.logo_url, (v) => change({ ...form, brand: { ...form.brand, logo_url: v } }), false, 'Logo HTTPS link')}</label><div className="builder-row"><label className="small">Contact email{editorText(form.brand.contact_email, (v) => change({ ...form, brand: { ...form.brand, contact_email: v } }), false, 'Contact email')}</label><label className="small">Contact phone{editorText(form.brand.contact_phone, (v) => change({ ...form, brand: { ...form.brand, contact_phone: v } }), false, 'Contact phone')}</label></div><label className="small">Contact address{editorText(form.brand.contact_address, (v) => change({ ...form, brand: { ...form.brand, contact_address: v } }), true, 'Contact address')}</label><label className="small">City{editorText(form.brand.city, (v) => change({ ...form, brand: { ...form.brand, city: v } }), false, 'City')}</label></fieldset>
          <fieldset><legend><strong>Website template</strong></legend>
            <label className="small" htmlFor="website-template">Choose a layout
              <select id="website-template" className="builder-input" value={form.template_key || saved.template.key}
                onChange={(e) => {
                  const selected = templates.find((item) => item.key === e.target.value)
                  if (selected) change({ ...form, template_key: selected.key, template_version: selected.version, theme: copy(selected.defaults.theme) })
                }}>
                {templates.map((item) => <option key={item.key} value={item.key}>{item.name}</option>)}
              </select>
            </label>
            <p className="small">Changing the template updates its colour palette and layout style while keeping your text, contact details and section order.</p>
          </fieldset>
          <fieldset><legend><strong>Theme colours</strong></legend><div className="builder-row">{[['primary', 'Primary'], ['accent', 'Accent'], ['ink', 'Text'], ['muted', 'Secondary text'], ['surface', 'Cards'], ['surface_soft', 'Page background']].map(([key, name]) => <label key={key} className="small">{name}<input className="builder-input" type="color" aria-label={name} value={form.theme[key]} onChange={(e) => change({ ...form, theme: { ...form.theme, [key]: e.target.value } })} /><code>{form.theme[key]}</code></label>)}</div></fieldset>
          <SectionEditor content={form} change={change} />
          <fieldset><legend><strong>Navigation &amp; footer</strong></legend><label className="small">Header button label{editorText(form.nav.cta_label, (v) => change({ ...form, nav: { ...form.nav, cta_label: v } }), false, 'Header button label')}</label><label className="small">Header button link{editorText(form.nav.cta_href, (v) => change({ ...form, nav: { ...form.nav, cta_href: v } }), false, 'Header button link')}</label><label className="small">Footer about{editorText(form.footer.about, (v) => change({ ...form, footer: { ...form.footer, about: v } }), true, 'Footer about')}</label><label className="small">Footer tagline{editorText(form.footer.tagline, (v) => change({ ...form, footer: { ...form.footer, tagline: v } }), false, 'Footer tagline')}</label><label className="small">Copyright{editorText(form.footer.copyright, (v) => change({ ...form, footer: { ...form.footer, copyright: v } }), false, 'Footer copyright')}</label></fieldset>
          <button className="button primary" disabled={saving || conflict || !dirty}>{saving ? 'Saving draft…' : 'Save draft'}</button>
          <div className="actions"><button type="button" className="button" disabled={!saved.publication_enabled || publishing || dirty || saving || conflict || !!fieldErrors.length} onClick={() => updatePublication('publish')}>{website ? 'Publish saved draft' : 'Publish website'}</button>{website && <button type="button" className="button" disabled={publishing} onClick={() => updatePublication('unpublish')}>Unpublish website</button>}{publication?.public_url && <a className="button primary" href={publication.public_url} target="_blank" rel="noopener noreferrer">Open published website</a>}<Link className="button" to={`/app/${workspace}/draft?preview=1`}>Open full preview</Link></div>
          {dirty && <p className="small">Save your draft before publishing. The current published version stays live until you publish again.</p>}
        </form></section>
      <aside className="builder-preview" aria-label="Saved draft preview"><p className="preview-bar">Private preview · Saved draft v{saved.version} · {website ? 'Live website may differ until republished.' : 'Not published.'}</p><SiteView content={saved.content} preview /></aside>
    </div>}
  </Shell>
}

export function WorkspaceIndex() {
  const { account } = useAuth()
  if (!account.workspaces.length) return <Navigate to="/onboarding" replace />
  return <Navigate to={`/app/${account.workspaces[0].id}`} replace />
}
