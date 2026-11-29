import { act, render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, expect, vi } from 'vitest'
import { createMemoryRouter, RouterProvider, useLocation } from 'react-router-dom'
import { onAuthStateChanged, signOut, linkWithCredential, reauthenticateWithCredential, reauthenticateWithPopup, signInWithEmailAndPassword } from 'firebase/auth'
import { AuthProvider } from '../../../src/context/AuthProvider.jsx'
import { StepUpProvider } from '../../../src/context/StepUpProvider.jsx'
import { useAuth } from '../../../src/hooks/useAuth.js'
import { auth } from '../../../src/lib/firebase.js'
import { apiRequest, ApiRequestError } from '../../../src/lib/apiClient.js'
import { ProfilePage } from '../../../src/pages/profile/ProfilePage.jsx'
import { EditProfilePage } from '../../../src/pages/profile/EditProfilePage.jsx'
import { SettingsPage } from '../../../src/pages/profile/SettingsPage.jsx'
import AdminSignInPage from '../../../src/pages/admin/sign-in/AdminSignInPage.jsx'
import { RequireAppUser } from '../../../src/routes/RouteGuards.jsx'
import { checkBackendAnswer } from '../../backendFields.js'
import fields from './backend_fields.json'

vi.mock('firebase/auth', async (original) => ({ ...(await original()), onAuthStateChanged: vi.fn(), signOut: vi.fn(), linkWithCredential: vi.fn(), reauthenticateWithCredential: vi.fn(), reauthenticateWithPopup: vi.fn(), signInWithEmailAndPassword: vi.fn() }))
vi.mock('../../../src/lib/firebase.js', () => ({ auth: { currentUser: null }, ensureAuthPersistence: vi.fn().mockResolvedValue(undefined) }))
vi.mock('../../../src/lib/apiClient.js', async (original) => ({ ...(await original()), apiRequest: vi.fn() }))
vi.mock('../../../src/components/app/AppNav.jsx', () => ({ default: () => null }))

export const NOW = '2026-06-15T17:00:00Z'
export const ID = '00000000-0000-4000-8000-000000000012'
export const OTHER = '00000000-0000-4000-8000-000000000013'
export const http = apiRequest
export const sdkSignOut = signOut
export const sdkLink = linkWithCredential
export const sdkReauth = reauthenticateWithPopup
export const firebaseAuth = auth
export const server = {}
let listener

export function account(overrides = {}) {
  return { id: ID, role: 'player', email: 'jordan@example.test', email_verified_at: NOW,
    phone: '+13125550123', first_name: 'Jordan', last_name: 'Player', date_of_birth: '1990-01-01',
    profile_photo_url: null, home_city: 'Chicago', home_state: 'IL', account_status: 'active',
    hosting_status: 'eligible', member_since: '2025-01-02T15:00:00Z', ...overrides }
}
export function settings(overrides = {}) {
  return { user_id: ID, push_notifications_enabled: false, email_notifications_enabled: false,
    sms_notifications_enabled: false, marketing_opt_in: false, location_permission_status: 'unknown',
    selected_city: 'Chicago', selected_state: 'IL', created_at: NOW, updated_at: NOW, ...overrides }
}
export function stats(overrides = {}) {
  return { user_id: ID, games_played_count: 12, games_hosted_completed_count: 3,
    no_show_count: 1, late_cancel_count: 2, host_cancel_count: 0, last_calculated_at: NOW, ...overrides }
}
export function card(overrides = {}) {
  return { id: '00000000-0000-4000-8000-000000000014', user_id: ID, card_brand: 'visa', card_last4: '4242',
    exp_month: 12, exp_year: 2030, is_default: true, method_status: 'active', created_at: NOW, updated_at: NOW, detached_at: null, ...overrides }
}
export function firebaseUser(uid = 'f12-owner', providerIds = ['google.com']) {
  return { uid, email: uid === 'f12-owner' ? 'jordan@example.test' : 'second@example.test',
    emailVerified: true, providerData: providerIds.map((providerId) => ({ providerId })),
    getIdToken: vi.fn().mockResolvedValue(`synthetic:${uid}`), reload: vi.fn().mockResolvedValue(undefined) }
}
export function error(message = 'Please try again.', status = 503, code = '') {
  return new ApiRequestError(message, { status, code: code || ({404:'API.NOT_FOUND',409:'API.CONFLICT',422:'API.VALIDATION_FAILED',503:'API.SERVICE_UNAVAILABLE'})[status] || 'API.HTTP_ERROR' })
}
export function deferred() {
  let resolve, reject
  const promise = new Promise((yes, no) => { resolve = yes; reject = no })
  return { promise, resolve, reject }
}
export async function settle(request, value, rejected = false) { await act(async () => request[rejected ? 'reject' : 'resolve'](value)) }
export async function emit(user) { await act(async () => { auth.currentUser = user; listener?.(user) }) }
export function count(path, method = 'GET') { return vi.mocked(http).mock.calls.filter(([p,o]) => p.split('?')[0] === path && (o?.method || 'GET') === method).length }
export function writes(path) { return vi.mocked(http).mock.calls.filter(([p,o]) => p === path && o?.method === 'PATCH').map(([,o]) => JSON.parse(o.body)) }
export function addSecondAccount() {
  const user = firebaseUser('f12-second')
  server.accounts.set(user.uid, account({ id: OTHER, email: user.email, first_name: 'Second', home_city: 'Evanston' }))
  server.preferences.set(user.uid, settings({ user_id: OTHER, selected_city: 'Evanston' }))
  return user
}

