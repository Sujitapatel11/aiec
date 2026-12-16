import React, { useCallback, useEffect, useState } from 'react'
import {
  getTenantDomains, registerTenantDomain, verifyTenantDomain,
  setPrimaryTenantDomain, getTenantWebsiteSettings, updateTenantWebsiteSettings,
} from '../api'

const EMPTY = {
  tagline: '', logo_url: '', primary_color: '#173B57', accent_color: '#D9A441',
  contact_email: '', contact_phone: '', city: '', is_published: false,
  content: { hero_title: '', hero_description: '', highlight_title: '', highlight_description: '', sections: [] },
}

export default function TenantSettings() {
  const [domains, setDomains] = useState([])
  const [website, setWebsite] = useState(EMPTY)
  const [domainInput, setDomainInput] = useState('')
  const [dnsRecord, setDnsRecord] = useState(null)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [notice, setNotice] = useState('')
  const [error, setError] = useState('')

  const load = useCallback(async () => {
    setLoading(true); setError('')
    try {
      const [domainResponse, websiteResponse] = await Promise.all([
        getTenantDomains(), getTenantWebsiteSettings(),
      ])
      setDomains(domainResponse.data || [])
      setWebsite({ ...EMPTY, ...websiteResponse.data, content: { ...EMPTY.content, ...(websiteResponse.data?.content || {}) } })
    } catch (e) {
      setError(e.response?.data?.error || 'Could not load tenant settings. Confirm your account has an active owner/admin membership.')
    } finally { setLoading(false) }
  }, [])

  useEffect(() => { load() }, [load])

  const registerDomain = async (e) => {
    e.preventDefault(); setError(''); setNotice(''); setDnsRecord(null)
    try {
      const response = await registerTenantDomain(domainInput.trim())
      setDnsRecord(response.data.dns_txt_record)
      setDomainInput('')
      setNotice('Domain registered. Add the DNS TXT record below, wait for propagation, then verify it.')
      await load()
    } catch (e) { setError(e.response?.data?.error || 'Could not register domain.') }
  }

  const verify = async (id) => {
    setError(''); setNotice('')
    try { await verifyTenantDomain(id); setNotice('Domain ownership verified.'); await load() }
    catch (e) { setError(e.response?.data?.error || 'DNS verification failed. Check the TXT record and retry.') }
  }

  const makePrimary = async (id) => {
    setError(''); setNotice('')
    try { await setPrimaryTenantDomain(id); setNotice('Primary domain updated.'); await load() }
    catch (e) { setError(e.response?.data?.error || 'Could not set primary domain.') }
  }

  const saveWebsite = async (e) => {
    e.preventDefault(); setSaving(true); setError(''); setNotice('')
    try {
      await updateTenantWebsiteSettings(website)
      setNotice('Website settings saved.')
      await load()
    } catch (e) { setError(e.response?.data?.error || 'Could not save website settings.') }
    finally { setSaving(false) }
  }

  const updateContent = (key, value) => setWebsite(current => ({
    ...current, content: { ...current.content, [key]: value },
  }))

  if (loading) return <div className="mx-auto max-w-5xl p-8 text-slate-500">Loading tenant settings…</div>

  return (
    <div className="min-h-screen bg-slate-50 px-4 py-8 sm:px-8">
      <div className="mx-auto max-w-5xl space-y-8">
        <header>
          <p className="text-sm font-semibold uppercase tracking-widest text-indigo-600">UrmiNexus</p>
          <h1 className="mt-2 text-3xl font-bold text-slate-900">Tenant settings</h1>
          <p className="mt-2 text-slate-600">Manage verified domains and your public consultancy website.</p>
        </header>
        {error && <div role="alert" className="rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">{error}</div>}
        {notice && <div role="status" className="rounded-xl border border-emerald-200 bg-emerald-50 p-4 text-sm text-emerald-800">{notice}</div>}

        <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
          <h2 className="text-xl font-bold text-slate-900">Custom domains</h2>
          <p className="mt-1 text-sm text-slate-600">Add a domain you control. Domain ownership must be verified before it can serve a published website.</p>
          <form onSubmit={registerDomain} className="mt-5 flex flex-col gap-3 sm:flex-row">
            <input required value={domainInput} onChange={e => setDomainInput(e.target.value)} placeholder="www.yourconsultancy.com" className="min-w-0 flex-1 rounded-xl border border-slate-300 px-4 py-3" />
            <button className="rounded-xl bg-slate-900 px-5 py-3 font-semibold text-white">Add domain</button>
          </form>
          {dnsRecord && <div className="mt-4 rounded-xl bg-amber-50 p-4 text-sm text-amber-950">
            <strong>DNS verification record</strong>
            <p className="mt-2">Type: TXT</p><p>Name: <code>{dnsRecord.name}</code></p><p>Value: <code className="break-all">{dnsRecord.value}</code></p>
          </div>}
          <div className="mt-5 divide-y divide-slate-100">
            {domains.length === 0 && <p className="py-4 text-sm text-slate-500">No domains registered yet.</p>}
            {domains.map(domain => <div key={domain.id} className="flex flex-col justify-between gap-3 py-4 sm:flex-row sm:items-center">
              <div><p className="font-semibold text-slate-900">{domain.domain}</p><p className="mt-1 text-xs text-slate-500">{domain.is_verified ? 'Verified' : 'Verification pending'}{domain.is_primary ? ' · Primary' : ''}</p></div>
              <div className="flex flex-wrap gap-2">
                {!domain.is_verified && <button onClick={() => verify(domain.id)} className="rounded-lg border border-slate-300 px-3 py-2 text-sm font-medium">Verify DNS</button>}
                {domain.is_verified && !domain.is_primary && <button onClick={() => makePrimary(domain.id)} className="rounded-lg bg-indigo-600 px-3 py-2 text-sm font-semibold text-white">Set primary</button>}
              </div>
            </div>)}
          </div>
        </section>

        <form onSubmit={saveWebsite} className="space-y-6 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
          <div><h2 className="text-xl font-bold text-slate-900">Public website</h2><p className="mt-1 text-sm text-slate-600">Changes are saved as tenant website content. Publishing requires a verified domain.</p></div>
          <div className="grid gap-4 sm:grid-cols-2">
            <label className="text-sm font-medium text-slate-700">Tagline<input value={website.tagline || ''} onChange={e => setWebsite({...website, tagline:e.target.value})} className="mt-1 w-full rounded-lg border border-slate-300 p-3" /></label>
            <label className="text-sm font-medium text-slate-700">Logo URL<input type="url" value={website.logo_url || ''} onChange={e => setWebsite({...website, logo_url:e.target.value})} className="mt-1 w-full rounded-lg border border-slate-300 p-3" /></label>
            <label className="text-sm font-medium text-slate-700">Contact email<input type="email" value={website.contact_email || ''} onChange={e => setWebsite({...website, contact_email:e.target.value})} className="mt-1 w-full rounded-lg border border-slate-300 p-3" /></label>
            <label className="text-sm font-medium text-slate-700">Contact phone<input value={website.contact_phone || ''} onChange={e => setWebsite({...website, contact_phone:e.target.value})} className="mt-1 w-full rounded-lg border border-slate-300 p-3" /></label>
            <label className="text-sm font-medium text-slate-700">City<input value={website.city || ''} onChange={e => setWebsite({...website, city:e.target.value})} className="mt-1 w-full rounded-lg border border-slate-300 p-3" /></label>
            <div className="flex gap-4">
              <label className="flex-1 text-sm font-medium text-slate-700">Primary color<input type="color" value={website.primary_color || EMPTY.primary_color} onChange={e => setWebsite({...website, primary_color:e.target.value})} className="mt-1 block h-11 w-full rounded-lg border border-slate-300 p-1" /></label>
              <label className="flex-1 text-sm font-medium text-slate-700">Accent color<input type="color" value={website.accent_color || EMPTY.accent_color} onChange={e => setWebsite({...website, accent_color:e.target.value})} className="mt-1 block h-11 w-full rounded-lg border border-slate-300 p-1" /></label>
            </div>
          </div>
          <div className="grid gap-4">
            <label className="text-sm font-medium text-slate-700">Hero title<input value={website.content.hero_title || ''} onChange={e => updateContent('hero_title',e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 p-3" /></label>
            <label className="text-sm font-medium text-slate-700">Hero description<textarea rows="3" value={website.content.hero_description || ''} onChange={e => updateContent('hero_description',e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 p-3" /></label>
            <label className="text-sm font-medium text-slate-700">Highlight title<input value={website.content.highlight_title || ''} onChange={e => updateContent('highlight_title',e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 p-3" /></label>
            <label className="text-sm font-medium text-slate-700">Highlight description<textarea rows="3" value={website.content.highlight_description || ''} onChange={e => updateContent('highlight_description',e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 p-3" /></label>
            <label className="text-sm font-medium text-slate-700">Website sections (JSON)<textarea rows="7" value={JSON.stringify(website.content.sections || [], null, 2)} onChange={e => { try { const sections = JSON.parse(e.target.value); if (Array.isArray(sections)) updateContent('sections', sections) } catch {} }} className="mt-1 w-full rounded-lg border border-slate-300 p-3 font-mono text-xs" /><span className="mt-1 text-xs text-slate-500">Each section: {"{ title, body }"}. Invalid JSON is ignored until corrected.</span></label>
          </div>
          <label className="flex items-center gap-3 text-sm font-semibold text-slate-800"><input type="checkbox" checked={Boolean(website.is_published)} onChange={e => setWebsite({...website,is_published:e.target.checked})} /> Publish website</label>
          <button disabled={saving} className="rounded-xl bg-indigo-600 px-6 py-3 font-semibold text-white disabled:opacity-50">{saving ? 'Saving…' : 'Save website settings'}</button>
        </form>
      </div>
    </div>
  )
}
