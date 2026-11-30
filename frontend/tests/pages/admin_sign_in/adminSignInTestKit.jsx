import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, expect, vi } from 'vitest'
import { createMemoryRouter, RouterProvider, useLocation } from 'react-router-dom'
import { onAuthStateChanged, signInWithEmailAndPassword, signOut } from 'firebase/auth'
import { AuthProvider } from '../../../src/context/AuthProvider.jsx'
import { useAuth } from '../../../src/hooks/useAuth.js'
import { auth } from '../../../src/lib/firebase.js'
import { apiRequest, ApiRequestError } from '../../../src/lib/apiClient.js'
import { ForgotPasswordPage } from '../../../src/pages/auth/ForgotPasswordPage.jsx'
import AdminSignInPage from '../../../src/pages/admin/sign-in/AdminSignInPage.jsx'
import AdminAccessProvider from '../../../src/pages/admin/shared/AdminAccessProvider.jsx'
import AdminWorkspaceShell from '../../../src/pages/admin/shared/AdminWorkspaceShell.jsx'
import { RequireAdmin } from '../../../src/routes/RouteGuards.jsx'
import { checkBackendAnswer } from '../../backendFields.js'
import fields from './backend_fields.json'

vi.mock('firebase/auth', async (original) => ({ ...(await original()), onAuthStateChanged: vi.fn(), signInWithEmailAndPassword: vi.fn(), signOut: vi.fn() }))
vi.mock('../../../src/lib/firebase.js', () => ({ auth: { currentUser: null }, ensureAuthPersistence: vi.fn().mockResolvedValue(undefined) }))
vi.mock('../../../src/lib/apiClient.js', async (original) => ({ ...(await original()), apiRequest: vi.fn() }))
vi.mock('../../../src/components/app/AppNav.jsx', () => ({ default: () => null }))

export const USER_ID = '00000000-0000-4000-8000-000000000261'
export const NOW = '2026-06-15T17:00:00Z'

// GET /auth/me as the backend sends it for the signed-in account.
export function account(overrides = {}) {
  return { id: USER_ID, role: 'admin', email: 'staff@example.test', email_verified_at: NOW,
    phone: null, first_name: 'Taylor', last_name: 'Staff', date_of_birth: '1990-01-01',
    profile_photo_url: null, home_city: null, home_state: null, account_status: 'active',
    hosting_status: 'not_eligible', member_since: NOW, ...overrides }
}

// GET /admin/me as the backend sends it for an active, verified admin.
export function adminAccess() {
  return { user_id: USER_ID, role: 'admin', account_status: 'active', role_updated_at: NOW }
}

export function firebaseUser(uid = 'synthetic-f26-staff') {
  return { uid, email: 'staff@example.test', displayName: null, emailVerified: true, getIdToken: vi.fn().mockResolvedValue(`synthetic-${uid}`) }
}

// The backend's error answers: the detail becomes the message, and each status
// has its own code.
const STATUS_CODES = { 401: 'AUTH.UNAUTHENTICATED', 403: 'AUTH.FORBIDDEN', 404: 'API.NOT_FOUND', 503: 'API.SERVICE_UNAVAILABLE' }
export function error(detail, status) {
  return new ApiRequestError(detail, { code: STATUS_CODES[status] || '', detail, status })
}
// What the access check answers for each kind of account it refuses.
export const REFUSED = {
  player: () => error('Admin access required.', 403),
  suspended: () => error('Active account required.', 403),
  pendingDeletion: () => error('User not found.', 404),
  unverified: () => error('Verified email required.', 403),
  firebaseUnavailable: () => error('Firebase authentication is unavailable.', 503),
}
export function firebaseError(code) { return Object.assign(new Error(code), { code }) }

export const server = {}
let onUser
export const sdkEmail = signInWithEmailAndPassword
export const sdkSignOut = signOut
export const http = apiRequest

