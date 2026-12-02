import { useSyncExternalStore } from 'react'
import { act, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { createMemoryRouter, RouterProvider } from 'react-router-dom'
import { afterEach, beforeEach, vi } from 'vitest'
import { useAuth } from '../../../src/hooks/useAuth.js'
import { apiRequest, ApiRequestError } from '../../../src/lib/apiClient.js'
import { AppRoutes } from '../../../src/routes/AppRoutes.jsx'
import NeedASubDetailPage from '../../../src/pages/need-a-sub/NeedASubDetailPage.jsx'
import { checkBackendAnswer } from '../../backendFields.js'
import fields from './backend_fields.json'
vi.mock('../../../src/hooks/useAuth.js', () => ({
  useAuth: vi.fn()
}))
vi.mock('../../../src/lib/firebase.js', () => ({
  auth: {
    currentUser: null
  },
  googleProvider: {},
  ensureAuthPersistence: vi.fn()
}))
vi.mock('../../../src/lib/apiClient.js', async original => ({
  ...(await original()),
  apiRequest: vi.fn()
}))
vi.mock('../../../src/components/app/AppNav.jsx', () => ({
  default: () => null
}))
export const OWNER_ID = '00000000-0000-4000-8000-0000000000d1'
export const POST_ID = '00000000-0000-4000-8000-0000000000d2'
export const PATH = `/need-a-sub/posts/${POST_ID}`
export const LOAD_POST = 'GET /need-a-sub/posts/{sub_post_id}'
export const SAVE_POST = 'PATCH /need-a-sub/posts/{sub_post_id}'
export const state = {}
let auth
const listeners = new Set()
function useTestAuth() {
  return useSyncExternalStore(listener => {
    listeners.add(listener)
    return () => listeners.delete(listener)
  }, () => auth)
}
export function signIn(extra = {}) {
  const id = extra.id || OWNER_ID
  auth = {
    appUser: {
      id,
      role: 'player',
      email: 'owner@example.test',
      email_verified_at: '2026-01-02T15:00:00Z',
      first_name: 'Taylor',
      last_name: 'Owner',
      date_of_birth: '1990-01-01',
      account_status: 'active',
      hosting_status: 'not_eligible',
      ...extra
    },
    currentUser: {
      uid: id,
      getIdToken: vi.fn().mockResolvedValue('synthetic-edit-token')
    },
    isLoading: false
  }
  vi.mocked(useAuth).mockImplementation(useTestAuth)
  listeners.forEach(listener => listener())
}
export function signOut() {
  auth = {
    appUser: null,
    currentUser: null,
    isLoading: false
  }
  vi.mocked(useAuth).mockImplementation(useTestAuth)
  listeners.forEach(listener => listener())
}
export function post(overrides = {}) {
  return {
    id: POST_ID,
    owner_user_id: OWNER_ID,
    post_status: 'active',
    public_visibility_status: 'visible',
    sport_type: 'soccer',
    format_label: '7v7',
    environment_type: 'outdoor',
    skill_level: 'intermediate',
    game_player_group: 'coed',
    team_name: null,
    starts_at: '2026-06-19T00:00:00Z',
    ends_at: '2026-06-19T02:00:00Z',
    timezone: 'America/Chicago',
    location_name: 'Harrison Park',
    address_line_1: '1824 S Wood St',
    city: 'Chicago',
    state: 'IL',
    postal_code: '60608',
    country_code: 'US',
    neighborhood: null,
    subs_needed: 2,
    price_due_at_venue_cents: 0,
    currency: 'USD',
    payment_note: null,
    notes: null,
    expires_at: '2026-06-19T00:00:00Z',
    filled_at: null,
    canceled_at: null,
    canceled_by_user_id: null,
    cancel_reason: null,
    removed_at: null,
    removed_by_user_id: null,
    remove_reason: null,
    created_at: '2026-06-14T15:00:00Z',
    updated_at: '2026-06-14T15:00:00Z',
    positions: [{
      id: '00000000-0000-4000-8000-0000000000d3',
      sub_post_id: POST_ID,
      position_label: 'field_player',
      player_group: 'open',
      spots_needed: 2,
      sort_order: 0,
      pending_count: 0,
      confirmed_count: 0,
      sub_waitlist_count: 0,
      created_at: '2026-06-14T15:00:00Z',
      updated_at: '2026-06-14T15:00:00Z'
    }],
    pending_count: 0,
    confirmed_count: 0,
    sub_waitlist_count: 0,
    ...overrides
  }
}
export const user = () => userEvent.setup()
export function error(message, status) {
  return new ApiRequestError(message, {
    status,
    detail: message,
    code: {
      400: 'API.BAD_REQUEST',
      401: 'AUTH.UNAUTHENTICATED',
      403: 'AUTH.FORBIDDEN',
      404: 'API.NOT_FOUND',
      409: 'API.CONFLICT',
      422: 'API.VALIDATION_FAILED',
      500: 'API.UNEXPECTED',
      503: 'API.SERVICE_UNAVAILABLE'
    }[status]
  })
}
function endpoint(path, options = {}) {
  return `${options.method || 'GET'} ${new URL(path, 'http://test.local').pathname.replace(/\/posts\/[^/]+/, '/posts/{sub_post_id}')}`
}
export function requests() {
  return vi.mocked(apiRequest).mock.calls.map(([path, options]) => [path, options?.method || 'GET'])
}
export function sentBody(key = SAVE_POST) {
  const call = vi.mocked(apiRequest).mock.calls.findLast(([path, options]) => endpoint(path, options) === key)
  return call ? JSON.parse(call[1].body) : null
}
function withPositionTotals(value) {
  return {
    ...value,
    subs_needed: value.positions.reduce((sum, need) => sum + need.spots_needed, 0),
    ...Object.fromEntries(['pending_count', 'confirmed_count', 'sub_waitlist_count'].map(key => [
      key, value.positions.reduce((sum, need) => sum + need[key], 0),
    ])),
  }
}

export function fakePageApi(loaded = post(), answers = {}) {
  state.post = withPositionTotals(loaded)
  vi.mocked(apiRequest).mockImplementation(async (path, options = {}) => {
    const key = endpoint(path, options)
    if (Object.hasOwn(answers, key)) {
      const value = typeof answers[key] === 'function' ? answers[key](path, options) : answers[key]
      if (value instanceof Error) {
        throw value
      }
      return value
    }
    if (key === LOAD_POST) {
      return state.post
    }
    if (key === SAVE_POST) {
      const {
        positions,
        ...saved
      } = JSON.parse(options.body)
      const needs = (positions || state.post.positions).map((need, index) => {
        const old = state.post.positions.find(p => p.position_label === need.position_label && p.player_group === need.player_group)
        return {
          ...(old || state.post.positions[0]),
          ...need,
          id: old?.id || `00000000-0000-4000-8000-${String(900 + index).padStart(12, '0')}`,
          sort_order: index,
          pending_count: old?.pending_count || 0,
          confirmed_count: old?.confirmed_count || 0,
          sub_waitlist_count: old?.sub_waitlist_count || 0
        }
      })
      state.post = withPositionTotals({
        ...state.post,
        ...saved,
        positions: needs,
      })
      return state.post
    }
    if (key === 'GET /need-a-sub/posts/{sub_post_id}/requests' || key === 'GET /need-a-sub/my-requests') {
      return []
    }
    if (key === 'GET /need-a-sub/posts/{sub_post_id}/chat') {
      throw error('Need a Sub chat not found.', 404)
    }
    throw new Error(`No F24 fake for ${key}`)
  })
}
export function renderEditSubPost(entry = `${PATH}/edit`, {
  detail = false
} = {}) {
  const router = createMemoryRouter([{
    path: '/sign-in',
    element: <h1>Sign In</h1>
  }, {
    path: '/away',
    element: <h1>Other page</h1>
  }, ...(detail ? [{
    path: '/need-a-sub/posts/:postId',
    element: <NeedASubDetailPage />
  }] : [{
    path: '/need-a-sub/posts/:postId',
    element: <h1>Post Detail</h1>
  }]), {
    path: '*',
    element: <AppRoutes />
  }], {
    initialEntries: [entry]
  })
  render(<RouterProvider router={router} />)
  return router
}
export async function goTo(user, step) {
  const heading = {
    Subs: 'Update the sub needs',
    Location: 'Update the location',
    Notes: 'Update notes and payment',
    Review: 'Review your changes'
  }[step]
  for (let i = 0; i < 5 && !screen.queryByRole('heading', {
    name: heading
  }); i++) {
    await user.click(await screen.findByRole('button', {
      name: /^Next:/
    }))
  }
  await screen.findByRole('heading', {
    name: heading
  })
}
export const goToReview = user => goTo(user, 'Review')
export async function replace(user, label, value) {
  const input = await screen.findByLabelText(label === 'Notes (optional)' ? /Notes \(optional\)/ : label)
  await user.clear(input)
  if (value) {
    await user.type(input, value)
  }
}
export function deferred() {
  let resolve, reject
  const promise = new Promise((yes, no) => {
    resolve = yes
    reject = no
  })
  return {
    promise,
    resolve,
    reject
  }
}
export async function settle(d, value, fail = false) {
  await act(async () => d[fail ? 'reject' : 'resolve'](value))
}
beforeEach(() => {
  vi.useFakeTimers({
    toFake: ['Date']
  })
  vi.setSystemTime(new Date('2026-06-15T17:00:00Z'))
  signIn()
  fakePageApi()
})
afterEach(() => {
  vi.mocked(apiRequest).mock.calls.forEach(([path, options], index) => {
    const result = vi.mocked(apiRequest).mock.settledResults[index]
    if (result?.type === 'fulfilled') {
      checkBackendAnswer(fields, endpoint(path, options), result.value)
    }
  })
  vi.useRealTimers()
})
