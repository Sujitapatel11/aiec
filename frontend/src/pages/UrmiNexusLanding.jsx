import React, { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  ArrowRight, ArrowUpRight, BookOpenCheck, Building2, Check, ChevronDown,
  ClipboardCheck, FileCheck2, Globe2, GraduationCap, Layers3, Menu, MessageSquare,
  Network, ShieldCheck, Users, Workflow, X, Zap
} from 'lucide-react'

const features = [
  { icon: Users, title: 'Enquiry pipeline', text: 'Keep incoming enquiries, ownership, follow-ups and next actions visible to the team.' },
  { icon: GraduationCap, title: 'Student records', text: 'Bring student profiles and counselling context into one organised workspace.' },
  { icon: BookOpenCheck, title: 'Applications', text: 'Follow university choices, application stages, offers and important deadlines.' },
  { icon: FileCheck2, title: 'Document tracking', text: 'See which documents are requested, received, reviewed or still outstanding.' },
  { icon: Globe2, title: 'Visa journey', text: 'Coordinate visa milestones and pre-departure tasks alongside each student case.' },
  { icon: Workflow, title: 'Team workflows', text: 'Make hand-offs and responsibilities easier to follow across your consultancy.' },
]
const steps = [
  ['01', 'Set up your workspace', 'Shape your consultancy workspace around your team and the way you operate.'],
  ['02', 'Bring cases together', 'Organise enquiries, student records, applications and document progress.'],
  ['03', 'Keep the next step clear', 'Give your team a shared view of ownership, follow-ups and outstanding work.'],
]
const audiences = [
  { icon: Building2, title: 'Owners & managers', text: 'Understand the pipeline and get a clearer view of day-to-day operations.' },
  { icon: MessageSquare, title: 'Counsellors', text: 'Keep student context and follow-ups together instead of searching across tools.' },
  { icon: ClipboardCheck, title: 'Operations teams', text: 'Coordinate documentation, deadlines and hand-offs with less manual chasing.' },
]
const faqs = [
  ['Who is UrmiNexus for?', 'UrmiNexus is being designed for education and study-abroad consultancies that manage enquiries, student journeys and application workflows.'],
  ['Is it available to everyone?', 'The product is being prepared for a controlled early-access rollout. Availability and onboarding will be confirmed with interested consultancies.'],
  ['Can each consultancy have its own workspace?', 'The platform is being built around consultancy workspaces. Tenant onboarding, domain configuration and isolation are being validated before wider release.'],
  ['How much does it cost?', 'Free, Starter NPR 500/month, Growth NPR 750/month and Pro NPR 1,100/month. Payment processing fees, where applicable, are separate.'],
  ['Can I migrate existing student data?', 'Migration requirements will be assessed during onboarding. Do not send student documents or sensitive records through this marketing page.'],
]

