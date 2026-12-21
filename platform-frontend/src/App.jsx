import { Route, Routes } from 'react-router-dom'
import { AuthProvider, Protected } from './auth'
import { Landing, LocalRecovery, RecoveryRequest, ResetPassword, Shell, SignIn, SignUp, Unavailable, VerifyEmail } from './AuthPages'
import { Onboarding, Workspace, WorkspaceIndex } from './WorkspacePages'
import { PublicSite } from './PublicSite'

export default function App() {
  return <AuthProvider><Routes>
    <Route path="/" element={<Landing />} />
    <Route path="/sign-up" element={<SignUp />} />
    <Route path="/sites/:slug" element={<PublicSite />} />
    <Route path="/sign-in" element={<SignIn />} />
    <Route path="/verify-email" element={<VerifyEmail />} />
    <Route path="/forgot-password" element={<RecoveryRequest />} />
    <Route path="/reset-password" element={<ResetPassword />} />
    <Route path="/local-recovery" element={<LocalRecovery />} />
    <Route path="/unavailable" element={<Unavailable />} />
    <Route element={<Protected verified />}>
      <Route path="/onboarding" element={<Onboarding />} />
      <Route path="/app" element={<WorkspaceIndex />} />
      <Route path="/app/:workspace" element={<Workspace />} />
      <Route path="/app/:workspace/setup" element={<Workspace setup />} />
      <Route path="/app/:workspace/draft" element={<Workspace draft />} />
    </Route>
    <Route path="*" element={<Shell><h1>That page is not available.</h1><p>Check the address or <a href="/">return to UrmiNexus</a>.</p></Shell>} />
  </Routes></AuthProvider>
}
