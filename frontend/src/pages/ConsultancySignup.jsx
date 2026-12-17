import React, { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { ArrowLeft, Network, ShieldCheck, CheckCircle2 } from 'lucide-react'
import { requestConsultancyWorkspace } from '../api'

const initial = { consultancy_name: '', owner_name: '', email: '', username: '', password: '', consent: false }

export default function ConsultancySignup() {
  const navigate = useNavigate()
  const [form, setForm] = useState(initial)
  const [created, setCreated] = useState(null)
  const [busy, setBusy] = useState(false)
  const [feedback, setFeedback] = useState({ type: '', message: '' })
  const update = (event) => {
    const { name, value, checked, type } = event.target
    setForm(current => ({ ...current, [name]: type === 'checkbox' ? checked : value }))
  }
  const submit = async (event) => {
    event.preventDefault()
    setBusy(true)
    setFeedback({ type: '', message: '' })
    try {
      const response = await requestConsultancyWorkspace(form)
      setCreated(response.data.consultancy || null)
      setFeedback({ type: 'success', message: response.data.message || 'Your workspace is ready. Sign in to start building your website.' })
      setForm(initial)
    } catch (error) {
      const status = error.response?.status
      const serverMessage = error.response?.data?.error
      const detail = Array.isArray(serverMessage) ? serverMessage.join(' ') : typeof serverMessage === 'string' ? serverMessage : ''
      const message = status
        ? (detail || ('Workspace creation failed (HTTP ' + status + '). Check the details and try again.'))
        : error.request
          ? 'The UrmiNexus API could not be reached. Check your connection; if this continues, the backend deployment or browser CORS configuration needs attention.'
          : error.message || 'The request could not be prepared. Please refresh and try again.'
      setFeedback({ type: 'error', message })
    } finally { setBusy(false) }
  }
  const field = (label, name, type='text', autoComplete='off') => <label className="block text-sm font-semibold text-slate-700">{label}<input required type={type} name={name} value={form[name]} onChange={update} autoComplete={autoComplete} maxLength={name==='consultancy_name'?200:150} className="mt-1.5 w-full rounded-xl border border-slate-300 px-3 py-3 font-normal outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"/></label>
  return <main className="min-h-screen bg-slate-950 px-4 py-10 text-slate-900 sm:py-16"><div className="mx-auto max-w-xl">
    <Link to="/" className="mb-8 inline-flex items-center gap-2 text-sm font-medium text-cyan-200 hover:text-white"><ArrowLeft size={16}/> Back to UrmiNexus</Link>
    <section className="rounded-3xl bg-white p-6 shadow-2xl sm:p-9">
      <div className="mb-6 flex items-center gap-3"><span className="grid h-11 w-11 place-items-center rounded-xl bg-gradient-to-br from-cyan-400 to-blue-600 text-white"><Network size={22}/></span><div><p className="font-bold text-slate-950">UrmiNexus</p><p className="text-xs text-slate-500">Website builder workspace</p></div></div>
      <h1 className="text-2xl font-extrabold tracking-tight sm:text-3xl">Create your consultancy website</h1>
      <p className="mt-2 text-sm leading-6 text-slate-600">Create your workspace, start with an education consultancy website draft, then customise your content and branding.</p>
      <form onSubmit={submit} className="mt-7 space-y-4">
        {field('Consultancy name','consultancy_name','text','organization')}
        {field('Owner / administrator name','owner_name','text','name')}
        {field('Business email','email','email')}
        {field('Login username','username')}
        {field('Password','password','password','new-password')}
        <label className="flex items-start gap-3 text-xs leading-5 text-slate-600"><input required type="checkbox" name="consent" checked={form.consent} onChange={update} className="mt-1 h-4 w-4"/> I confirm I am authorised to request a workspace and agree that these business details may be used to review this request.</label>
        {feedback.message && <div role="status" aria-live="polite" className={`rounded-xl p-3 text-sm ${feedback.type === 'success' ? 'bg-emerald-50 text-emerald-800' : 'bg-rose-50 text-rose-700'}`}>{feedback.type === 'success' && <CheckCircle2 size={17} className="mb-1 inline mr-2"/>}{feedback.message}{created && <p className="mt-1 text-xs">Workspace: <strong>{created.name}</strong> · URL slug: <strong>{created.slug}</strong></p>}</div>}
        <button disabled={busy} className="w-full rounded-xl bg-slate-950 px-5 py-3.5 text-sm font-bold text-white hover:bg-blue-700 disabled:opacity-60">{busy ? 'Creating workspace…' : 'Create workspace & website'}</button>
      </form>
      <div className="mt-5 flex items-start gap-2 rounded-xl bg-slate-50 p-3 text-xs leading-5 text-slate-500"><ShieldCheck size={16} className="mt-0.5 shrink-0 text-emerald-600"/> Your workspace and unpublished starter website are created immediately. Sign in to edit the site. A verified custom domain is required before public publishing.</div>
      <p className="mt-6 text-center text-sm text-slate-500">Already have a workspace? <Link to="/login" className="font-semibold text-blue-700 hover:underline">Workspace login</Link></p>
    </section></div></main>
}
