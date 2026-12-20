import React, { Suspense, lazy, useEffect } from 'react'
import { BrowserRouter, Routes, Route, Navigate, useLocation } from 'react-router-dom'
import Navbar from './components/Navbar'
import Footer from './components/Footer'
import WhatsAppButton from './components/WhatsAppButton'
import ChatBot from './components/ChatBot'
import PrivateRoute from './components/PrivateRoute'
import TenantWebsite from './pages/TenantWebsite'

const Home = lazy(() => import('./pages/Home'))
const Questionnaire = lazy(() => import('./pages/Questionnaire'))
const Results = lazy(() => import('./pages/Results'))
const Dashboard = lazy(() => import('./pages/Dashboard'))
const Login = lazy(() => import('./pages/Login'))
const StaffManagement = lazy(() => import('./pages/StaffManagement'))
const StudentPortal = lazy(() => import('./pages/StudentPortal'))
const CountryDetail = lazy(() => import('./pages/CountryDetail'))
const ResetPassword = lazy(() => import('./pages/ResetPassword'))
const TenantSettings = lazy(() => import('./pages/TenantSettings'))
const UrmiNexusLanding = lazy(() => import('./pages/UrmiNexusLanding'))
const ConsultancySignup = lazy(() => import('./pages/ConsultancySignup'))
const WebsiteBuilder = lazy(() => import('./pages/WebsiteBuilder'))

function AppChrome({ isTenantHost }) {
  const { pathname } = useLocation()
  if (isTenantHost || pathname === '/' || pathname === '/urminexus' || pathname === '/signup' || pathname.startsWith('/login')) return null
  if (pathname.startsWith('/aiec')) return <><Navbar /><Footer /><WhatsAppButton /><ChatBot /></>
  return null
}

function PageLoader() {
  return <div className="min-h-screen flex items-center justify-center bg-gray-50"><div className="flex flex-col items-center gap-4"><div className="w-10 h-10 border-4 border-primary-600 border-t-transparent rounded-full animate-spin" /><p className="text-sm text-gray-500 font-medium">Loading...</p></div></div>
}

export default function App() {
  const hostname = window.location.hostname.toLowerCase().replace(/\.$/, '')
  const configuredPlatformHosts = (import.meta.env.VITE_PLATFORM_HOSTS || 'localhost,127.0.0.1,aiec-three.vercel.app').split(',').map(value => value.trim().toLowerCase()).filter(Boolean)
  const isUrmiNexusVercelHost = hostname.startsWith('urminexus-platform-') && hostname.endsWith('-sujitapatel787-6509s-projects.vercel.app')
  const isPlatformHost = configuredPlatformHosts.includes(hostname) || isUrmiNexusVercelHost
  const isTenantHost = !isPlatformHost

  useEffect(() => {
    const ping = () => fetch(`${import.meta.env.VITE_API_URL?.replace('/api', '') || 'https://aiec-1.onrender.com'}/`).catch(() => {})
    ping()
    const id = setInterval(ping, 10 * 60 * 1000)
    return () => clearInterval(id)
  }, [])

  return <BrowserRouter>
    <div className="min-h-screen flex flex-col">
      <main className="flex-1">
        <Suspense fallback={<PageLoader />}>
          <Routes>
            {isTenantHost ? <>
              <Route path="/" element={<TenantWebsite />} />
              <Route path="/urminexus" element={<Navigate to="/" replace />} />
              <Route path="/signup" element={<ConsultancySignup />} />
              <Route path="/login" element={<Login />} />
              <Route path="/reset-password/:uidb64/:token" element={<ResetPassword />} />
              <Route path="/dashboard" element={<PrivateRoute allowedRoles={['admin', 'staff']}><Dashboard /></PrivateRoute>} />
              <Route path="/website-builder" element={<PrivateRoute allowedRoles={['admin']}><WebsiteBuilder /></PrivateRoute>} />
              <Route path="/tenant-settings" element={<PrivateRoute allowedRoles={['admin']}><TenantSettings /></PrivateRoute>} />
              <Route path="/staff" element={<PrivateRoute allowedRoles={['admin']}><StaffManagement /></PrivateRoute>} />
              <Route path="/student-portal" element={<PrivateRoute allowedRoles={['student']}><StudentPortal /></PrivateRoute>} />
              <Route path="/apply" element={<Questionnaire />} />
              <Route path="/results/:id" element={<Results />} />
              <Route path="/country/:id" element={<CountryDetail />} />
              <Route path="*" element={<div className="min-h-screen grid place-items-center px-6 text-center"><div><h1 className="text-2xl font-bold text-slate-900">Page not found</h1><p className="mt-2 text-slate-600">This page is not available on this consultancy website.</p></div></div>} />
            </> : <>
              <Route path="/" element={<UrmiNexusLanding />} />
              <Route path="/urminexus" element={<Navigate to="/" replace />} />
              <Route path="/signup" element={<ConsultancySignup />} />
              <Route path="/login" element={<Login />} />
              <Route path="/reset-password/:uidb64/:token" element={<ResetPassword />} />
              <Route path="/dashboard" element={<PrivateRoute allowedRoles={['admin', 'staff']}><Dashboard /></PrivateRoute>} />
              <Route path="/website-builder" element={<PrivateRoute allowedRoles={['admin']}><WebsiteBuilder /></PrivateRoute>} />
              <Route path="/tenant-settings" element={<PrivateRoute allowedRoles={['admin']}><TenantSettings /></PrivateRoute>} />
              <Route path="/staff" element={<PrivateRoute allowedRoles={['admin']}><StaffManagement /></PrivateRoute>} />
              <Route path="/student-portal" element={<PrivateRoute allowedRoles={['student']}><StudentPortal /></PrivateRoute>} />
              <Route path="/aiec" element={<Home />} />
              <Route path="/aiec/apply" element={<Questionnaire />} />
              <Route path="/aiec/login" element={<Login />} />
              <Route path="/site/:slug" element={<TenantWebsite />} />
              <Route path="/apply" element={<Navigate to="/aiec/apply" replace />} />
              <Route path="/results/:id" element={<Results />} />
              <Route path="/country/:id" element={<CountryDetail />} />
              <Route path="*" element={<Navigate to="/" replace />} />
            </>}
          </Routes>
        </Suspense>
      </main>
      <AppChrome isTenantHost={isTenantHost} />
    </div>
  </BrowserRouter>
}
