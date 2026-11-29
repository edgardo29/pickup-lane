import { act, render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, expect, vi } from 'vitest'
import { createMemoryRouter, RouterProvider, useLocation } from 'react-router-dom'
import { beforeAuthStateChanged, onAuthStateChanged, signInWithPopup, createUserWithEmailAndPassword, signInWithEmailAndPassword, signOut } from 'firebase/auth'
import { AuthProvider } from '../../../src/context/AuthProvider.jsx'
import { useAuth } from '../../../src/hooks/useAuth.js'
import { auth } from '../../../src/lib/firebase.js'
import { apiRequest, ApiRequestError } from '../../../src/lib/apiClient.js'
import { CreateAccountPage } from '../../../src/pages/auth/CreateAccountPage.jsx'
import { FinishProfilePage } from '../../../src/pages/auth/FinishProfilePage.jsx'
import { SignInPage } from '../../../src/pages/auth/SignInPage.jsx'
import { RedirectSignedIn, SignupFlow } from '../../../src/routes/RouteGuards.jsx'
import { AuthReturnGuard } from '../../../src/routes/AuthReturnGuard.jsx'
import { checkBackendAnswer } from '../../backendFields.js'
import fields from './backend_fields.json'

vi.mock('firebase/auth', async (original) => ({ ...(await original()), beforeAuthStateChanged: vi.fn(), onAuthStateChanged: vi.fn(), signInWithPopup: vi.fn(), createUserWithEmailAndPassword: vi.fn(), signInWithEmailAndPassword: vi.fn(), signOut: vi.fn() }))
vi.mock('../../../src/lib/firebase.js', () => ({ auth: { currentUser: null }, ensureAuthPersistence: vi.fn().mockResolvedValue(undefined) }))
vi.mock('../../../src/lib/apiClient.js', async (original) => ({ ...(await original()), apiRequest: vi.fn() }))
vi.mock('../../../src/components/app/AppNav.jsx', () => ({ default: () => null }))

export const USER_ID = '00000000-0000-4000-8000-000000000011'
export const GAME_ID = '00000000-0000-4000-8000-000000000021'
export const NOW = '2026-06-15T17:00:00Z'
export const POST_ID = '00000000-0000-4000-8000-000000000031'
export const POST_PATH = `/need-a-sub/posts/${POST_ID}`
export const GAME_PATH = `/games/${GAME_ID}?intent=join`
export const EMAIL = 'signup@example.test'
export const PASSWORD = 'synthetic-pass-1'
export function account(overrides = {}) {
  return { id: USER_ID, role: 'player', email: EMAIL, email_verified_at: NOW, phone: null,
    first_name: 'Jordan', last_name: 'Player', date_of_birth: '1990-01-01', profile_photo_url: null,
    home_city: null, home_state: null, account_status: 'active', hosting_status: 'eligible', member_since: NOW, ...overrides }
}
export function unfinished(overrides = {}) { return account({ first_name: null, last_name: null, date_of_birth: null, ...overrides }) }
export function firebaseUser(uid = 'synthetic-f06-user') { return { uid, email: EMAIL, displayName: null, emailVerified: true, getIdToken: vi.fn().mockResolvedValue(`synthetic-${uid}`) } }
export function newEmailUser(uid = 'synthetic-f06-user') { return { ...firebaseUser(uid), emailVerified: false } }
export const server = {}
let onUser
const beforeUser = new Set()
export const sdkGoogle = signInWithPopup
export const sdkCreate = createUserWithEmailAndPassword
export const sdkEmail = signInWithEmailAndPassword
export const sdkSignOut = signOut
export const http = apiRequest
export const firebaseAuth = auth
export function error(message, status = 503) { return new ApiRequestError(message, { status, code: ({ 404: 'API.NOT_FOUND', 409: 'API.CONFLICT', 422: 'API.VALIDATION_FAILED', 502: 'API.HTTP_ERROR', 503: 'API.SERVICE_UNAVAILABLE' })[status] || 'API.UNEXPECTED' }) }
export function firebaseError(code) { return Object.assign(new Error(code), { code }) }
export function deferred() { let resolve, reject; const promise = new Promise((yes, no) => { resolve = yes; reject = no }); return { promise, resolve, reject } }
export async function settle(request, value, reject = false) { await act(async () => request[reject ? 'reject' : 'resolve'](value)) }
async function adoptUser(user) {
  // Firebase awaits blocking callbacks before changing currentUser or notifying observers.
  for (const callback of beforeUser) {
    try { await callback(user) } catch { throw firebaseError('auth/login-blocked') }
  }
  auth.currentUser = user
  if (user) server.firebaseUsers.set(user.uid, user)
  onUser(user)
}
export function credentialWhenReady(request) {
  return request.promise.then(async (credential) => {
    server.identities.add(credential.user.email)
    await adoptUser(credential.user)
    return credential
  })
}
export async function emit(user) { await act(async () => adoptUser(user)) }
export function count(path, method = 'GET') { return vi.mocked(http).mock.calls.filter(([p, o]) => p.split('?')[0] === path && (o?.method || 'GET') === method).length }

