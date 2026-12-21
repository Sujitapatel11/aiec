import { useRef, useState } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import { api } from './api'
import { useAuth } from './auth'

export const passwordHint = 'Use 12 or more characters. Avoid common or all-numeric passwords.'
export function Notice({ tone = 'info', children }) {
  return <div className={`notice notice--${tone}`} role={tone === 'danger' ? 'alert' : 'status'}>{children}</div>
}

export function Shell({ children, wide = false }) {
  return <>
    <a className="skip-link" href="#main">Skip to content</a>
    <header className="topbar"><Link to="/" className="wordmark" aria-label="UrmiNexus home"><span className="mark" aria-hidden="true" />UrmiNexus</Link><span className="phase">Platform foundation · Local preview</span></header>
    <main id="main" className={wide ? 'shell wide' : 'shell narrow'}>{children}</main>
    <footer className="footer">UrmiNexus platform · Account and draft access are private by default</footer>
  </>
}

export function Field({ id, label, error, ...props }) {
  return <div className="field">
    <label htmlFor={id}>{label}</label>
    {props.hint && <p id={`${id}-hint`} className="hint">{props.hint}</p>}
    <input id={id} name={id} aria-invalid={!!error} aria-describedby={`${id}-error${props.hint ? ` ${id}-hint` : ''}`} {...props} />
    <p id={`${id}-error`} className="field-error">{error || ''}</p>
  </div>
}

export function Landing() {
  return <Shell>
    <p className="eyebrow">For education consultancies</p>
    <h1>A website and workspace of your own.</h1>
    <p className="lede">Start with your consultancy profile, then move through website setup. Each workspace is separate from every other consultancy.</p>
    <div className="actions"><Link className="button primary" to="/sign-up">Create an account</Link><Link className="button" to="/sign-in">Sign in</Link></div>
    <div className="info-grid">
      <section className="card"><h2>Start with your identity</h2><p>Create your account and verify its email address. Your workspace is not public, and creating one does not publish a website.</p></section>
      <section className="card"><h2>Make the template your own</h2><p>Edit your brand, colours and page sections in a private saved draft. Review the saved preview before publishing.</p></section>
      <section className="card"><h2>Publish deliberately</h2><p>When hosting is enabled, publish a separate website snapshot. Later draft changes stay private until you publish again. CRM, custom domains and file uploads are not connected.</p></section>
    </div>
    <p className="small">Implementation preview, not a production launch. Email sending is not connected; public hosting must be explicitly enabled by the operator.</p>
  </Shell>
}

export function SignUp() {
  const navigate = useNavigate()
  const [form, setForm] = useState({ email: '', password: '' })
  const [errors, setErrors] = useState({})
  const [outcome, setOutcome] = useState(null)
  const [busy, setBusy] = useState(false)
  // Keep the same request key for network retries; replace it after editing the fields.
  const key = useRef(crypto.randomUUID())
  function update(field, value) { key.current = crypto.randomUUID(); setForm((old) => ({ ...old, [field]: value })) }
  async function submit(event) {
    event.preventDefault()
    setOutcome(null)
    const issues = {}
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.email.trim())) issues.email = 'Enter an email address in the format name@example.com.'
    if (form.password.length < 12) issues.password = 'Enter at least 12 characters.'
    setErrors(issues)
    if (Object.keys(issues).length) return
    setBusy(true)
    try {
      const result = await api('auth/register', { method: 'POST', body: { ...form, request_key: key.current } })
      navigate('/verify-email', { state: { email: result.account.email } })
    } catch (error) {
      setOutcome(error.message)
      if (error.status === 400) setErrors({ email: 'Check the email address.', password: 'Check the password requirements.' })
    } finally { setBusy(false) }
  }
  return <Shell><p className="eyebrow">Create account</p><h1>Your workspace starts here.</h1>
    <p className="lede">Create your UrmiNexus account. You will verify your email before creating a consultancy workspace.</p>
    {outcome && <Notice tone="danger">{outcome}</Notice>}
    <form onSubmit={submit} noValidate className="card stack">
      <Field id="email" type="email" autoComplete="email" label="Work email" value={form.email} onChange={(e) => update('email', e.target.value)} error={errors.email} />
      <Field id="password" type="password" autoComplete="new-password" label="Password" value={form.password} onChange={(e) => update('password', e.target.value)} error={errors.password} hint={passwordHint} />
      <button className="button primary" disabled={busy}>{busy ? 'Creating account…' : 'Create account'}</button>
      <p className="small">Already registered? <Link to="/sign-in">Sign in</Link></p>
    </form>
  </Shell>
}

