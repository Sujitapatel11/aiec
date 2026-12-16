import React from 'react'
import { Link } from 'react-router-dom'
import {
  ArrowRight, ArrowUpRight, BadgeCheck, BookOpenCheck, Building2,
  CalendarDays, Check, ChevronRight, ClipboardList, FileCheck2,
  Globe2, GraduationCap, Layers3, LockKeyhole, Menu, MessageSquare,
  Network, ShieldCheck, Sparkles, Users, Workflow, Zap
} from 'lucide-react'

const capabilities = [
  { icon: Users, title: 'Lead & enquiry management', description: 'Capture enquiries, assign counsellors, track follow-ups and see every conversation move forward.' },
  { icon: GraduationCap, title: 'Student lifecycle', description: 'Keep student profiles, academic history, goals and counselling notes in one organised workspace.' },
  { icon: BookOpenCheck, title: 'Applications & universities', description: 'Track university shortlists, application stages, offers, deadlines and enrolment outcomes.' },
  { icon: FileCheck2, title: 'Document workflows', description: 'Request, organise and review student documents with clear status and ownership.' },
  { icon: Globe2, title: 'Visa & country tracking', description: 'Coordinate country-specific steps, visa milestones and pre-departure readiness.' },
  { icon: Workflow, title: 'Team operations', description: 'Give owners, managers and counsellors clear responsibilities with role-based access.' },
]

const steps = [
  ['01', 'Set up your consultancy', 'Configure your workspace, team, brand and operating process.'],
  ['02', 'Bring your work together', 'Organise leads, students, applications and documents in one place.'],
  ['03', 'Move every case forward', 'Assign next steps, track deadlines and see progress across your team.'],
]

const audiences = [
  { title: 'Consultancy owners', description: 'Get a clearer view of pipeline, team activity and the health of daily operations.', icon: Building2 },
  { title: 'Counsellors', description: 'Spend less time searching for updates and more time guiding students.', icon: MessageSquare },
  { title: 'Operations teams', description: 'Keep documents, application stages and hand-offs organised and accountable.', icon: ClipboardList },
]

function Brand({ light = false }) {
  return <Link to="/urminexus" className={`inline-flex items-center gap-2.5 font-semibold tracking-tight ${light ? 'text-white' : 'text-slate-950'}`}>
    <span className="grid h-9 w-9 place-items-center rounded-xl bg-gradient-to-br from-cyan-400 to-blue-600 text-white shadow-lg shadow-blue-500/20"><Network size={19} /></span>
    <span className="text-xl">Urmi<span className={light ? 'text-cyan-300' : 'text-blue-600'}>Nexus</span></span>
  </Link>
}

function SectionEyebrow({ children }) {
  return <div className="mb-4 inline-flex items-center gap-2 rounded-full border border-blue-200 bg-blue-50 px-3 py-1.5 text-xs font-bold uppercase tracking-[0.16em] text-blue-700">{children}</div>
}

