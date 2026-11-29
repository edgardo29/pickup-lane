// Helpers for Edit Sub Post tests: the signed-in owner, fake API answers, and
// the edit page with the Post Detail route it returns to.
//
// Each test file must also mock the API client, the auth hook, and the nav bar:
//   vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
//     ...(await importOriginal()),
//     apiRequest: vi.fn(),
//   }))
//   vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))
//   vi.mock('../../../src/components/app/AppNav.jsx', () => ({ default: () => null }))

import { render, screen } from '@testing-library/react'
import { createMemoryRouter, RouterProvider } from 'react-router-dom'
import { afterEach, vi } from 'vitest'
import { useAuth } from '../../../src/hooks/useAuth.js'
import { apiRequest } from '../../../src/lib/apiClient.js'
import NeedASubEditPage from '../../../src/pages/need-a-sub/NeedASubEditPage.jsx'
import { checkBackendAnswer } from '../../backendFields.js'
import backendFields from './backend_fields.json'

export const OWNER_ID = '00000000-0000-4000-8000-0000000000d1'
export const POST_ID = '00000000-0000-4000-8000-0000000000d2'

export const LOAD_POST = 'GET /need-a-sub/posts/{sub_post_id}'
export const SAVE_POST = 'PATCH /need-a-sub/posts/{sub_post_id}'

export function signIn() {
  vi.mocked(useAuth).mockReturnValue({
    appUser: {
      id: OWNER_ID, role: 'player', email: 'owner@example.test',
      email_verified_at: '2026-01-02T15:00:00Z', first_name: 'Taylor', last_name: 'Owner',
      date_of_birth: '1990-01-01', account_status: 'active', hosting_status: 'not_eligible',
    },
    currentUser: { uid: 'firebase-edit-owner', getIdToken: vi.fn().mockResolvedValue('test-id-token') },
    isLoading: false,
  })
}

// The owner's active post as the server returns it.
export function post(overrides = {}) {
  return {
    id: POST_ID, owner_user_id: OWNER_ID, post_status: 'active',
    public_visibility_status: 'visible', sport_type: 'soccer', format_label: '7v7',
    environment_type: 'outdoor', skill_level: 'intermediate', game_player_group: 'coed',
    team_name: null, starts_at: '2026-06-19T00:00:00Z', ends_at: '2026-06-19T02:00:00Z',
    timezone: 'America/Chicago', location_name: 'Harrison Park', address_line_1: '1824 S Wood St',
    city: 'Chicago', state: 'IL', postal_code: '60608', country_code: 'US', neighborhood: null,
    subs_needed: 2, price_due_at_venue_cents: 0, currency: 'USD', payment_note: null, notes: null,
    expires_at: '2026-06-19T00:00:00Z', filled_at: null, canceled_at: null,
    canceled_by_user_id: null, cancel_reason: null, removed_at: null, removed_by_user_id: null,
    remove_reason: null, created_at: '2026-06-14T15:00:00Z', updated_at: '2026-06-14T15:00:00Z',
    positions: [{
      id: '00000000-0000-4000-8000-0000000000d3', sub_post_id: POST_ID,
      position_label: 'field_player', player_group: 'open', spots_needed: 2, sort_order: 0,
      pending_count: 0, confirmed_count: 0, sub_waitlist_count: 0,
      created_at: '2026-06-14T15:00:00Z', updated_at: '2026-06-14T15:00:00Z',
    }],
    pending_count: 0, confirmed_count: 0, sub_waitlist_count: 0,
    ...overrides,
  }
}

function endpointFor(path, method = 'GET') {
  const pathname = new URL(path, 'http://test.local').pathname
  if (/^\/need-a-sub\/posts\/[^/]+$/.test(pathname)) return `${method} /need-a-sub/posts/{sub_post_id}`
  return `${method} ${pathname}`
}

// The page loads `loaded`; saving answers with the loaded post and the saved fields.
export function fakePageApi(loaded) {
  vi.mocked(apiRequest).mockImplementation((path, options) => {
    const endpoint = endpointFor(path, options?.method || 'GET')
    if (endpoint === LOAD_POST) return Promise.resolve(loaded)
    if (endpoint === SAVE_POST) {
      const { positions, ...saved } = JSON.parse(options.body)
      return Promise.resolve({ ...loaded, ...saved, positions: loaded.positions.map((need, index) => ({ ...need, ...positions[index] })) })
    }
    throw new Error(`No fake answer for ${endpoint}`)
  })
}

// Check each resolved fake answer against the fields the backend really sends.
afterEach(() => {
  const mockedRequest = vi.mocked(apiRequest)
  mockedRequest.mock.calls.forEach(([path, options], index) => {
    const result = mockedRequest.mock.settledResults[index]
    if (result?.type === 'fulfilled') {
      checkBackendAnswer(backendFields, endpointFor(path, options?.method || 'GET'), result.value)
    }
  })
})

export function sentBody(endpoint) {
  const call = vi.mocked(apiRequest).mock.calls.findLast(
    ([path, options]) => endpointFor(path, options?.method || 'GET') === endpoint,
  )
  return call ? JSON.parse(call[1].body) : null
}

export function renderEditSubPost() {
  const router = createMemoryRouter([
    { path: '/need-a-sub/posts/:postId/edit', element: <NeedASubEditPage /> },
    { path: '/need-a-sub/posts/:postId', element: <h1>Post Detail</h1> },
  ], { initialEntries: [`/need-a-sub/posts/${POST_ID}/edit`] })
  render(<RouterProvider router={router} />)
  return router
}

// Move through every step to Review.
export async function goToReview(user) {
  for (const step of ['Subs', 'Location', 'Notes', 'Review']) {
    await user.click(await screen.findByRole('button', { name: new RegExp(`^Next: ${step}`) }))
  }
}