export function SignIn() {
  const navigate = useNavigate()
  const { setAccount } = useAuth()
  const [form, setForm] = useState({ email: '', password: '' })
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  async function submit(event) {
    event.preventDefault()
    setError('')
    setBusy(true)
    try {
      await api('auth/sign-in', { method: 'POST', body: form })
      const account = await api('account')
      setAccount(account)
      navigate(account.verified ? (account.workspaces.length ? `/app/${account.workspaces[0].id}` : '/onboarding') : '/verify-email')
    } catch (failure) { setError(failure.message) } finally { setBusy(false) }
  }
  return <Shell><p className="eyebrow">Welcome back</p><h1>Sign in to UrmiNexus.</h1>
    <p className="lede">Continue to your consultancy workspace, setup or starter draft.</p>
    {error && <Notice tone="danger">{error}</Notice>}
    <form onSubmit={submit} noValidate className="card stack">
      <Field id="email" type="email" autoComplete="email" label="Work email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
      <Field id="password" type="password" autoComplete="current-password" label="Password" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
      <button className="button primary" disabled={busy}>{busy ? 'Signing in…' : 'Sign in'}</button>
      <div className="actions"><Link to="/forgot-password">Forgot password?</Link><Link to="/sign-up">Create account</Link></div>
    </form>
  </Shell>
}

export function RecoveryRequest() {
  const [email, setEmail] = useState('')
  const [result, setResult] = useState('')
  async function submit(event) {
    event.preventDefault()
    try {
      const data = await api('auth/recovery', { method: 'POST', body: { email } })
      setResult(data.delivery === 'unavailable' ? 'Email delivery is not available yet, so no recovery link was sent.' : 'We cannot confirm delivery right now. No link has been sent from this screen.')
    } catch (error) {
      setResult(error.data?.delivery === 'unavailable' ? 'Email delivery is not available yet, so no recovery link was sent.' : 'We cannot confirm delivery right now. No link has been sent from this screen.')
    }
  }
  return <Shell><p className="eyebrow">Account recovery</p><h1>Reset your password.</h1>
    <Notice tone="warning"><strong>Email delivery is unavailable in this build.</strong> This form does not send an email. Local development recovery is available from <Link to="/local-recovery">the local recovery screen</Link>.</Notice>
    <form onSubmit={submit} className="card stack"><Field id="email" type="email" label="Work email" value={email} onChange={(e) => setEmail(e.target.value)} /><button className="button primary">Check recovery availability</button><p className="small" role="status">{result}</p></form>
    <Link to="/sign-in">Back to sign in</Link>
  </Shell>
}

export function LocalRecovery() {
  const [form, setForm] = useState({ email: '', password: '' })
  const [token, setToken] = useState('')
  const [error, setError] = useState('')
  async function submit(event) {
    event.preventDefault()
    setError('')
    try {
      await api('auth/local-reset-session', { method: 'POST', body: form })
      const result = await api('auth/local-action-link', { method: 'POST', body: form })
      setToken(result.token || '')
    } catch (failure) { setError(failure.message) }
  }
  return <Shell><p className="eyebrow">Development only</p><h1>Issue a local recovery link.</h1>
    <Notice tone="warning"><strong>No email is sent.</strong> This local endpoint is disabled outside development. It checks your existing password before issuing a single-use, one-hour reset token.</Notice>
    {error && <Notice tone="danger">{error}</Notice>}
    <form className="card stack" onSubmit={submit}><Field id="email" type="email" label="Account email" autoComplete="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} /><Field id="current-password" type="password" label="Existing password" autoComplete="current-password" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} /><button className="button primary">Create a local link</button></form>
    {token && <p><Link to={`/reset-password?token=${encodeURIComponent(token)}`}>Open the local reset screen</Link></p>}
    <Link to="/forgot-password">Account recovery</Link>
  </Shell>
}