export function fakeApi(path, options = {}) {
  const uid = options.headers?.Authorization?.replace('Bearer synthetic-', '')
  if (server.delays?.[path]) return server.delays[path].promise.then((result) => {
    if (path === '/auth/sync-user' || path === '/users/me') server.accounts.set(uid, result)
    if (path === '/auth/unfinished-account') server.accounts.delete(uid)
    return result
  })
  const record = server.accounts.get(uid)
  if (path.startsWith('/auth/email-availability?')) {
    if (server.availabilityError) return Promise.reject(server.availabilityError)
    return Promise.resolve({ email: new URL(path, 'https://test.invalid').searchParams.get('email').trim().toLowerCase(), available: server.available })
  }
  if (path === '/auth/me') {
    if (server.accountError) return Promise.reject(server.accountError)
    return record ? Promise.resolve({ ...record }) : Promise.reject(error('User not found.', 404))
  }
  if (path === '/auth/sync-user') {
    if (server.syncError) return Promise.reject(server.syncError)
    const identity = server.firebaseUsers.get(uid)
    const result = record || unfinished({ email: identity.email, email_verified_at: identity.emailVerified ? NOW : null, hosting_status: identity.emailVerified ? 'eligible' : 'not_eligible' })
    server.accounts.set(uid, result)
    return Promise.resolve({ ...result })
  }
  if (path === '/users/me') {
    if (server.profileError) return Promise.reject(server.profileError)
    const update = JSON.parse(options.body)
    for (const [field, label] of [['first_name', 'First name'], ['last_name', 'Last name']]) {
      const name = update[field]
      if (name !== undefined && (!name?.trim() || [...name].length > 100)) {
        return Promise.reject(error(`${label}: ${name?.trim() ? 'String should have at most 100 characters' : 'Value error, Enter a nonblank name.'}`, 422))
      }
    }
    const result = { ...record, ...update }; server.accounts.set(uid, result); return Promise.resolve(result)
  }
  if (path === '/auth/unfinished-account') {
    if (server.cleanupError) return Promise.reject(server.cleanupError)
    if (record?.first_name && record.last_name && record.date_of_birth) return Promise.reject(error('Completed accounts must use account deletion.', 409))
    server.accounts.delete(uid); return Promise.resolve(undefined)
  }
  if (path.startsWith('/need-a-sub/posts/')) { if (server.returnError) return Promise.reject(server.returnError); return Promise.resolve(post()) }
  if (path.startsWith('/games/')) {
    if (server.returnError) return Promise.reject(server.returnError)
    return Promise.resolve(game())
  }
  return Promise.reject(error(`Unexpected ${options.method || 'GET'} ${path}`, 500))
}