function ProductPreview() {
  return <div className="relative mx-auto w-full max-w-[620px]">
    <div className="absolute -inset-5 rounded-[2rem] bg-gradient-to-br from-cyan-300/30 via-blue-400/20 to-violet-400/30 blur-2xl" />
    <div className="relative overflow-hidden rounded-[1.6rem] border border-slate-200 bg-white shadow-[0_30px_100px_-35px_rgba(15,38,75,0.35)]">
      <div className="flex items-center justify-between border-b border-slate-100 bg-slate-50/90 px-5 py-3">
        <div className="flex items-center gap-2"><span className="h-2.5 w-2.5 rounded-full bg-rose-400"/><span className="h-2.5 w-2.5 rounded-full bg-amber-400"/><span className="h-2.5 w-2.5 rounded-full bg-emerald-400"/></div>
        <span className="text-[11px] font-semibold tracking-wide text-slate-400">URMINEXUS · WORKSPACE PREVIEW</span>
        <span className="h-2 w-2 rounded-full bg-emerald-500"/>
      </div>
      <div className="grid min-h-[370px] grid-cols-[145px_1fr] sm:grid-cols-[170px_1fr]">
        <aside className="bg-slate-950 p-3 text-white sm:p-4">
          <div className="mb-7 flex items-center gap-2 text-xs font-bold"><span className="grid h-7 w-7 place-items-center rounded-lg bg-blue-500"><Network size={15}/></span> Workspace</div>
          {['Overview','Enquiries','Students','Applications','Documents','Team'].map((item,i)=><div key={item} className={`mb-1 flex items-center gap-2 rounded-lg px-2 py-2 text-[11px] ${i===0?'bg-white/10 text-white':'text-slate-400'}`}><span className={`h-1.5 w-1.5 rounded-full ${i===0?'bg-cyan-300':'bg-slate-600'}`}/>{item}</div>)}
          <div className="mt-12 rounded-xl border border-white/10 bg-white/5 p-3"><div className="mb-2 text-[10px] text-slate-400">YOUR WORKSPACE</div><div className="text-[11px] font-semibold">AIEC Consultancy</div><div className="mt-1 text-[10px] text-slate-500">Illustrative preview</div></div>
        </aside>
        <div className="bg-[#f7f9fc] p-4 sm:p-6">
          <div className="mb-5 flex items-start justify-between"><div><div className="text-[11px] text-slate-400">Tuesday, workspace overview</div><h3 className="mt-1 text-lg font-bold text-slate-900">Good morning, team</h3><p className="mt-1 text-[11px] text-slate-500">A single view of the work moving through your consultancy.</p></div><div className="rounded-lg border border-slate-200 bg-white px-2 py-1 text-[10px] text-slate-500">This month⌄</div></div>
          <div className="mb-4 grid grid-cols-2 gap-2 sm:grid-cols-4">{[['Open enquiries','128','+12 this week'],['Active students','86','Across counsellors'],['Applications','42','In progress'],['Tasks due','17','Needs attention']].map(([label,value,note])=><div key={label} className="rounded-xl border border-slate-200 bg-white p-3"><div className="text-[10px] text-slate-400">{label}</div><div className="my-1 text-xl font-bold text-slate-900">{value}</div><div className="text-[9px] text-blue-600">{note}</div></div>)}</div>
          <div className="grid gap-3 sm:grid-cols-[1.3fr_1fr]">
            <div className="rounded-xl border border-slate-200 bg-white p-3"><div className="mb-3 flex justify-between text-xs font-bold text-slate-800"><span>Application pipeline</span><span className="text-[10px] font-medium text-slate-400">View all →</span></div>{[['Profile review',78],['University shortlist',62],['Documents',48],['Visa process',32]].map(([label,width])=><div key={label} className="mb-3"><div className="mb-1 flex justify-between text-[10px] text-slate-500"><span>{label}</span><span>{width}%</span></div><div className="h-1.5 rounded-full bg-slate-100"><div className="h-1.5 rounded-full bg-gradient-to-r from-cyan-500 to-blue-600" style={{width:`${width}%`}}/></div></div>)}</div>
            <div className="rounded-xl border border-slate-200 bg-white p-3"><div className="mb-3 text-xs font-bold text-slate-800">Upcoming tasks</div>{[['Review passport','Today','bg-amber-100 text-amber-700'],['Follow-up call','Today','bg-blue-100 text-blue-700'],['Submit application','Tomorrow','bg-emerald-100 text-emerald-700']].map(([task,when,cls])=><div key={task} className="mb-2 flex items-center justify-between gap-1 border-b border-slate-100 pb-2 last:border-0"><span className="text-[10px] text-slate-600">{task}</span><span className={`rounded-md px-1.5 py-1 text-[9px] ${cls}`}>{when}</span></div>)}</div>
          </div>
          <p className="mt-3 text-center text-[9px] text-slate-400">Illustrative product concept — not live customer data</p>
        </div>
      </div>
    </div>
  </div>
}

