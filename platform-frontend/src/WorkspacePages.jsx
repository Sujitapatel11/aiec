import { useCallback, useEffect, useRef, useState } from 'react'
import { Link, Navigate, useNavigate, useParams } from 'react-router-dom'
import { api } from './api'
import { useAuth } from './auth'
import { Field, Notice, Shell } from './AuthPages'

export const zones = ['UTC', 'Asia/Kolkata', 'Asia/Kathmandu', 'Asia/Dhaka', 'Asia/Dubai', 'Asia/Singapore', 'Australia/Sydney', 'Europe/London', 'America/Toronto']

export function Onboarding() {
  const { account, refresh } = useAuth()
  const navigate = useNavigate()
  const [form, setForm] = useState({ name: '', slug: '', timezone: 'Asia/Kolkata' })
  const [availability, setAvailability] = useState({ slug: '', available: null, suggestions: [] })
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  // Reuse this key for retries until the details change or a workspace is committed.
  const intent = useRef(crypto.randomUUID())
  function update(field, value) { intent.current = crypto.randomUUID(); setForm((old) => ({ ...old, [field]: value })) }
  useEffect(() => {
    const slug = form.slug
    if (!/^[a-z0-9](?:[a-z0-9-]{1,46}[a-z0-9])$/.test(slug) || slug.includes('--')) { setAvailability({ slug, available: null, suggestions: [] }); return }
    const controller = new AbortController()
    const timer = setTimeout(async () => {
      const owned = account.workspaces.find((item) => item.slug === slug)
      if (owned) {
        setAvailability({ slug, available: true, suggestions: [] })
        return
      }
      try {
        // This public locator exposes only availability, never tenant data or IDs.
        const result = await api(`slug-availability?slug=${encodeURIComponent(slug)}`, { signal: controller.signal })
        setAvailability({ ...result, slug })
      } catch (failure) { if (failure.name !== 'AbortError') setAvailability({ slug, available: null, suggestions: [], error: true }) }
    }, 350)
    return () => { clearTimeout(timer); controller.abort() }
  }, [form.slug, account.workspaces])
  async function submit(event) {
    event.preventDefault()
    setError('')
    if (!form.name.trim() || form.name.trim().length < 2) { setError('Enter a workspace name of at least 2 characters.'); return }
    if (form.slug.includes('--') || !/^[a-z0-9](?:[a-z0-9-]{1,46}[a-z0-9])$/.test(form.slug)) { setError('Use 3–48 lowercase letters, digits and single hyphens for the address.'); return }
    setBusy(true)
    try {
      const result = await api('workspaces', { method: 'POST', body: { ...form, request_key: intent.current } })
      intent.current = crypto.randomUUID()
      await refresh()
      navigate(`/app/${result.workspace.id}/setup`, { replace: true })
    } catch (failure) {
      // An uncertain response may follow a committed workspace. Check membership before offering a retry.
      if (failure.status === 0 || failure.status >= 500) await refresh()
      setError(failure.message)
    } finally { setBusy(false) }
  }
  return <Shell><p className="eyebrow">Consultancy profile</p><h1>Create your workspace.</h1>
    <p className="lede">Your website, team and future enquiries will stay in this consultancy’s workspace. Creating it does not publish anything.</p>
    <p className="stepline">Account verified · Workspace profile · Website setup</p>
    {account.workspaces.length > 0 ? <Notice><strong>{account.workspaces[0].name}</strong> is ready. <Link to={`/app/${account.workspaces[0].id}/setup`}>Continue setup</Link> or <Link to={`/app/${account.workspaces[0].id}`}>open your workspace</Link>.</Notice> : <>
      {error && <Notice tone="danger">{error}</Notice>}
      <form onSubmit={submit} noValidate className="card stack">
        <Field id="name" label="Workspace name" autoComplete="organization" value={form.name} onChange={(e) => update('name', e.target.value)} />
        <Field id="slug" label="Website address" autoComplete="off" hint="Lowercase letters, digits and single hyphens." value={form.slug} onChange={(e) => update('slug', e.target.value.toLowerCase())} />
        <p className="small" aria-live="polite">Example: <code>https://{form.slug || 'your-consultancy'}.sites.urminexus.example</code>. This is a planned address, not a live website.</p>
        {availability.slug === form.slug && <div className="small">{availability.available === true ? 'Address available in this workspace.' : availability.available === false ? <>Address already taken. {availability.suggestions.length > 0 && <>Try {availability.suggestions.map((suggestion) => <button type="button" className="linkbutton" key={suggestion} onClick={() => update('slug', suggestion)}>{suggestion}</button>)}.</>}</> : availability.error ? 'Could not check availability. You can retry by continuing.' : 'Checking availability…'}</div>}
        <div className="field"><label htmlFor="timezone">Timezone</label><select id="timezone" value={form.timezone} onChange={(e) => update('timezone', e.target.value)}>{zones.map((zone) => <option key={zone}>{zone}</option>)}</select></div>
        <button className="button primary" disabled={busy || (availability.slug === form.slug && availability.available === false)}>{busy ? 'Creating workspace…' : 'Create workspace'}</button>
        <p className="small">If the connection is interrupted, retry with the same details or reload to check your workspace list.</p>
      </form>
    </>}
    <button className="button" onClick={async () => { await api('auth/sign-out', { method: 'POST' }); navigate('/sign-in', { replace: true }) }}>Sign out</button>
  </Shell>
}