beforeEach(() => {
  vi.useFakeTimers({ toFake: ['Date'] }); vi.setSystemTime(new Date(NOW))
  window.localStorage.clear(); window.sessionStorage.clear()
  vi.stubGlobal('scrollTo', vi.fn())
  Object.keys(server).forEach((key) => delete server[key])
  server.accounts = new Map()
  server.firebaseUsers = new Map()
  beforeUser.clear()
  vi.mocked(beforeAuthStateChanged).mockImplementation((_auth, callback) => { beforeUser.add(callback); return () => beforeUser.delete(callback) })
  Object.defineProperty(server, 'account', { configurable: true, enumerable: true,
    get: () => server.accounts.get(auth.currentUser?.uid || 'synthetic-f06-user') ?? null,
    set: (value) => { server.accounts.set(auth.currentUser?.uid || 'synthetic-f06-user', value) },
  })
  server.account = null; server.available = true; server.delays = {}; server.identities = new Set(); auth.currentUser = null
  vi.mocked(onAuthStateChanged).mockImplementation((_auth, callback) => { onUser = callback; queueMicrotask(() => callback(auth.currentUser)); return () => { onUser = () => {} } })
  const credential = async () => { const user = firebaseUser(); server.identities.add(user.email); await adoptUser(user); return { user } }
  vi.mocked(sdkGoogle).mockImplementation(credential)
  vi.mocked(sdkEmail).mockImplementation(credential)
  vi.mocked(sdkCreate).mockImplementation(async (_auth, email) => {
    if (server.identities.has(email)) throw firebaseError('auth/email-already-in-use')
    server.identities.add(email)
    const uid = email === EMAIL ? 'synthetic-f06-user' : `synthetic-created-${server.identities.size}`
    const user = { ...newEmailUser(uid), email }
    await adoptUser(user)
    return { user }
  })
  vi.mocked(sdkSignOut).mockImplementation(async () => adoptUser(null))
  vi.mocked(http).mockImplementation(fakeApi)
})
afterEach(() => {
  vi.mocked(http).mock.calls.forEach(([path, options], index) => {
    const result = vi.mocked(http).mock.settledResults[index]
    if (result?.type !== 'fulfilled') return
    if (path === '/auth/unfinished-account') { expect(result.value).toBeUndefined(); return }
    const route = path.startsWith('/games/') ? '/games/{game_id}' : path.startsWith('/need-a-sub/posts/') ? '/need-a-sub/posts/{sub_post_id}' : path.split('?')[0]
    checkBackendAnswer(fields, `${options?.method || 'GET'} ${route}`, result.value)
  })
})
function Destination() { const location = useLocation(); return <h1>Destination {location.pathname}{location.search}</h1> }
function Session() { const { appUser, pendingSignup, isLoading } = useAuth(); return <><output aria-label="Current account">{isLoading ? 'Loading' : appUser?.email || 'Signed out'}</output><output aria-label="Signup draft">{pendingSignup ? 'Pending' : 'Empty'}</output></> }
export function renderSignup({ from, path = '/create-account', initialUser = null } = {}) {
  auth.currentUser = initialUser
  if (initialUser) { server.identities.add(initialUser.email); server.firebaseUsers.set(initialUser.uid, initialUser) }
  const router = createMemoryRouter([
    { element: <SignupFlow />, children: [
      { path: '/create-account', element: <RedirectSignedIn><CreateAccountPage /></RedirectSignedIn> },
      { path: '/finish-profile', element: <FinishProfilePage /> },
    ] },
    { path: '/sign-in', element: <RedirectSignedIn><SignInPage /></RedirectSignedIn> },
    { path: '/need-a-sub/posts/:postId', element: <AuthReturnGuard><Destination /></AuthReturnGuard> },
    { path: '/games/:gameId', element: <AuthReturnGuard><Destination /></AuthReturnGuard> },
    { path: '*', element: <Destination /> },
  ], { initialEntries: [{ pathname: path, state: from === undefined ? undefined : { from } }] })
  const view = render(<AuthProvider><RouterProvider router={router} /><Session /></AuthProvider>)
  router.view = view
  return router
}
export async function ready() { await waitFor(() => expect(screen.getByRole('button', { name: 'Create Account' })).toBeEnabled()) }
export async function enterEmail(email = EMAIL, password = PASSWORD) {
  await ready(); const user = userEvent.setup()
  if (email) await user.type(screen.getByLabelText('Email'), email)
  if (password) await user.type(screen.getByLabelText(/^Password/, { selector: 'input' }), password)
  return user
}
export async function beginEmail(email = EMAIL, password = PASSWORD) { const user = await enterEmail(email, password); await user.click(screen.getByRole('button', { name: 'Create Account' })); return user }
export async function beginGoogle() { await ready(); await userEvent.setup().click(screen.getByRole('button', { name: 'Continue with Google' })) }
export async function at(router, path) { await waitFor(() => expect(`${router.state.location.pathname}${router.state.location.search}`).toBe(path)) }
export async function go(router, path) { await act(async () => router.navigate(path)) }