export default function UrmiNexusLanding() {
  return <div className="min-h-screen overflow-hidden bg-white text-slate-900">
    <header className="relative z-20 border-b border-slate-100 bg-white/90 backdrop-blur-xl">
      <div className="mx-auto flex h-[76px] max-w-7xl items-center justify-between px-5 sm:px-8">
        <Brand />
        <nav className="hidden items-center gap-8 text-sm font-medium text-slate-600 md:flex">
          <a href="#platform" className="transition hover:text-blue-600">Platform</a><a href="#how-it-works" className="transition hover:text-blue-600">How it works</a><a href="#who-its-for" className="transition hover:text-blue-600">Who it's for</a>
        </nav>
        <a href="#early-access" className="inline-flex items-center gap-2 rounded-xl bg-slate-950 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-blue-700">Request early access <ArrowUpRight size={16}/></a>
      </div>
    </header>

    <main>
      <section className="relative isolate overflow-hidden bg-[#071326] text-white">
        <div className="absolute inset-0 -z-10 opacity-60" style={{backgroundImage:'radial-gradient(circle at 75% 25%, rgba(20,160,220,.25), transparent 35%), radial-gradient(circle at 15% 80%, rgba(64,90,220,.2), transparent 38%)'}}/>
        <div className="absolute right-[-8rem] top-[-10rem] -z-10 h-[34rem] w-[34rem] rounded-full border border-cyan-200/10"/>
        <div className="absolute right-[-4rem] top-[-6rem] -z-10 h-[26rem] w-[26rem] rounded-full border border-cyan-200/10"/>
        <div className="mx-auto grid max-w-7xl items-center gap-14 px-5 py-20 sm:px-8 lg:grid-cols-[.92fr_1.08fr] lg:gap-10 lg:py-28">
          <div>
            <div className="mb-7 inline-flex items-center gap-2 rounded-full border border-cyan-200/20 bg-cyan-200/10 px-4 py-2 text-xs font-semibold text-cyan-100"><Sparkles size={14}/> The operating system for education consultancies</div>
            <h1 className="max-w-2xl text-4xl font-bold leading-[1.08] tracking-[-0.04em] sm:text-5xl lg:text-[3.8rem]">Run your consultancy with <span className="bg-gradient-to-r from-cyan-300 via-sky-300 to-blue-400 bg-clip-text text-transparent">clarity and control.</span></h1>
            <p className="mt-7 max-w-xl text-base leading-8 text-slate-300 sm:text-lg">UrmiNexus brings enquiries, student records, applications, documents and team workflows into one connected workspace — so your team can focus on moving every student forward.</p>
            <div className="mt-9 flex flex-col gap-3 sm:flex-row">
              <a href="#early-access" className="inline-flex items-center justify-center gap-2 rounded-xl bg-cyan-400 px-6 py-4 font-bold text-slate-950 shadow-xl shadow-cyan-500/20 transition hover:-translate-y-0.5 hover:bg-cyan-300">Request early access <ArrowRight size={18}/></a>
              <a href="#platform" className="inline-flex items-center justify-center gap-2 rounded-xl border border-white/20 px-6 py-4 font-semibold text-white transition hover:bg-white/10">Explore the platform <ChevronRight size={18}/></a>
            </div>
            <div className="mt-10 flex flex-wrap items-center gap-x-6 gap-y-3 text-xs text-slate-400"><span className="inline-flex items-center gap-2"><ShieldCheck size={15} className="text-cyan-300"/> Role-aware workspaces</span><span className="inline-flex items-center gap-2"><Layers3 size={15} className="text-cyan-300"/> Connected workflows</span><span className="inline-flex items-center gap-2"><LockKeyhole size={15} className="text-cyan-300"/> Tenant-separated workspaces</span></div>
          </div>
          <ProductPreview/>
        </div>
      </section>

      <section className="border-b border-slate-100 bg-white py-7"><div className="mx-auto flex max-w-7xl flex-wrap items-center justify-center gap-x-10 gap-y-3 px-5 text-center text-xs font-semibold uppercase tracking-[.14em] text-slate-400 sm:justify-between sm:px-8"><span>One connected workspace</span><span>Lead to enrolment</span><span>Team accountability</span><span>Built for consultancy workflows</span></div></section>

      <section id="platform" className="scroll-mt-24 px-5 py-24 sm:px-8">
        <div className="mx-auto max-w-7xl">
          <div className="mx-auto mb-14 max-w-2xl text-center"><SectionEyebrow><Zap size={13}/> One platform, connected operations</SectionEyebrow><h2 className="text-3xl font-bold tracking-tight sm:text-5xl">Everything your team needs to <span className="text-blue-600">keep moving.</span></h2><p className="mt-5 leading-7 text-slate-600">Replace scattered spreadsheets, disconnected chats and manual status chasing with a clearer operational picture.</p></div>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">{capabilities.map(({icon:Icon,title,description},i)=><article key={title} className="group rounded-2xl border border-slate-200 bg-white p-7 transition duration-300 hover:-translate-y-1 hover:border-blue-200 hover:shadow-xl hover:shadow-blue-950/5"><div className="mb-6 grid h-12 w-12 place-items-center rounded-2xl bg-blue-50 text-blue-700 transition group-hover:bg-blue-600 group-hover:text-white"><Icon size={22}/></div><div className="mb-2 text-xs font-bold tracking-widest text-blue-600">0{i+1}</div><h3 className="text-lg font-bold">{title}</h3><p className="mt-3 text-sm leading-7 text-slate-600">{description}</p></article>)}</div>
        </div>
      </section>

      <section className="bg-slate-50 px-5 py-24 sm:px-8"><div className="mx-auto grid max-w-7xl items-center gap-14 lg:grid-cols-[.85fr_1.15fr]"><div><SectionEyebrow><CalendarDays size={13}/> A clearer way to work</SectionEyebrow><h2 className="text-3xl font-bold tracking-tight sm:text-5xl">From first enquiry to <span className="text-blue-600">student enrolment.</span></h2><p className="mt-5 leading-7 text-slate-600">Give every case a clear next step. Keep the whole team aligned without losing context between hand-offs.</p><a href="#early-access" className="mt-8 inline-flex items-center gap-2 font-bold text-blue-700 hover:text-blue-900">See how UrmiNexus fits your team <ArrowRight size={17}/></a></div><div className="space-y-4">{steps.map(([number,title,desc])=><div key={number} className="flex gap-5 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm"><div className="grid h-12 w-12 shrink-0 place-items-center rounded-xl bg-slate-950 text-sm font-bold text-cyan-300">{number}</div><div><h3 className="font-bold">{title}</h3><p className="mt-2 text-sm leading-6 text-slate-600">{desc}</p></div></div>)}</div></div></section>

      <section id="who-its-for" className="scroll-mt-24 px-5 py-24 sm:px-8"><div className="mx-auto max-w-7xl"><div className="mx-auto mb-12 max-w-2xl text-center"><SectionEyebrow><Users size={13}/> Designed around your team</SectionEyebrow><h2 className="text-3xl font-bold tracking-tight sm:text-5xl">One shared view. <span className="text-blue-600">Clear ownership.</span></h2><p className="mt-5 leading-7 text-slate-600">Different roles, one connected source of truth for day-to-day consultancy operations.</p></div><div className="grid gap-5 md:grid-cols-3">{audiences.map(({icon:Icon,title,description})=><div key={title} className="rounded-2xl border border-slate-200 p-7"><Icon className="mb-5 text-blue-600" size={26}/><h3 className="text-lg font-bold">{title}</h3><p className="mt-3 text-sm leading-7 text-slate-600">{description}</p></div>)}</div></div></section>

      <section className="bg-[#071326] px-5 py-20 text-white sm:px-8"><div className="mx-auto flex max-w-7xl flex-col items-start justify-between gap-8 md:flex-row md:items-center"><div className="max-w-2xl"><div className="mb-3 text-xs font-bold uppercase tracking-[.18em] text-cyan-300">Built for the way consultancies operate</div><h2 className="text-3xl font-bold tracking-tight sm:text-4xl">Less chasing. More progress.</h2><p className="mt-4 leading-7 text-slate-300">Bring your people and processes into one workspace designed for education consultancy teams.</p></div><a href="#early-access" className="inline-flex shrink-0 items-center gap-2 rounded-xl bg-cyan-400 px-6 py-4 font-bold text-slate-950 transition hover:bg-cyan-300">Talk about early access <ArrowUpRight size={18}/></a></div></section>

      <section id="early-access" className="scroll-mt-24 bg-white px-5 py-24 sm:px-8"><div className="mx-auto max-w-4xl rounded-3xl border border-slate-200 bg-gradient-to-br from-slate-50 to-blue-50/70 p-8 text-center sm:p-14"><SectionEyebrow><BadgeCheck size={13}/> Early access</SectionEyebrow><h2 className="text-3xl font-bold tracking-tight sm:text-5xl">Ready to bring your consultancy together?</h2><p className="mx-auto mt-5 max-w-2xl leading-7 text-slate-600">UrmiNexus is being prepared for a controlled early-access rollout. Talk with the team about your workflows and onboarding requirements.</p><div className="mt-8 flex flex-col justify-center gap-3 sm:flex-row"><a href="https://github.com/Sujitapatel11/aiec" target="_blank" rel="noreferrer" className="inline-flex items-center justify-center gap-2 rounded-xl bg-slate-950 px-6 py-4 font-bold text-white transition hover:bg-blue-700">Follow product progress <ArrowUpRight size={17}/></a><Link to="/" className="inline-flex items-center justify-center gap-2 rounded-xl border border-slate-300 bg-white px-6 py-4 font-semibold text-slate-700 transition hover:border-blue-300 hover:text-blue-700">Back to AIEC site <ArrowRight size={17}/></Link></div><p className="mt-6 text-xs text-slate-500">Early-access enquiries are not yet connected to an automated signup form.</p></div></section>
    </main>

    <footer className="border-t border-slate-800 bg-[#050d1b] px-5 py-10 text-slate-400 sm:px-8"><div className="mx-auto flex max-w-7xl flex-col items-start justify-between gap-6 sm:flex-row sm:items-center"><div><Brand light/><p className="mt-3 text-xs">A connected workspace for education consultancy operations.</p></div><div className="flex flex-wrap gap-5 text-xs"><a href="#platform" className="hover:text-white">Platform</a><a href="#how-it-works" className="hover:text-white">How it works</a><a href="#early-access" className="hover:text-white">Early access</a><Link to="/" className="hover:text-white">AIEC</Link></div><p className="text-xs">© {new Date().getFullYear()} UrmiNexus. All rights reserved.</p></div></footer>
  </div>
}