export function VerifyEmail() {
  const { account, refresh } = useAuth()
  const location = useLocation()
  const navigate = useNavigate()
  const [message, setMessage] = useState('')
  const [token, setToken] = useState('')
  async function verify(value) {
    setMessage('')
    try {
      await api('auth/verify-email', { method: 'POST', body: { token: value } })
      await refresh()
      navigate('/onboarding', { replace: true })
    } catch (error) { setMessage(error.message) }
  }
  async function resend() {
    setMessage('')
    try {
      const result = await api('auth/resend-verification', { method: 'POST' })
      if (result.token) { setToken(result.token); setMessage('Local verification code issued. No email was sent.') }
    } catch (error) { setMessage(error.message) }
  }
  async function localLink(event) {
    event.preventDefault()
    try {
      const result = await api('auth/local-action-link', { method: 'POST', body: { email: account?.email || location.state?.email || '' } })
      setToken(result.token || '')
      if (!result.token) setMessage('That email could not be used for a local verification code.')
    } catch (error) { setMessage(error.message) }
  }
  return <Shell><p className="eyebrow">Email verification</p><h1>Verify your email address.</h1>
    <Notice tone="warning"><strong>Email delivery is not connected.</strong> No verification message has been sent. On a local development server, you can issue a code below. The code expires after one hour and can be used once.</Notice>
    {account?.verified ? <p>Your email is verified. <Link to="/onboarding">Continue to workspace setup.</Link></p> : account ? <>
      <p>Signed in as <strong>{account.email}</strong>. <button className="button" onClick={resend}>Issue local verification code</button></p>
      <form onSubmit={localLink}><button className="button">Get a code for this email</button></form>
      <form onSubmit={(e) => { e.preventDefault(); verify(token) }} className="card stack"><Field id="verification-token" label="Local verification code" value={token} onChange={(e) => setToken(e.target.value)} /><button className="button primary" disabled={!token.trim()}>Verify email</button></form>
    </> : <p><Link to="/sign-in">Sign in</Link> to continue verification.</p>}
    {message && <Notice>{message}</Notice>}
    <Link to="/sign-in">Return to sign in</Link>
  </Shell>
}

export function ResetPassword() {
  const [token] = useState(() => new URLSearchParams(useLocation().search).get('token') || '')
  const [password, setPassword] = useState('')
  const [message, setMessage] = useState('')
  const [done, setDone] = useState(false)
  async function submit(event) {
    event.preventDefault()
    setMessage('')
    try {
      await api('auth/reset-password', { method: 'POST', body: { token, new_password: password } })
      setDone(true)
      setPassword('')
    } catch (error) { setMessage(error.message) }
  }
  return <Shell><p className="eyebrow">Set a new password</p><h1>Choose your new password.</h1>
    {!token && <Notice tone="warning">No recovery code was supplied. <Link to="/forgot-password">Start account recovery.</Link></Notice>}
    {done ? <Notice><strong>Password updated.</strong> Existing sessions have been signed out. <Link to="/sign-in">Sign in with the new password.</Link></Notice> : <form onSubmit={submit} className="card stack"><Field id="new-password" type="password" autoComplete="new-password" label="New password" hint={passwordHint} value={password} onChange={(e) => setPassword(e.target.value)} /><button className="button primary" disabled={!token}>Set new password</button>{message && <Notice tone="danger">{message}</Notice>}</form>}
  </Shell>
}

export function Unavailable() {
  return <Shell><p className="eyebrow">Connection interrupted</p><h1>We could not confirm your session.</h1><p>Your account may still be signed in. Check the service, then reload this page. No session change has been made.</p><button className="button primary" onClick={() => window.location.reload()}>Reload</button></Shell>
}
