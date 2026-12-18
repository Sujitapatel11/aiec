import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react'
import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { api } from './api'

const Auth = createContext(null)
export const useAuth = () => useContext(Auth)

export function AuthProvider({ children }) {
  const [state, setState] = useState({ loading: true, account: null, unavailable: false })
  const refresh = useCallback(async () => {
    try {
      const account = await api('account')
      setState({ loading: false, account, unavailable: false })
      return account
    } catch (error) {
      // Only a server-confirmed auth failure clears the session. A transient outage must not
      // silently redirect a signed-in user to sign-in or discard their current form.
      if (error.status === 403 || error.status === 404) setState({ loading: false, account: null, unavailable: false })
      else setState((old) => ({ ...old, loading: false, unavailable: true }))
      return null
    }
  }, [])
  const setAccount = useCallback((account) => setState({ loading: false, account, unavailable: false }), [])
  const value = useMemo(() => ({ ...state, refresh, setAccount }), [state, refresh, setAccount])
  useEffect(() => {
    const controller = new AbortController()
    api('account', { signal: controller.signal }).then((account) => setState({ loading: false, account, unavailable: false }))
      .catch((error) => {
        if (error.name === 'AbortError') return
        if (error.status === 403 || error.status === 404) setState({ loading: false, account: null, unavailable: false })
        else setState({ loading: false, account: null, unavailable: true })
      })
    return () => controller.abort()
  }, [])
  return <Auth.Provider value={value}>{children}</Auth.Provider>
}

export function Protected({ verified = false }) {
  const { loading, account, unavailable } = useAuth()
  const location = useLocation()
  if (loading) return <main className="narrow"><div role="status">Checking your session…</div></main>
  if (!account) return <Navigate to={unavailable ? '/unavailable' : '/sign-in'} state={{ from: location.pathname + location.search }} replace />
  if (verified && !account.verified) return <Navigate to="/verify-email" replace />
  return <Outlet />
}
