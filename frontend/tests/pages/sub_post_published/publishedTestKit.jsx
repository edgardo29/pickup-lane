import { useSyncExternalStore } from 'react'
import userEvent from '@testing-library/user-event'
import { act, render } from '@testing-library/react'
import { createMemoryRouter, RouterProvider } from 'react-router-dom'
import { afterEach, beforeEach, vi } from 'vitest'
import { useAuth } from '../../../src/hooks/useAuth.js'
import { apiRequest, ApiRequestError } from '../../../src/lib/apiClient.js'
import { AppRoutes } from '../../../src/routes/AppRoutes.jsx'
import { checkBackendAnswer } from '../../backendFields.js'
import fields from './backend_fields.json'

vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))
vi.mock('../../../src/lib/firebase.js', () => ({
  auth: { currentUser: null }, googleProvider: {}, ensureAuthPersistence: vi.fn(),
}))
vi.mock('../../../src/lib/apiClient.js', async original => ({
  ...(await original()), apiRequest: vi.fn(),
}))
vi.mock('../../../src/components/app/AppNav.jsx', () => ({ default: () => null }))

export const NOW = '2026-06-15T17:00:00Z'
export const POST = '00000000-0000-4000-8000-000000000001'
export const OWNER = '00000000-0000-4000-8000-000000000002'
export const PLAYER = '00000000-0000-4000-8000-000000000003'
export const NEED = '00000000-0000-4000-8000-000000000005'
export const KEEPER = '00000000-0000-4000-8000-000000000006'
export const PATH = `/need-a-sub/posts/${POST}`
export const DETAIL = 'GET /need-a-sub/posts/{sub_post_id}'
export const state = {}
let auth
const authListeners = new Set()
function useTestAuth() {
  return useSyncExternalStore(listener => {
    authListeners.add(listener)
    return () => authListeners.delete(listener)
  }, () => auth)
}
function updateAuth() {
  vi.mocked(useAuth).mockImplementation(useTestAuth)
  authListeners.forEach(listener => listener())
}

export function need(extra = {}) {
  return {
    id: NEED,
    sub_post_id: POST,
    position_label: 'field_player',
    player_group: 'open',
    spots_needed: 1,
    sort_order: 0,
    pending_count: 0,
    confirmed_count: 0,
    sub_waitlist_count: 0,
    created_at: NOW,
    updated_at: NOW,
    ...extra
  };
}
export function post(extra = {}) {
  const result = {
    id: POST,
    owner_user_id: OWNER,
    post_status: 'active',
    public_visibility_status: 'visible',
    sport_type: 'soccer',
    format_label: '7v7',
    environment_type: 'outdoor',
    skill_level: 'intermediate',
    game_player_group: 'coed',
    team_name: null,
    starts_at: '2026-06-17T23:00:00Z',
    ends_at: '2026-06-18T01:00:00Z',
    timezone: 'America/Chicago',
    location_name: 'Harrison Park',
    address_line_1: '1824 S Wood St',
    city: 'Chicago',
    state: 'IL',
    postal_code: '60608',
    country_code: 'US',
    neighborhood: null,
    subs_needed: 2,
    price_due_at_venue_cents: 800,
    currency: 'USD',
    payment_note: null,
    notes: 'Bring a dark shirt.',
    expires_at: '2026-06-17T23:00:00Z',
    filled_at: null,
    canceled_at: null,
    canceled_by_user_id: null,
    cancel_reason: null,
    removed_at: null,
    removed_by_user_id: null,
    remove_reason: null,
    created_at: NOW,
    updated_at: NOW,
    pending_count: 0,
    confirmed_count: 0,
    sub_waitlist_count: 0,
    positions: [need(), need({
      id: KEEPER,
      position_label: 'goalkeeper',
      sort_order: 1
    })],
    ...extra
  };
  if (extra.id && extra.id !== POST && !extra.positions) result.positions = result.positions.map((position, index) => ({
    ...position,
    sub_post_id: result.id,
    id: `00000000-0000-4000-8000-${String(900 + index).padStart(12, '0')}`
  }));
  return result;
}
export function signIn(extra = {}) {
  auth = {
    appUser: {
      id: PLAYER,
      first_name: 'Jordan',
      last_name: 'Player',
      email: 'player@example.test',
      role: 'player',
      account_status: 'active',
      hosting_status: 'not_eligible',
      date_of_birth: '1990-01-01',
      email_verified_at: NOW,
      ...extra
    },
    currentUser: {
      uid: extra.id || PLAYER,
      getIdToken: vi.fn().mockResolvedValue(`synthetic-${extra.id || PLAYER}`)
    },
    isLoading: false
  };
  updateAuth();
  return auth;
}
export function owner(extra = {}) {
  return signIn({
    id: OWNER,
    first_name: 'Taylor',
    last_name: 'Owner',
    email: 'owner@example.test',
    ...extra
  });
}
export function signOut() {
  auth = { appUser: null, currentUser: null, isLoading: false }
  updateAuth()
}
export const user = () => userEvent.setup()

export function deferred() {
  let resolve, reject;
  const promise = new Promise((yes, no) => {
    resolve = yes;
    reject = no;
  });
  return {
    promise,
    resolve,
    reject
  };
}
export async function settle(d, value, reject = false) {
  await act(async () => d[reject ? 'reject' : 'resolve'](value));
}

export function error(message, status) {
  return new ApiRequestError(message, {
    status,
    detail: message,
    code: { 401: 'AUTH.UNAUTHENTICATED', 403: 'APP_CHECK.REQUIRED', 404: 'API.NOT_FOUND', 503: 'API.SERVICE_UNAVAILABLE' }[status],
  })
}
function endpoint(path, options = {}) {
  return `${options.method || 'GET'} ${new URL(path, 'http://test.local').pathname.replace(/\/posts\/[^/]+/, '/posts/{sub_post_id}')}`
}
export function requests() {
  return vi.mocked(apiRequest).mock.calls.map(([path, options]) => [path, options?.method || 'GET'])
}
export function count(key) {
  return vi.mocked(apiRequest).mock.calls.filter(([path, options]) => endpoint(path, options) === key).length
}
export function fakeApi(answers = {}) {
  vi.mocked(apiRequest).mockImplementation((path, options = {}) => {
    const key = endpoint(path, options)
    if (key !== DETAIL) throw new Error(`No F23 fake for ${key}`)
    const answer = Object.hasOwn(answers, key) ? answers[key] : state.post
    return answer instanceof Error ? Promise.reject(answer) : Promise.resolve(answer)
  })
}
export function renderPublished(entry) {
  const router = createMemoryRouter([
    { path: '/need-a-sub', element: <h1>Need a Sub</h1> },
    { path: '/sign-in', element: <h1>Sign In</h1> },
    { path: '/need-a-sub/posts/:postId', element: <h1>Post Detail</h1> },
    { path: '*', element: <AppRoutes /> },
  ], { initialEntries: [entry] })
  return { router, ...render(<RouterProvider router={router} />) }
}
beforeEach(() => {
  vi.useFakeTimers({ toFake: ['Date'] })
  vi.setSystemTime(new Date(NOW))
  signIn()
  state.post = post()
  fakeApi()
})
afterEach(() => {
  vi.mocked(apiRequest).mock.calls.forEach(([path, options], index) => {
    const result = vi.mocked(apiRequest).mock.settledResults[index]
    if (result?.type === 'fulfilled') checkBackendAnswer(fields, endpoint(path, options), result.value)
  })
  vi.useRealTimers()
})