export function fakeApi(path, options = {}) {
  const method = options.method || 'GET'
  const uid = options.headers?.Authorization?.replace('Bearer synthetic:', '')
  const key = `${method} ${path}`
  const body = options.body ? JSON.parse(options.body) : undefined
  const override = server.overrides[key]
  if (override instanceof Error) return Promise.reject(override)
  if (override !== undefined) return Promise.resolve(typeof override === 'function' ? override({ uid, body }) : override)
  const own = server.accounts.get(uid)
  if (!own) return Promise.reject(error('User not found.', 404))
  if (path === '/auth/me' || (path === '/users/me' && method === 'GET')) return Promise.resolve({ ...own })
  if (path === '/users/me' && method === 'PATCH') {
    for (const field of ['first_name', 'last_name']) {
      if (body[field] !== undefined && (!body[field]?.trim() || [...body[field]].length > 100)) return Promise.reject(error('Enter a nonblank name of at most 100 characters.', 422))
    }
    const updated = { ...own, ...body }; server.accounts.set(uid, updated); return Promise.resolve({ ...updated })
  }
  if (path === '/user-settings/me') {
    if (method === 'PATCH') {
      const updated = { ...(server.preferences.get(uid) || settings({ user_id: own.id })), ...body }
      server.preferences.set(uid, updated); return Promise.resolve({ ...updated })
    }
    if (server.absent.has('settings')) return Promise.reject(error('User settings not found.', 404))
    return Promise.resolve({ ...server.preferences.get(uid) })
  }
  if (path === '/user-stats/me') return server.absent.has('stats') ? Promise.reject(error('User stats not found.', 404)) : Promise.resolve(stats({ user_id: own.id }))
  if (path === '/game-credits/balance') return Promise.resolve({ user_id: own.id, currency: 'USD', available_credit_cents: server.absent.has('credits') ? 0 : 1750 })
  if (path === '/user-payment-methods') return Promise.resolve(server.absent.has('cards') ? [] : [card({ user_id: own.id })])
  if (path === '/auth/account' && method === 'DELETE') {
    if (body.confirmation.trim().toLowerCase() !== 'delete') return Promise.reject(error('confirmation must be DELETE.', 422))
    if (!server.recent) return Promise.reject(error('Confirm your identity to continue.', 403, 'AUTH.RECENT_AUTH_REQUIRED'))
    const deleted = account({ ...own, first_name: 'Deleted', last_name: 'User', email: null, email_verified_at: own.email_verified_at,
      phone: null, date_of_birth: null, home_city: null, home_state: null, hosting_status: 'not_eligible', account_status: 'deleted' })
    server.accounts.set(uid, deleted); return Promise.resolve({ ...deleted })
  }
  return Promise.reject(error(`Unexpected ${key}`, 500))
}

