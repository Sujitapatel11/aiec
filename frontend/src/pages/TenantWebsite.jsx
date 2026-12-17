import React, { useEffect, useState } from 'react'

const API_BASE = (import.meta.env.VITE_API_URL || 'https://aiec-1.onrender.com/api').replace(/\/$/, '')

function TenantWebsite() {
  const [state, setState] = useState({ loading: true, site: null, error: false })

  useEffect(() => {
    let active = true
    fetch(`${API_BASE}/public/consultancy-website/`, {
      headers: { Accept: 'application/json' },
      credentials: 'omit',
    })
      .then(async (response) => {
        if (!response.ok) throw new Error('No tenant website')
        return response.json()
      })
      .then((site) => { if (active) setState({ loading: false, site, error: false }) })
      .catch(() => { if (active) setState({ loading: false, site: null, error: true }) })
    return () => { active = false }
  }, [])

  if (state.loading) return <div className="min-h-screen grid place-items-center text-slate-500">Loading consultancy website…</div>
  if (!state.site) return (
    <main className="min-h-screen grid place-items-center bg-slate-50 px-6">
      <section className="max-w-lg rounded-2xl border border-slate-200 bg-white p-8 text-center shadow-sm">
        <h1 className="text-2xl font-bold text-slate-900">{state.error ? 'Website unavailable' : 'Website not found'}</h1>
        <p className="mt-3 leading-7 text-slate-600">
          {state.error
            ? 'We could not load this consultancy website. Check the domain configuration or try again later.'
            : 'This consultancy has not published its website yet.'}
        </p>
      </section>
    </main>
  )

  const { consultancy, website } = state.site
  const content = website.content && typeof website.content === 'object' ? website.content : {}
  const sections = Array.isArray(content.sections) ? content.sections : []
  const primary = website.primary_color || '#173B57'
  const accent = website.accent_color || '#D9A441'

  return (
    <div className="min-h-screen bg-white text-slate-800" style={{ '--tenant-primary': primary, '--tenant-accent': accent }}>
      <header className="border-b border-slate-100 bg-white">
        <div className="mx-auto flex max-w-6xl items-center justify-between gap-5 px-6 py-5">
          <a href="/" className="flex items-center gap-3 font-bold text-xl" style={{ color: primary }}>
            {website.logo_url ? <img src={website.logo_url} alt="" className="h-11 w-11 rounded-lg object-contain" /> : null}
            <span>{consultancy.name}</span>
          </a>
          <a href={website.contact_email ? `mailto:${website.contact_email}` : '#contact'} className="rounded-full px-5 py-3 text-sm font-semibold text-white" style={{ background: primary }}>Contact us</a>
        </div>
      </header>
      <main>
        <section className="mx-auto grid max-w-6xl gap-10 px-6 py-24 md:grid-cols-2 md:items-center">
          <div>
            <p className="mb-4 text-sm font-bold uppercase tracking-[.2em]" style={{ color: accent }}>{website.city || 'Your education journey'}</p>
            <h1 className="text-4xl font-extrabold leading-tight tracking-tight md:text-6xl">{content.hero_title || `Your future starts with ${consultancy.name}`}</h1>
            <p className="mt-6 max-w-xl text-lg leading-8 text-slate-600">{website.tagline || content.hero_description || 'Guidance and support for your next step in education.'}</p>
            <a href={website.contact_email ? `mailto:${website.contact_email}` : '#contact'} className="mt-8 inline-flex rounded-full px-7 py-4 font-semibold text-white" style={{ background: primary }}>Talk to our team</a>
          </div>
          <div className="rounded-[2rem] p-10" style={{ background: `${primary}0D` }}>
            <div className="rounded-2xl bg-white p-8 shadow-sm">
              <div className="mb-5 h-1.5 w-16 rounded-full" style={{ background: accent }} />
              <h2 className="text-2xl font-bold">{content.highlight_title || 'Personal guidance. Clear next steps.'}</h2>
              <p className="mt-3 leading-7 text-slate-600">{content.highlight_description || 'Connect with our team to understand your options and plan your application journey.'}</p>
            </div>
          </div>
        </section>
        {sections.filter((item) => item && typeof item === 'object').map((section, index) => (
          <section key={section.id || index} className="border-t border-slate-100">
            <div className="mx-auto max-w-6xl px-6 py-16">
              <h2 className="text-3xl font-bold" style={{ color: primary }}>{String(section.title || '')}</h2>
              <p className="mt-4 max-w-3xl whitespace-pre-wrap leading-8 text-slate-600">{String(section.body || '')}</p>
            </div>
          </section>
        ))}
        <section id="contact" className="text-white" style={{ background: primary }}>
          <div className="mx-auto max-w-6xl px-6 py-16">
            <h2 className="text-3xl font-bold">Let’s plan your next step.</h2>
            <p className="mt-4 text-white/80">{website.city || consultancy.name}</p>
            <div className="mt-6 flex flex-wrap gap-5 text-sm">
              {website.contact_email ? <a href={`mailto:${website.contact_email}`} className="underline">{website.contact_email}</a> : null}
              {website.contact_phone ? <a href={`tel:${website.contact_phone}`} className="underline">{website.contact_phone}</a> : null}
            </div>
          </div>
        </section>
      </main>
      <footer className="px-6 py-6 text-center text-sm text-slate-500">© {new Date().getFullYear()} {consultancy.name}</footer>
    </div>
  )
}

export default TenantWebsite