export function fakeApi(path) {
  if (path === '/auth/me') {
    if (server.accountError) return Promise.reject(server.accountError)
    if (!server.account) return Promise.reject(error('User not found.', 404))
    return Promise.resolve(server.account)
  }
  if (path === '/admin/me') {
    if (server.adminError) return Promise.reject(server.adminError)
    if (server.adminAnswer) return server.adminAnswer.promise
    return Promise.resolve(adminAccess())
  }
  return Promise.reject(error(`Unexpected GET ${path}`, 500))
}

beforeEach(() => {
  window.localStorage.clear()
  vi.stubGlobal('scrollTo', vi.fn())
  Object.keys(server).forEach((key) => delete server[key])
  server.account = account()
  auth.currentUser = null
  vi.mocked(onAuthStateChanged).mockImplementation((_auth, callback) => { onUser = callback; queueMicrotask(() => callback(auth.currentUser)); return () => { onUser = () => {} } })
  vi.mocked(sdkEmail).mockImplementation(async () => { const user = firebaseUser(); auth.currentUser = user; onUser(user); return { user } })
  vi.mocked(sdkSignOut).mockImplementation(async () => { auth.currentUser = null; onUser(null) })
  vi.mocked(http).mockImplementation(fakeApi)
})
afterEach(() => {
  vi.mocked(http).mock.calls.forEach(([path, options], index) => {
    const result = vi.mocked(http).mock.settledResults[index]
    if (result?.type === 'fulfilled') checkBackendAnswer(fields, `${options?.method || 'GET'} ${path}`, result.value)
  })
})

// Admin Sign In only sends staff to an address; each admin page keeps its own
// tests. This placeholder shows where navigation landed.
function AdminPage() { const location = useLocation(); return <h1>Admin page {location.pathname}{location.search}</h1> }
function OtherPage() { const location = useLocation(); return <h1>Other page {location.pathname}</h1> }
function Session() { const { appUser, isLoading } = useAuth(); return <output aria-label="Current account">{isLoading ? 'Loading' : appUser?.email || 'Signed out'}</output> }

// The admin routes are wrapped the way routes/AppRoutes.jsx wraps them.
export function renderAdminSignIn({ path = '/admin/sign-in', state, initialUser = null } = {}) {
  auth.currentUser = initialUser
  const [pathname, search = ''] = path.split('?')
  const routes = [
    { path: '/admin/sign-in', element: <AdminSignInPage /> },
    { path: '/forgot-password', element: <ForgotPasswordPage /> },
    {
      path: '/admin',
      element: <AdminAccessProvider><RequireAdmin><AdminWorkspaceShell /></RequireAdmin></AdminAccessProvider>,
      children: [{ path: '*', element: <RequireAdmin><AdminPage /></RequireAdmin> }],
    },
    { path: '*', element: <OtherPage /> },
  ]
  const router = createMemoryRouter(routes, { initialEntries: [{ pathname, search: search ? `?${search}` : '', state }] })
  render(<AuthProvider><RouterProvider router={router} /><Session /></AuthProvider>)
  return router
}

export async function ready() { await waitFor(() => expect(screen.getByRole('button', { name: 'Sign In' })).toBeEnabled()) }
export async function signIn({ email = 'staff@example.test', password = 'synthetic-pass-1' } = {}) {
  const user = userEvent.setup()
  await ready()
  if (email) await user.type(screen.getByLabelText('Email'), email)
  if (password) await user.type(screen.getByLabelText(/^Password/, { selector: 'input' }), password)
  await user.click(screen.getByRole('button', { name: 'Sign In' }))
  return user
}
export async function at(router, path) { await waitFor(() => expect(`${router.state.location.pathname}${router.state.location.search}`).toBe(path)) }
export function deferred() { let resolve; const promise = new Promise((yes) => { resolve = yes }); return { promise, resolve } }
export function adminChecks() { return vi.mocked(http).mock.calls.filter(([path]) => path === '/admin/me').length }