beforeEach(() => {
  vi.useFakeTimers({ toFake: ['Date'] }); vi.setSystemTime(new Date(NOW))
  vi.stubGlobal('scrollTo', vi.fn())
  Object.keys(server).forEach((key) => delete server[key])
  server.accounts = new Map([['f12-owner', account()]])
  server.preferences = new Map([['f12-owner', settings()]])
  server.overrides = {}; server.absent = new Set(); server.recent = false
  auth.currentUser = null
  vi.mocked(onAuthStateChanged).mockImplementation((_auth, callback) => { listener = callback; queueMicrotask(() => callback(auth.currentUser)); return () => { listener = null } })
  vi.mocked(http).mockImplementation(fakeApi)
  vi.mocked(signOut).mockImplementation(async () => { auth.currentUser = null; listener?.(null) })
  vi.mocked(reauthenticateWithPopup).mockImplementation(async () => { server.recent = true })
  vi.mocked(reauthenticateWithCredential).mockImplementation(async () => { server.recent = true })
  vi.mocked(signInWithEmailAndPassword).mockImplementation(async () => { const user = firebaseUser('f12-owner', ['password']); auth.currentUser = user; listener?.(user); return { user } })
  vi.mocked(linkWithCredential).mockImplementation(async (user) => { user.providerData = [...user.providerData, { providerId: 'password' }]; return { user } })
})
afterEach(() => {
  vi.mocked(http).mock.calls.forEach(([path, options], index) => {
    const result = vi.mocked(http).mock.settledResults[index]
    if (result?.type === 'fulfilled') checkBackendAnswer(fields, `${options?.method || 'GET'} ${path.split('?')[0]}`, result.value)
  })
})
function Destination() { const location = useLocation(); return <h1>Destination {location.pathname}</h1> }
function Session() { const { appUser } = useAuth(); return <output aria-label="Current account">{appUser?.email || 'Signed out'}</output> }
export function renderProfile({ path = '/profile', user = firebaseUser() } = {}) {
  auth.currentUser = user
  const router = createMemoryRouter([
    { path: '/admin/sign-in', element: <AdminSignInPage /> },
    { path: '/profile', element: <ProfilePage /> },
    { path: '/profile/edit', element: <EditProfilePage /> },
    { path: '/settings', element: <RequireAppUser><SettingsPage /></RequireAppUser> },
    { path: '*', element: <Destination /> },
  ], { initialEntries: [path] })
  router.view = render(<AuthProvider><StepUpProvider><RouterProvider router={router} /><Session /></StepUpProvider></AuthProvider>)
  return router
}
export async function ready() { await screen.findByRole('button', { name: 'Edit profile' }) }
export async function at(router, path) { await waitFor(() => expect(router.state.location.pathname).toBe(path)) }
export async function go(router, path) { await act(async () => router.navigate(path)) }
export async function openEdit() { await ready(); await userEvent.setup().click(screen.getByRole('button', { name: 'Edit profile' })); return userEvent.setup() }
export async function fillEdit(values = { 'First name': 'Updated', 'Home city': 'Evanston' }) {
  const user = userEvent.setup()
  for (const [label,value] of Object.entries(values)) { const input = screen.getByLabelText(label); await user.clear(input); if (value) await user.type(input, value) }
  return user
}
export async function submitEdit() { await userEvent.setup().click(screen.getByRole('button', { name: 'Save changes' })) }
export async function openNotifications() { await ready(); await userEvent.setup().click(screen.getByRole('button', { name: /^Notifications/ })) }
export async function openPassword() { await ready(); await userEvent.setup().click(screen.getByRole('button', { name: /^Add Password/ })) }
export async function fillPassword(password = 'Password!12', confirmation = password) {
  const user = userEvent.setup()
  await user.type(screen.getByLabelText('New password'), password)
  await user.type(screen.getByLabelText('Confirm password'), confirmation)
}
export async function confirmIdentity() { await userEvent.setup().click(await screen.findByRole('button', { name: 'Continue with Google' })) }
export async function openDelete(text = 'delete') {
  await ready(); const user = userEvent.setup(); await user.click(screen.getByRole('button', { name: /^Delete Account/ }))
  if (text) await user.type(screen.getByLabelText(/Type/), text)
}
export async function submitDelete() { await userEvent.setup().click(screen.getByRole('button', { name: 'Delete account', exact: true })) }