function game() {
  return { id: GAME_ID, game_type: 'official', payment_collection_type: 'in_app', publish_status: 'published', game_status: 'active', public_visibility_status: 'visible', join_enforcement_status: 'open', title: 'Evening Pickup', description: null,
    venue_id: '00000000-0000-4000-8000-000000000022', venue_name_snapshot: 'Central Field', address_snapshot: '100 Main St', city_snapshot: 'Chicago', state_snapshot: 'IL', neighborhood_snapshot: null,
    starts_at: '2026-06-15T23:00:00Z', ends_at: '2026-06-16T00:00:00Z', starts_on_local: '2026-06-15', timezone: 'America/Chicago', format_label: '7v7', game_player_group: 'coed', skill_level: 'all', environment_type: 'outdoor', total_spots: 14, price_per_player_cents: 1000, currency: 'USD', allow_guests: true, max_guests_per_booking: 2, waitlist_enabled: true, is_chat_enabled: true, custom_rules_text: null, custom_cancellation_text: null, game_notes: null, parking_notes: null, cancelled_at: null, cancel_reason: null, host_guest_max: 0, host_user_id: null, roster_counts: { occupied_spots: 0, spots_remaining: 14, waitlist_count: 0 } }
}

export async function openProfile(method = 'email', { from, existing, displayName } = {}) {
  if (method === 'restored') server.account = existing ?? unfinished()
  const router = renderSignup({ from, path: method === 'restored' ? '/finish-profile' : '/create-account', initialUser: method === 'restored' ? { ...firebaseUser(), displayName: displayName ?? null } : null })
  if (method === 'email') await beginEmail()
  else if (method === 'google') await beginGoogle()
  await at(router, '/finish-profile')
  await screen.findByLabelText('First Name')
  await waitFor(() => expect(screen.getByLabelText('First Name')).toBeEnabled())
  await act(async () => {})
  return router
}
export async function fill({ first = 'Jordan', last = 'Player', birthday = '1990-01-01' } = {}) {
  const user = userEvent.setup()
  await screen.findByLabelText('First Name')
  await waitFor(() => expect(screen.getByLabelText('First Name')).toBeEnabled())
  for (const [label, value] of [['First Name', first], ['Last Name', last]]) {
    const input = screen.getByLabelText(label); await user.clear(input); if (value) await user.type(input, value)
  }
  const [year, month, day] = birthday.split('-')
  await user.selectOptions(screen.getByLabelText('Birth year'), year || '')
  await user.selectOptions(screen.getByLabelText('Birth month'), month || '')
  await user.selectOptions(screen.getByLabelText('Birth day'), day || '')
  return user
}
export async function save() { await userEvent.setup().click(screen.getByRole('button', { name: 'Continue' })) }
export function retained() {
  expect(screen.getByLabelText('First Name')).toHaveValue('Jordan')
  expect(screen.getByLabelText('Last Name')).toHaveValue('Player')
  expect(screen.getByLabelText('Birth year')).toHaveValue('1990')
  expect(screen.getByLabelText('Birth month')).toHaveValue('01')
  expect(screen.getByLabelText('Birth day')).toHaveValue('01')
}
export function post() {
  return { id: POST_ID, owner_user_id: USER_ID, post_status: 'active', public_visibility_status: 'visible', sport_type: 'soccer', format_label: '7v7', environment_type: 'outdoor', skill_level: 'intermediate', game_player_group: 'coed', team_name: null,
    starts_at: '2026-06-15T23:00:00Z', ends_at: '2026-06-16T00:00:00Z', timezone: 'America/Chicago', location_name: 'Test Field', address_line_1: '200 Test Avenue', city: 'Chicago', state: 'IL', postal_code: '60601', country_code: 'US', neighborhood: null, subs_needed: 1, price_due_at_venue_cents: 0, currency: 'USD', payment_note: null, notes: null, expires_at: '2026-06-15T23:00:00Z', filled_at: null, canceled_at: null, canceled_by_user_id: null, cancel_reason: null, removed_at: null, removed_by_user_id: null, remove_reason: null, created_at: NOW, updated_at: NOW, pending_count: 0, confirmed_count: 0, sub_waitlist_count: 0,
    positions: [{ id: '00000000-0000-4000-8000-000000000032', sub_post_id: POST_ID, position_label: 'field_player', player_group: 'open', spots_needed: 1, sort_order: 0, pending_count: 0, confirmed_count: 0, sub_waitlist_count: 0, created_at: NOW, updated_at: NOW }] }
}
