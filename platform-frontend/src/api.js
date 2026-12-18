// Same-origin API client. No credentials or identity data are persisted in browser storage.
let csrf = ''
function readCsrfCookie() {
  const prefix = 'urminexus_csrf='
  const entry = document.cookie.split('; ').find((item) => item.startsWith(prefix))
  return entry ? decodeURIComponent(entry.slice(prefix.length)) : ''
}
export class ApiError extends Error {
  constructor(status, code, message) { super(message); this.status = status; this.code = code }
}
export async function api(path, { method = 'GET', body, signal } = {}) {
  const headers = { Accept: 'application/json' }
  if (body !== undefined) headers['Content-Type'] = 'application/json'
  if (method !== 'GET' && method !== 'HEAD') {
    // Browsers hide Set-Cookie from fetch. Read the same-origin token cookie before
    // every unsafe request so session rotation cannot leave a stale header behind.
    csrf = readCsrfCookie() || csrf
    if (csrf) headers['X-CSRFToken'] = csrf
  }
  let response
  try {
    response = await fetch(`/api/${path}`, { method, headers, credentials: 'same-origin', body: body === undefined ? undefined : JSON.stringify(body), signal })
  } catch (error) {
    if (error.name === 'AbortError') throw error
    throw new ApiError(0, 'network', 'We could not reach the service. Your entries are still on this page. Try again.')
  }
  const data = await response.json().catch(() => null)
  if (!response.ok || !data) {
    // Preserve a structured unavailable response for recovery. Other 503 responses
    // remain errors, and no unavailable action is presented as successful.
    const error = new ApiError(response.status, data?.error?.code || 'unavailable', data?.error?.message || 'We could not complete that request. Try again.')
    if (path === 'auth/recovery' && response.status === 503 && data?.delivery === 'unavailable') error.data = data
    throw error
  }
  return data
}