function Brand({ light = false }) {
  return <Link to="/urminexus" aria-label="UrmiNexus home" className={`inline-flex items-center gap-2.5 font-semibold tracking-tight ${light ? 'text-white' : 'text-slate-950'}`}>
    <span className="grid h-10 w-10 place-items-center rounded-xl bg-gradient-to-br from-cyan-400 to-blue-600 text-white shadow-lg shadow-blue-500/20"><Network size={20} /></span>
    <span className="text-xl">Urmi<span className={light ? 'text-cyan-300' : 'text-blue-600'}>Nexus</span></span>
  </Link>
}
function Eyebrow({ children }) {
  return <div className="mb-5 inline-flex items-center gap-2 rounded-full border border-blue-200 bg-blue-50 px-3.5 py-2 text-[11px] font-bold uppercase tracking-[.16em] text-blue-700">{children}</div>
}
function ProductPreview() {
  const rows = [['New enquiries', 'Follow-up due', 'bg-cyan-400'], ['Student profile', 'Documents pending', 'bg-blue-500'], ['Application', 'Offer received', 'bg-violet-500'], ['Visa journey', 'Next step assigned', 'bg-emerald-500']]
  return <div className="relative mx-auto w-full max-w-[650px]">
    <div className="absolute -inset-6 rounded-[2rem] bg-gradient-to-br from-cyan-300/30 via-blue-400/20 to-violet-400/30 blur-3xl" />
    <div className="relative overflow-hidden rounded-[1.5rem] border border-white/15 bg-white shadow-[0_35px_110px_-35px_rgba(0,0,0,.65)]">
      <div className="flex items-center justify-between border-b border-slate-100 bg-slate-50 px-4 py-3 sm:px-5">
        <div className="flex gap-1.5"><i className="h-2.5 w-2.5 rounded-full bg-rose-400"/><i className="h-2.5 w-2.5 rounded-full bg-amber-400"/><i className="h-2.5 w-2.5 rounded-full bg-emerald-400"/></div>
        <span className="text-[10px] font-bold tracking-[.16em] text-slate-400">URMINEXUS · CONCEPT PREVIEW</span>
        <Layers3 size={15} className="text-blue-500"/>
      </div>
      <div className="grid grid-cols-[105px_1fr] sm:grid-cols-[155px_1fr]">
        <aside className="bg-[#08172d] p-3 text-white sm:p-4">
          <div className="mb-7 flex items-center gap-2 text-[10px] font-bold sm:text-xs"><span className="grid h-7 w-7 place-items-center rounded-lg bg-blue-500"><Network size={14}/></span><span className="hidden sm:inline">Workspace</span></div>
          {['Overview','Enquiries','Students','Applications','Documents','Team'].map((label,i)=><div key={label} className={`mb-1 rounded-lg px-2 py-2 text-[9px] sm:text-[11px] ${i===0?'bg-white/10 text-white':'text-slate-400'}`}>{label}</div>)}
          <div className="mt-8 rounded-lg border border-white/10 bg-white/5 p-2 text-[9px] text-slate-400 sm:text-[10px]">Workspace preview</div>
        </aside>
        <div className="bg-[#f6f8fc] p-3 sm:p-6">
          <p className="text-[10px] text-slate-400">CONSULTANCY OVERVIEW</p>
          <h3 className="mt-1 text-base font-bold text-slate-900 sm:text-xl">Your work, connected.</h3>
          <p className="mt-1 text-[10px] leading-5 text-slate-500 sm:text-xs">A concept view of how a team's active cases can be organised.</p>
          <div className="my-4 grid grid-cols-2 gap-2 sm:grid-cols-4">{['Enquiries','Students','Applications','Tasks'].map(label=><div key={label} className="rounded-lg border border-slate-200 bg-white p-2.5"><div className="text-[9px] text-slate-400">{label}</div><div className="mt-2 h-2 w-2/3 rounded bg-slate-200"/><div className="mt-1 h-1.5 w-1/2 rounded bg-slate-100"/></div>)}</div>
          <div className="rounded-xl border border-slate-200 bg-white p-3 sm:p-4"><div className="mb-3 flex items-center justify-between"><b className="text-[11px] text-slate-800 sm:text-xs">Recent case activity</b><span className="text-[9px] text-slate-400">Illustrative only</span></div>
            {rows.map(([name,status,color])=><div key={name} className="flex items-center gap-2 border-t border-slate-100 py-2.5"><span className={`h-2 w-2 rounded-full ${color}`}/><span className="flex-1 text-[9px] text-slate-600 sm:text-[11px]">{name}</span><span className="text-right text-[8px] text-slate-400 sm:text-[10px]">{status}</span></div>)}
          </div>
          <p className="mt-3 text-center text-[9px] text-slate-400">Illustrative product concept · no live customer data</p>
        </div>
      </div>
    </div>
  </div>
}

