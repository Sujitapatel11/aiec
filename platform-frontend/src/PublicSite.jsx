import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { api } from './api'

// URLs are validated again by the API before publication; only HTTPS assets are accepted here.
function LinkTo({ href, children }) {
  if (href.startsWith('#')) return <a className="button primary" href={href}>{children}</a>
  return <a className="button primary" href={href} rel="noopener noreferrer">{children}</a>
}
function Title({ text, highlight }) {
  const index = highlight ? text.indexOf(highlight) : -1
  if (index < 0) return text
  return <>{text.slice(0, index)}<span className="public-highlight">{highlight}</span>{text.slice(index + highlight.length)}</>
}

/** Renders only validated public data from one immutable snapshot. No HTML interpretation. */
export function PublicSite() {
  const { slug } = useParams()
  const [data, setData] = useState(null)
  const [unavailable, setUnavailable] = useState(false)
  useEffect(() => {
    let active = true
    setData(null)
    setUnavailable(false)
    api(`public/sites/${encodeURIComponent(slug)}`).then((row) => { if (active) setData(row) }).catch(() => { if (active) setUnavailable(true) })
    return () => { active = false }
  }, [slug])
  if (unavailable) return <main className="shell narrow public-site"><title>Website unavailable · UrmiNexus</title><h1>This website is not available.</h1><p>The website may still be a draft or unpublished.</p><Link to="/">UrmiNexus platform</Link></main>
  if (!data) return <main className="shell narrow public-site"><p role="status">Loading website…</p></main>
  const { content: c } = data
  const sectionLabels = { hero: 'Introduction', about: 'About', process: 'Our process', countries: 'Destinations', services: 'Services', assessment: 'Assessment', testimonials: 'Testimonials', contact: 'Contact' }
  const details = [
    c.brand.contact_email && ['Email', c.brand.contact_email, `mailto:${c.brand.contact_email}`],
    c.brand.contact_phone && ['Telephone', c.brand.contact_phone, `tel:${c.brand.contact_phone.replace(/[^+0-9]/g, '')}`],
    c.brand.contact_address && ['Address', c.brand.contact_address],
    c.brand.city && ['Location', c.brand.city],
  ].filter(Boolean)
  const heading = (p, x) => <><p className="eyebrow">{c[p].eyebrow}</p><h2>{c[p].title}</h2>{c[p].subtitle && <p>{c[p].subtitle}</p>}</>
  return <div className="public-site" style={{ '--tenant-primary': c.theme.primary, '--tenant-accent': c.theme.accent, '--tenant-ink': c.theme.ink, '--tenant-muted': c.theme.muted, '--tenant-surface': c.theme.surface, '--tenant-soft': c.theme.surface_soft }}>
    <title>{c.brand.name} · Consultancy website</title>
    <a className="skip-link" href="#site-content">Skip to website content</a>
    <header className="tenant-header"><a href="#site-content" className="tenant-brand">{c.brand.logo_url && <img src={c.brand.logo_url} alt={`${c.brand.name} logo`} width="44" height="44" />}<span>{c.brand.name}</span></a><span className="small">{c.brand.tagline}</span><button type="button" className="button primary" onClick={() => document.getElementById('contact')?.scrollIntoView()}>{c.nav.cta_label}</button></header>
    <main id="site-content">
      <div className="shell tenant-wrap">
        {c.section_order.map((name) => {
          if (name === 'hero') return <section key={name} className="tenant-hero" aria-label={sectionLabels[name]}><div><p className="eyebrow">{c.hero.badge}</p><h1><Title text={c.hero.title} highlight={c.hero.highlight} /></h1><p className="lede">{c.hero.subtitle}</p><div className="actions"><LinkTo href={c.hero.primary_cta_href}>{c.hero.primary_cta}</LinkTo>{c.hero.secondary_cta && <LinkTo href={c.hero.secondary_cta_href}>{c.hero.secondary_cta}</LinkTo>}</div></div>{c.hero.image && <img className="tenant-photo" src={c.hero.image} alt="" width="800" height="500" loading="eager" decoding="async" />}<div className="tenant-card-grid">{c.hero.stats.map((s, i) => <div className="tenant-stat" key={i}><strong>{s.value}</strong><span>{s.label}</span></div>)}</div></section>
          if (name === 'about') return <section key={name} className="tenant-section" aria-labelledby="tenant-about">{heading(name, c[name])}<h3 id="tenant-about" className="sr-only-heading">{c.about.title}</h3><p>{c.about.body}</p><p>{c.about.body_secondary}</p><ul className="tenant-checklist">{c.about.highlights.map((v, i) => <li key={i}>{v}</li>)}</ul></section>
          if (name === 'process') return <section key={name} className="tenant-section" aria-label={sectionLabels[name]}>{heading(name, c[name])}<ol className="tenant-card-grid">{c.process.steps.map((v, i) => <li className="tenant-mini" key={i}><span className="small">{v.step}</span><h3>{v.title}</h3><p>{v.description}</p></li>)}</ol></section>
          if (name === 'countries') return <section key={name} className="tenant-section" aria-label={sectionLabels[name]}>{heading(name, c[name])}<div className="tenant-card-grid">{c.countries.items.map((v, i) => <article className="tenant-mini" key={i}><h3>{v.name}</h3><p>{v.summary}</p></article>)}</div></section>
          if (name === 'services') return <section key={name} className="tenant-section" aria-label={sectionLabels[name]}>{heading(name, c[name])}<div className="tenant-card-grid">{c.services.items.map((v, i) => <article className="tenant-mini" key={i}><h3>{v.title}</h3><p>{v.description}</p></article>)}</div></section>
          if (name === 'assessment') return <section key={name} className="tenant-section tenant-cta" aria-label={sectionLabels[name]}>{heading(name, c[name])}<p>{c.assessment.body}</p><ul className="tenant-checklist">{c.assessment.points.map((v, i) => <li key={i}>{v}</li>)}</ul>{c.assessment.cta_label && c.assessment.cta_href && <LinkTo href={c.assessment.cta_href}>{c.assessment.cta_label}</LinkTo>}</section>
          if (name === 'testimonials') return <section key={name} className="tenant-section" aria-label={sectionLabels[name]}>{heading(name, c[name])}<div className="tenant-card-grid">{c.testimonials.items.map((v, i) => <figure className="tenant-mini" key={i}><blockquote>“{v.quote}”</blockquote><figcaption><strong>{v.name}</strong><span>{v.role}</span></figcaption></figure>)}</div></section>
          if (name === 'contact') return <section id="contact" key={name} className="tenant-section tenant-contact" aria-label={sectionLabels[name]}>{heading(name, c[name])}<p>{c.contact.body}</p>{details.length > 0 && <dl className="tenant-details">{details.map(([label, value, href]) => <div key={label}><dt>{label}</dt><dd>{href ? <a href={href}>{value}</a> : value}</dd></div>)}</dl>}{c.contact.cta_label && (c.contact.cta_href ? <LinkTo href={c.contact.cta_href}>{c.contact.cta_label}</LinkTo> : <p className="small">Add a contact link in the website builder to enable this action.</p>)}</section>
          return null
        })}
      </div>
    </main>
    <footer className="tenant-footer"><div className="shell tenant-wrap"><strong>{c.brand.name}</strong>{c.footer.about && <p>{c.footer.about}</p>}{c.footer.tagline && <p>{c.footer.tagline}</p>}<p className="small">{c.footer.copyright}</p><p className="tenant-powered">Published with <Link to="/">UrmiNexus</Link></p></div></footer>
  </div>
}