export function Workspace({ setup = false, draft = false }) {
  const { account, refresh } = useAuth()
  const { workspace } = useParams()
  const navigate = useNavigate()
  const workspaceData = account.workspaces.find((item) => item.id === workspace)
  const [overview, setOverview] = useState(null)
  const [error, setError] = useState('')
  const [form, setForm] = useState({ version: 0, brand_name: '', headline: '', summary: '' })
  const [saving, setSaving] = useState(false)
  const [saveResult, setSaveResult] = useState('')
  const [conflict, setConflict] = useState(false)
  const update = (key, value) => { setSaveResult(''); setForm((old) => ({ ...old, [key]: value })) }
  const adopt = (site) => setForm({ version: site.version, brand_name: site.brand.name, headline: site.home.headline, summary: site.home.summary })
  const reload = useCallback(async () => {
    setError('')
    try {
      const data = await api(`workspaces/${workspace}`)
      setOverview(data)
      adopt(data.site)
      setConflict(false)
    } catch (failure) {
      if (failure.status === 403) await refresh()
      setError(failure.message)
    }
  }, [workspace, refresh])
  useEffect(() => { if (workspaceData) reload() }, [workspaceData, reload])
  async function save(event) {
    event.preventDefault()
    setSaving(true)
    setError('')
    setSaveResult('')
    try {
      const result = await api(`workspaces/${workspace}/site`, { method: 'PUT', body: form })
      adopt(result)
      setOverview((old) => ({ ...old, site: result }))
      setConflict(false)
      setSaveResult('Draft copy saved. Nothing has been published.')
    } catch (failure) {
      if (failure.status === 409) setConflict(true)
      setError(failure.message)
    } finally { setSaving(false) }
  }
  if (!workspaceData) return <Shell><p className="eyebrow">Workspace access</p><h1>This workspace is not available.</h1><p>It is not an active workspace for the signed-in account. No workspace data has been loaded.</p><Link to="/onboarding">Return to your workspaces</Link></Shell>
  if (!overview) return <Shell><h1>{workspaceData.name}</h1><p role="status">Loading your workspace…</p>{error && <><Notice tone="danger">{error}</Notice><button className="button" onClick={reload}>Retry</button></>}</Shell>
  const site = overview.site
  return <Shell wide><div className="context"><div><p className="eyebrow">Consultancy workspace · Owner</p><h1>{workspaceData.name}</h1><p className="small">Private draft · {workspaceData.timezone}</p></div><button className="button" onClick={async () => { await api('auth/sign-out', { method: 'POST' }); navigate('/sign-in', { replace: true }) }}>Sign out</button></div>
    <nav className="tabs" aria-label="Workspace sections">
      <Link to={`/app/${workspace}`} aria-current={!setup && !draft ? 'page' : undefined}>Home</Link>
      <Link to={`/app/${workspace}/setup`} aria-current={setup ? 'page' : undefined}>Website setup</Link>
      <Link to={`/app/${workspace}/draft`} aria-current={draft ? 'page' : undefined}>Starter draft</Link>
    </nav>
    <div className="workspace-grid">
      <div className="stack">
        {draft && <section className="card stack" aria-labelledby="draft-title"><h2 id="draft-title">Edit starter copy</h2>
          <Notice tone="warning">Only the copy below can be saved. Layout, templates, logos, favicons and colours are not implemented.</Notice>
          {saveResult && <Notice tone="success">{saveResult}</Notice>}
          {error && <Notice tone="danger">{error}</Notice>}
          {conflict && <button className="button" onClick={reload}>Load the latest saved draft</button>}
          <form className="stack" onSubmit={save}>
            <Field id="brand_name" label="Brand name" maxLength={120} value={form.brand_name} onChange={(e) => update('brand_name', e.target.value)} />
            <div className="field"><label htmlFor="headline">Home headline</label><textarea id="headline" rows="2" maxLength={160} value={form.headline} onChange={(e) => update('headline', e.target.value)} /></div>
            <div className="field"><label htmlFor="summary">Short introduction</label><textarea id="summary" rows="5" maxLength={800} value={form.summary} onChange={(e) => update('summary', e.target.value)} /></div>
            <button className="button primary" disabled={saving}>{saving ? 'Saving draft…' : 'Save draft'}</button>
          </form>
          <Link to={`/app/${workspace}/setup`}>Return to website setup</Link>
        </section>}
        {setup && <section className="card stack" aria-labelledby="setup-title"><h2 id="setup-title">Website setup</h2>
          <p>Your private workspace is saved. Continue through the steps that are available; unfinished setup can be resumed later.</p>
          <ol className="checklist">
            <li><span className="badge">Saved</span><div><strong>Workspace profile</strong><p>Your consultancy name, address and timezone are saved.</p></div></li>
            <li><span className="badge">Unavailable</span><div><strong>Choose a template</strong><p>No template library is implemented. No template has been selected.</p><button className="button" disabled aria-describedby="template-note">Choose a template</button><span id="template-note" className="small">Unavailable in this build.</span></div></li>
            <li><span className="badge">Optional</span><div><strong>Brand and content</strong><p>{site.setup.brand ? 'Starter copy has been saved.' : 'Starter copy has not been edited yet.'} Logo, favicon and colour settings are not available.</p><Link to={`/app/${workspace}/draft`}>Edit starter copy</Link></div></li>
            <li><span className="badge">Not published</span><div><strong>Preview and publish</strong><p>No private preview renderer, publication system or domain integration is implemented. No public address exists for this draft.</p><button className="button" disabled aria-describedby="publish-note">Publish website</button><span id="publish-note" className="small">Unavailable in this build.</span></div></li>
          </ol>
          <Link className="button primary" to={`/app/${workspace}`}>Go to workspace</Link>
        </section>}
        {!setup && !draft && <>
          <Notice tone="warning"><strong>Not published.</strong> Your website remains a private draft. <Link to={`/app/${workspace}/setup`}>Review website setup</Link>.</Notice>
          <section className="card"><h2>Workspace home</h2><p>This is your private operations home. Website setup can be finished in any order, and you can return to the starter draft at any time.</p><Link to={`/app/${workspace}/setup`}>Continue website setup</Link></section>
          <section className="card"><h2>Operations</h2><p>Lead, enquiry and follow-up management are not implemented in this platform foundation. There are no CRM records to show.</p><span className="badge">Unavailable</span></section>
        </>}
      </div>
      <aside className="card site-summary" aria-labelledby="draft-summary-title"><p className="eyebrow">Private starter draft</p><h2 id="draft-summary-title">{site.brand.name}</h2>
        {site.home.headline ? <><h3>{site.home.headline}</h3><p>{site.home.summary || 'No introduction saved yet.'}</p></> : <p>No headline or introduction saved yet. Use the starter draft to add copy.</p>}
        <p className="small">This is a draft summary, not a published website or preview.</p>
      </aside>
    </div>
  </Shell>
}

export function WorkspaceIndex() {
  const { account } = useAuth()
  if (!account.workspaces.length) return <Navigate to="/onboarding" replace />
  return <Navigate to={`/app/${account.workspaces[0].id}`} replace />
}