export default function UrmiNexusLanding() {
  useEffect(() => {
    const originalTitle = document.title
    const description = document.querySelector('meta[name="description"]')
    const originalDescription = description?.content
    const canonical = document.querySelector('link[rel="canonical"]')
    const originalCanonical = canonical?.href
    const favicon = document.querySelector('link[rel="icon"]')
    const originalFavicon = favicon?.href
    const setMeta = (selector, attribute, value, createTag, createAttribute) => {
      let node = document.querySelector(selector)
      if (!node && createTag) {
        node = document.createElement(createTag)
        node.setAttribute(createAttribute, selector.includes('property=') ? selector.match(/property="([^"]+)"/)?.[1] : selector.match(/name="([^"]+)"/)?.[1])
        document.head.appendChild(node)
      }
      if (node) node.setAttribute(attribute, value)
    }
    const title = 'UrmiNexus — Education Consultancy Operations, Connected'
    const summary = 'Bring enquiries, student records, applications, documents and team follow-ups into one connected workspace for education consultancies.'
    document.title = title
    if (description) description.content = summary
    setMeta('meta[property="og:title"]', 'content', title, 'meta', 'property')
    setMeta('meta[property="og:description"]', 'content', summary, 'meta', 'property')
    setMeta('meta[property="og:type"]', 'content', 'website', 'meta', 'property')
    setMeta('meta[name="twitter:card"]', 'content', 'summary', 'meta', 'name')
    setMeta('meta[name="twitter:title"]', 'content', title, 'meta', 'name')
    setMeta('meta[name="twitter:description"]', 'content', summary, 'meta', 'name')
    if (favicon) favicon.href = '/urminexus-icon.svg'
    if (canonical) canonical.href = 'https://urminexus-platform-rh1q7wnky-sujitapatel787-6509s-projects.vercel.app/'
    else {
      const link = document.createElement('link')
      link.rel = 'canonical'
      link.href = 'https://urminexus-platform-rh1q7wnky-sujitapatel787-6509s-projects.vercel.app/'
      document.head.appendChild(link)
    }
    return () => {
      document.title = originalTitle
      if (description && originalDescription !== undefined) description.content = originalDescription
      if (canonical && originalCanonical) canonical.href = originalCanonical
      if (favicon && originalFavicon) favicon.href = originalFavicon
    }
  }, [])
  const [menuOpen, setMenuOpen] = useState(false)
  const [openFaq, setOpenFaq] = useState(0)
  const [form, setForm] = useState({ name: '', consultancy: '', email: '', role: '', country: '', message: '', consent: false, website: '' })
  const [formState, setFormState] = useState({ status: 'idle', message: '' })
  const [submitting, setSubmitting] = useState(false)
  const updateForm = (event) => setForm(current => ({ ...current, [event.target.name]: event.target.type === 'checkbox' ? event.target.checked : event.target.value }))
  const submitEarlyAccess = async (event) => {
    event.preventDefault()
    if (submitting) return
    setSubmitting(true)
    setFormState({ status: 'idle', message: '' })
    try {
      const apiBase = (import.meta.env.VITE_API_URL || 'https://aiec-1.onrender.com/api').replace(/\/$/, '')
      const response = await fetch(`${apiBase}/public/urminexus/early-access/`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, credentials: 'omit',
        body: JSON.stringify(form),
      })
      const payload = await response.json().catch(() => ({}))
      if (!response.ok) throw new Error(response.status === 429 ? 'Too many attempts. Please try again later.' : payload.error || 'We could not submit your request. Please try again.')
      setFormState({ status: 'success', message: 'Thanks — your early-access interest has been received.' })
      setForm({ name: '', consultancy: '', email: '', role: '', country: '', message: '', consent: false, website: '' })
    } catch (error) {
      setFormState({ status: 'error', message: error.message || 'Network error. Please try again.' })
    } finally { setSubmitting(false) }
  }
  const nav = [['Platform','#platform'],['How it works','#how-it-works'],['Who it’s for','#who-its-for'],['Pricing','#pricing'],['FAQ','#faq']]
  const closeMenu = () => setMenuOpen(false)
  return <div className="min-h-screen overflow-hidden bg-white text-slate-900">
    <a href="#main-content" className="sr-only focus:not-sr-only focus:fixed focus:left-4 focus:top-4 focus:z-50 focus:rounded-lg focus:bg-white focus:p-3 focus:text-slate-900">Skip to content</a>
    <header className="sticky top-0 z-40 border-b border-slate-200/80 bg-white/90 backdrop-blur-xl">
      <div className="mx-auto flex h-[72px] max-w-7xl items-center justify-between px-5 sm:px-8">
        <Brand/>
        <nav aria-label="Main navigation" className="hidden items-center gap-8 text-sm font-medium text-slate-600 md:flex">{nav.map(([label,href])=><a key={href} href={href} className="transition hover:text-blue-700">{label}</a>)}</nav>
        <div className="flex items-center gap-2">
          <Link to="/signup" className="rounded-full bg-blue-600 px-4 py-2 text-sm font-bold text-white hover:bg-blue-700">Create workspace</Link><Link to="/login" className="hidden rounded-xl px-3 py-2.5 text-sm font-semibold text-slate-700 transition hover:bg-slate-100 sm:inline-flex">Workspace login</Link>
          <a href="#early-access" className="hidden items-center gap-2 rounded-xl bg-slate-950 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-blue-700 sm:inline-flex">Request early access <ArrowUpRight size={15}/></a>
          <button type="button" aria-label={menuOpen?'Close navigation':'Open navigation'} aria-expanded={menuOpen} onClick={()=>setMenuOpen(v=>!v)} className="grid h-10 w-10 place-items-center rounded-lg border border-slate-200 text-slate-700 md:hidden">{menuOpen?<X size={19}/>:<Menu size={19}/>}</button>
        </div>
      </div>
      {menuOpen && <nav aria-label="Mobile navigation" className="border-t border-slate-100 bg-white px-5 py-4 shadow-lg md:hidden">{nav.map(([label,href])=><a key={href} href={href} onClick={closeMenu} className="block rounded-lg px-3 py-3 text-sm font-semibold text-slate-700 hover:bg-slate-50">{label}</a>)}<Link to="/login" onClick={closeMenu} className="mt-2 block rounded-xl border border-slate-200 px-4 py-3 text-center text-sm font-bold text-slate-800">Workspace login</Link><a href="#early-access" onClick={closeMenu} className="mt-2 block rounded-xl bg-slate-950 px-4 py-3 text-center text-sm font-bold text-white">Request early access</a></nav>}
    </header>
    <main id="main-content">
      <section className="relative isolate overflow-hidden bg-[#071326] text-white">
        <div className="absolute inset-0 -z-10 opacity-70" style={{backgroundImage:'radial-gradient(circle at 78% 20%, rgba(20,160,220,.28), transparent 34%), radial-gradient(circle at 12% 85%, rgba(64,90,220,.22), transparent 38%)'}}/>
        <div className="absolute -right-40 -top-48 -z-10 h-[36rem] w-[36rem] rounded-full border border-cyan-200/10"/>
        <div className="mx-auto grid max-w-7xl items-center gap-14 px-5 py-20 sm:px-8 lg:grid-cols-[.92fr_1.08fr] lg:gap-10 lg:py-28">
          <div>
            <div className="mb-7 inline-flex items-center gap-2 rounded-full border border-cyan-200/20 bg-cyan-200/10 px-4 py-2 text-xs font-semibold text-cyan-100"><Zap size={14}/> Consultancy operations, connected</div>
            <h1 className="max-w-2xl text-[2.55rem] font-bold leading-[1.08] tracking-[-.045em] sm:text-5xl lg:text-[3.85rem]">A clearer way to run your <span className="bg-gradient-to-r from-cyan-300 via-sky-300 to-blue-400 bg-clip-text text-transparent">education consultancy.</span></h1>
            <p className="mt-7 max-w-xl text-base leading-8 text-slate-300 sm:text-lg">Bring enquiries, student records, applications, documents and team follow-ups into one connected operational workspace.</p>
            <div className="mt-9 flex flex-col gap-3 sm:flex-row"><a href="#early-access" className="inline-flex items-center justify-center gap-2 rounded-xl bg-cyan-400 px-6 py-4 font-bold text-slate-950 shadow-xl shadow-cyan-500/20 transition hover:-translate-y-0.5 hover:bg-cyan-300">Explore early access <ArrowRight size={18}/></a><a href="#platform" className="inline-flex items-center justify-center gap-2 rounded-xl border border-white/20 px-6 py-4 font-semibold text-white transition hover:bg-white/10">Explore the platform</a></div>
            <div className="mt-9 flex flex-wrap gap-x-6 gap-y-3 text-xs text-slate-400"><span className="inline-flex items-center gap-2"><Check size={14} className="text-cyan-300"/> Built around consultancy workflows</span><span className="inline-flex items-center gap-2"><Check size={14} className="text-cyan-300"/> One view of case progress</span></div>
          </div>
          <ProductPreview/>
        </div>
      </section>
      <section className="border-b border-slate-100 bg-white py-6"><div className="mx-auto flex max-w-7xl flex-wrap items-center justify-center gap-x-10 gap-y-3 px-5 text-center text-[11px] font-bold uppercase tracking-[.14em] text-slate-400 sm:justify-between sm:px-8"><span>Enquiry to enrolment</span><span>Student case visibility</span><span>Team coordination</span><span>Consultancy-first workflows</span></div></section>
      <section id="platform" className="scroll-mt-24 px-5 py-20 sm:px-8 sm:py-24"><div className="mx-auto max-w-7xl"><div className="mx-auto mb-14 max-w-2xl text-center"><Eyebrow><Layers3 size={13}/> The platform</Eyebrow><h2 className="text-3xl font-bold tracking-tight sm:text-5xl">The moving parts of your consultancy, <span className="text-blue-600">in one place.</span></h2><p className="mt-5 leading-7 text-slate-600">A connected workspace for the operational work that happens around every student journey.</p></div><div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">{features.map(({icon:Icon,title,text},i)=><article key={title} className="group rounded-2xl border border-slate-200 bg-white p-7 transition duration-300 hover:-translate-y-1 hover:border-blue-200 hover:shadow-xl hover:shadow-blue-950/5"><div className="mb-6 grid h-12 w-12 place-items-center rounded-2xl bg-blue-50 text-blue-700 transition group-hover:bg-blue-600 group-hover:text-white"><Icon size={22}/></div><div className="mb-2 text-xs font-bold tracking-widest text-blue-600">0{i+1}</div><h3 className="text-lg font-bold">{title}</h3><p className="mt-3 text-sm leading-7 text-slate-600">{text}</p></article>)}</div></div></section>
      <section id="how-it-works" className="scroll-mt-24 bg-slate-50 px-5 py-20 sm:px-8 sm:py-24"><div className="mx-auto grid max-w-7xl items-center gap-12 lg:grid-cols-[.85fr_1.15fr]"><div><Eyebrow><Workflow size={13}/> How it works</Eyebrow><h2 className="text-3xl font-bold tracking-tight sm:text-5xl">From first enquiry to <span className="text-blue-600">the next clear step.</span></h2><p className="mt-5 leading-7 text-slate-600">Keep the context of each case together as it moves through your consultancy. The goal: fewer dropped hand-offs and less manual status chasing.</p></div><div className="space-y-4">{steps.map(([number,title,desc])=><div key={number} className="flex gap-5 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm"><div className="grid h-12 w-12 shrink-0 place-items-center rounded-xl bg-slate-950 text-sm font-bold text-cyan-300">{number}</div><div><h3 className="font-bold">{title}</h3><p className="mt-2 text-sm leading-6 text-slate-600">{desc}</p></div></div>)}</div></div></section>
      <section id="who-its-for" className="scroll-mt-24 px-5 py-20 sm:px-8 sm:py-24"><div className="mx-auto max-w-7xl"><div className="mx-auto mb-12 max-w-2xl text-center"><Eyebrow><Users size={13}/> Who it’s for</Eyebrow><h2 className="text-3xl font-bold tracking-tight sm:text-5xl">One team. <span className="text-blue-600">Shared momentum.</span></h2><p className="mt-5 leading-7 text-slate-600">Designed around the people who keep an education consultancy moving.</p></div><div className="grid gap-5 md:grid-cols-3">{audiences.map(({icon:Icon,title,text})=><article key={title} className="rounded-2xl border border-slate-200 p-7"><Icon className="mb-5 text-blue-600" size={26}/><h3 className="text-lg font-bold">{title}</h3><p className="mt-3 text-sm leading-7 text-slate-600">{text}</p></article>)}</div></div></section>

      <section id="pricing" className="scroll-mt-24 bg-slate-50 px-5 py-20 sm:px-8 sm:py-24">
        <div className="mx-auto max-w-7xl">
          <div className="mx-auto mb-12 max-w-2xl text-center">
            <Eyebrow><Check size={13}/> Simple monthly pricing</Eyebrow>
            <h2 className="text-3xl font-bold tracking-tight sm:text-5xl">Start small. <span className="text-blue-600">Grow with your consultancy.</span></h2>
            <p className="mt-5 leading-7 text-slate-600">Transparent NPR monthly plans. Choose the workspace capabilities your team actually needs.</p>
          </div>
          <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-4">
            {[
              {name:'Free',price:'0',description:'Publish a simple consultancy website.',seats:'1 user',items:['Website templates','Basic branding and contact details','Public enquiry form','UrmiNexus subdomain','Website editor and preview'],cta:'Start free'},
              {name:'Starter',price:'500',description:'Organise enquiries and follow-ups.',seats:'Up to 3 users (including owner)',items:['Everything in Free','Lead pipeline and assignment','Follow-up reminders and notes','Basic lead reports','Custom domain support'],cta:'Choose Starter'},
              {name:'Growth',price:'750',description:'Manage student journeys and applications.',seats:'Up to 10 users (including owner)',items:['Everything in Starter','Student profiles and lifecycle','Applications and course records','Document tracking','Student portal and operations reports'],cta:'Choose Growth',popular:true},
              {name:'Pro',price:'1,100',description:'More control for established teams.',seats:'Up to 25 users (including owner)',items:['Everything in Growth','Advanced roles and permissions','Finance records and invoices','Advanced analytics','Multi-team workflows'],cta:'Choose Pro'}
            ].map(plan => <article key={plan.name} className={`relative flex flex-col rounded-2xl border bg-white p-6 shadow-sm ${plan.popular?'border-blue-500 ring-2 ring-blue-100':'border-slate-200'}`}>
              {plan.popular && <span className="absolute -top-3 left-6 rounded-full bg-blue-600 px-3 py-1 text-[10px] font-bold uppercase tracking-wider text-white">Most popular</span>}
              <h3 className="text-lg font-extrabold">{plan.name}</h3>
              <p className="mt-2 min-h-12 text-sm leading-6 text-slate-600">{plan.description}</p>
              <div className="mt-5 flex items-end gap-1"><span className="text-sm font-semibold text-slate-500">NPR</span><span className="text-4xl font-extrabold tracking-tight">{plan.price}</span><span className="pb-1 text-xs text-slate-500">/ month</span></div>
              <p className="mt-2 text-xs font-semibold text-blue-700">{plan.seats}</p>
              <ul className="my-6 flex-1 space-y-3">{plan.items.map(item=><li key={item} className="flex gap-2 text-sm text-slate-600"><Check size={16} className="mt-0.5 shrink-0 text-emerald-600"/>{item}</li>)}</ul>
              <Link to={`/signup?plan=${plan.name.toLowerCase()}`} className={`mt-auto inline-flex justify-center rounded-xl px-4 py-3 text-sm font-bold ${plan.popular?'bg-blue-600 text-white hover:bg-blue-700':'bg-slate-100 text-slate-900 hover:bg-slate-200'}`}>{plan.cta}</Link>
            </article>)}
          </div>
          <p className="mx-auto mt-7 max-w-3xl text-center text-xs leading-6 text-slate-500">Prices are monthly and shown in Nepalese rupees. Staff limits, storage quotas and fair-use rules apply. Payment-provider fees and applicable taxes are additional. Selecting a plan here does not charge you; subscription checkout will be enabled after payment integration is released.</p>
        </div>
      </section>
      <section className="bg-[#071326] px-5 py-20 text-white sm:px-8"><div className="mx-auto flex max-w-7xl flex-col items-start justify-between gap-8 md:flex-row md:items-center"><div className="max-w-2xl"><div className="mb-3 text-xs font-bold uppercase tracking-[.18em] text-cyan-300">Built for consultancy teams</div><h2 className="text-3xl font-bold tracking-tight sm:text-4xl">Less chasing. More clarity.</h2><p className="mt-4 leading-7 text-slate-300">Bring people, student journeys and everyday processes into one operational view.</p></div><a href="#early-access" className="inline-flex shrink-0 items-center gap-2 rounded-xl bg-cyan-400 px-6 py-4 font-bold text-slate-950 transition hover:bg-cyan-300">Discuss early access <ArrowUpRight size={17}/></a></div></section>
      <section id="faq" className="scroll-mt-24 bg-white px-5 py-20 sm:px-8 sm:py-24"><div className="mx-auto max-w-3xl"><div className="mb-10 text-center"><Eyebrow><ShieldCheck size={13}/> Frequently asked questions</Eyebrow><h2 className="text-3xl font-bold tracking-tight sm:text-4xl">Good questions. Clear answers.</h2></div><div className="divide-y divide-slate-200 border-y border-slate-200">{faqs.map(([question,answer],i)=><div key={question}><button type="button" aria-expanded={openFaq===i} onClick={()=>setOpenFaq(openFaq===i?-1:i)} className="flex w-full items-center justify-between gap-4 py-5 text-left font-semibold text-slate-900"><span>{question}</span><ChevronDown size={18} className={`shrink-0 transition-transform ${openFaq===i?'rotate-180':''}`}/></button>{openFaq===i&&<p className="max-w-2xl pb-5 pr-8 text-sm leading-7 text-slate-600">{answer}</p>}</div>)}</div></div></section>
      <section id="early-access" className="scroll-mt-24 bg-slate-50 px-5 py-20 sm:px-8 sm:py-24"><div className="mx-auto grid max-w-6xl gap-10 rounded-3xl border border-slate-200 bg-gradient-to-br from-white to-blue-50 p-7 shadow-sm sm:p-12 lg:grid-cols-[.8fr_1.2fr]"><div><Eyebrow><ArrowUpRight size={13}/> Early access</Eyebrow><h2 className="text-3xl font-bold tracking-tight sm:text-4xl">Let’s understand your consultancy.</h2><p className="mt-5 leading-7 text-slate-600">Tell us a little about your team and we’ll record your interest in the UrmiNexus early-access programme.</p><div className="mt-7 space-y-3 text-sm text-slate-600"><p className="flex gap-2"><Check size={17} className="shrink-0 text-blue-600"/> No payment or commitment required.</p><p className="flex gap-2"><Check size={17} className="shrink-0 text-blue-600"/> Business contact details only.</p><p className="flex gap-2"><ShieldCheck size={17} className="shrink-0 text-blue-600"/> Do not include student data or documents.</p></div></div><form onSubmit={submitEarlyAccess} className="space-y-4 rounded-2xl border border-slate-200 bg-white p-5 sm:p-7"><div className="grid gap-4 sm:grid-cols-2"><label className="block text-left text-xs font-semibold text-slate-700">Your name *<input required maxLength={120} autoComplete="name" name="name" value={form.name} onChange={updateForm} className="mt-2 w-full rounded-lg border border-slate-300 px-3 py-3 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"/></label><label className="block text-left text-xs font-semibold text-slate-700">Consultancy name *<input required maxLength={180} name="consultancy" value={form.consultancy} onChange={updateForm} className="mt-2 w-full rounded-lg border border-slate-300 px-3 py-3 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"/></label><label className="block text-left text-xs font-semibold text-slate-700">Work email *<input required type="email" maxLength={254} autoComplete="email" name="email" value={form.email} onChange={updateForm} className="mt-2 w-full rounded-lg border border-slate-300 px-3 py-3 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"/></label><label className="block text-left text-xs font-semibold text-slate-700">Your role *<select required name="role" value={form.role} onChange={updateForm} className="mt-2 w-full rounded-lg border border-slate-300 bg-white px-3 py-3 text-sm outline-none focus:border-blue-500"><option value="">Select role</option><option>Owner / Founder</option><option>Manager</option><option>Counsellor</option><option>Operations</option><option>Other</option></select></label><label className="block text-left text-xs font-semibold text-slate-700 sm:col-span-2">Country<input maxLength={80} name="country" value={form.country} onChange={updateForm} className="mt-2 w-full rounded-lg border border-slate-300 px-3 py-3 text-sm outline-none focus:border-blue-500"/></label></div><label className="block text-left text-xs font-semibold text-slate-700">What would you like to improve? <textarea rows={3} maxLength={1000} name="message" value={form.message} onChange={updateForm} placeholder="Optional — describe your consultancy workflow." className="mt-2 w-full resize-y rounded-lg border border-slate-300 px-3 py-3 text-sm outline-none focus:border-blue-500"/></label><div aria-hidden="true" className="absolute -left-[10000px] top-auto h-px w-px overflow-hidden"><label>Leave this field empty<input tabIndex={-1} autoComplete="off" name="website" value={form.website} onChange={updateForm}/></label></div><label className="flex items-start gap-3 text-left text-xs leading-5 text-slate-600"><input required type="checkbox" name="consent" checked={form.consent} onChange={updateForm} className="mt-0.5 h-4 w-4 rounded border-slate-300 text-blue-600"/> I agree that UrmiNexus may use these business contact details to respond to my early-access enquiry.</label>{formState.message && <p role="status" aria-live="polite" className={`rounded-lg p-3 text-sm ${formState.status==='success'?'bg-emerald-50 text-emerald-800':'bg-rose-50 text-rose-700'}`}>{formState.message}</p>}<button disabled={submitting} type="submit" className="inline-flex w-full items-center justify-center gap-2 rounded-xl bg-slate-950 px-5 py-4 text-sm font-bold text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-60">{submitting?'Submitting…':'Request early access'} <ArrowRight size={17}/></button><p className="text-left text-[11px] leading-5 text-slate-400">This form is for consultancy representatives only. Please do not submit student personal information, passports or other sensitive documents.</p></form></div></section>
    </main>
    <footer className="border-t border-slate-800 bg-[#050d1b] px-5 py-10 text-slate-400 sm:px-8"><div className="mx-auto flex max-w-7xl flex-col items-start justify-between gap-7 sm:flex-row sm:items-center"><div><Brand light/><p className="mt-3 max-w-xs text-xs leading-6">A connected workspace for education consultancy operations.</p></div><nav aria-label="Footer navigation" className="flex flex-wrap gap-x-5 gap-y-3 text-xs"><a href="#platform" className="hover:text-white">Platform</a><a href="#how-it-works" className="hover:text-white">How it works</a><a href="#faq" className="hover:text-white">FAQ</a><a href="#early-access" className="hover:text-white">Early access</a><Link to="/aiec" className="hover:text-white">AIEC Consultancy</Link></nav><p className="text-xs">© {new Date().getFullYear()} UrmiNexus. All rights reserved.</p></div></footer>
  </div>
}
