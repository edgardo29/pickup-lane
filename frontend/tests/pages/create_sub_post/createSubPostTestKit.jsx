// Helpers for Create Sub Post tests: the signed-in state, fake API answers, the
// Need a Sub page with the routes the create panel leads to, and form steps.
//
// Each test file must also mock the API client, the auth hook, and the nav bar:
//   vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
//     ...(await importOriginal()),
//     apiRequest: vi.fn(),
//   }))
//   vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))
//   vi.mock('../../../src/components/app/AppNav.jsx', () => ({ default: () => null }))

import { render, screen } from '@testing-library/react'
import { createMemoryRouter, RouterProvider, useLocation } from 'react-router-dom'
import { afterEach, vi } from 'vitest'
import { useAuth } from '../../../src/hooks/useAuth.js'
import { apiRequest } from '../../../src/lib/apiClient.js'
import NeedASubPage from '../../../src/pages/need-a-sub/NeedASubPage.jsx'
import { checkBackendAnswer } from '../../backendFields.js'
import backendFields from './backend_fields.json'

// Noon in Chicago on Monday 2026-06-15. Tests fake only the clock (Date).
export const NOW = '2026-06-15T17:00:00Z'

export const CARDS = 'GET /need-a-sub/posts/cards'
export const CREATE_POST = 'POST /need-a-sub/posts'

export const OWNER_ID = '00000000-0000-4000-8000-0000000000b1'
export const UID = 'firebase-sub-post-owner'
export const POST_ID = '00000000-0000-4000-8000-0000000000b2'

// Sign in as an active owner with a verified email; pass fields to change it.
export function signIn(appUser = {}) {
  const auth = {
    appUser: {
      id: OWNER_ID, role: 'player', email: 'owner@example.test',
      email_verified_at: '2026-01-02T15:00:00Z', first_name: 'Taylor', last_name: 'Owner',
      date_of_birth: '1990-01-01', account_status: 'active', hosting_status: 'not_eligible',
      ...appUser,
    },
    currentUser: { uid: UID, getIdToken: vi.fn().mockResolvedValue('test-id-token') },
    isLoading: false,
    refreshCurrentUserVerification: vi.fn().mockResolvedValue(null),
    sendCurrentUserVerificationEmail: vi.fn().mockResolvedValue(undefined),
  }
  vi.mocked(useAuth).mockReturnValue(auth)
  return auth
}

export function signOut() {
  vi.mocked(useAuth).mockReturnValue({
    appUser: null, currentUser: null, isLoading: false,
    refreshCurrentUserVerification: vi.fn(), sendCurrentUserVerificationEmail: vi.fn(),
  })
}

export function cardPage(posts = []) {
  return { posts, next_cursor: null, has_more: false, limit: 40 }
}

// One of the owner's cards, as My Posts lists it for the date check.
export function myCard(overrides = {}) {
  return {
    id: '00000000-0000-4000-8000-0000000000b3', post_status: 'active',
    public_visibility_status: 'visible', sport_type: 'soccer', format_label: '7v7',
    environment_type: 'outdoor', skill_level: 'intermediate', game_player_group: 'coed',
    starts_at: '2026-06-18T15:00:00Z', ends_at: '2026-06-18T17:00:00Z',
    timezone: 'America/Chicago', location_name: 'North Park', city: 'Chicago', state: 'IL',
    neighborhood: null, subs_needed: 1, price_due_at_venue_cents: 0, currency: 'USD',
    expires_at: '2026-06-18T15:00:00Z', created_at: '2026-06-14T15:00:00Z',
    updated_at: '2026-06-14T15:00:00Z', positions: [], pending_count: 0,
    confirmed_count: 0, sub_waitlist_count: 0,
    ...overrides,
  }
}

// The post the server returns after creating the post `body` describes.
export function createdPost(body) {
  return {
    ...body,
    id: POST_ID, owner_user_id: OWNER_ID, post_status: 'active',
    public_visibility_status: 'visible', expires_at: body.starts_at,
    filled_at: null, canceled_at: null, canceled_by_user_id: null, cancel_reason: null,
    removed_at: null, removed_by_user_id: null, remove_reason: null,
    created_at: NOW, updated_at: NOW, pending_count: 0, confirmed_count: 0,
    sub_waitlist_count: 0,
    positions: body.positions.map((need, index) => ({
      ...need, id: `00000000-0000-4000-8000-00000000c00${index}`, sub_post_id: POST_ID,
      pending_count: 0, confirmed_count: 0, sub_waitlist_count: 0,
      created_at: NOW, updated_at: NOW,
    })),
  }
}

function endpointFor(path, method = 'GET') {
  const pathname = new URL(path, 'http://test.local').pathname
  return `${method} ${pathname}`
}

// Answer each endpoint with a value, an Error to reject with, or a function
// (path, options) returning either. By default the owner has no post on the
// chosen date and publishing succeeds.
export function fakePageApi(answers = {}) {
  const allAnswers = {
    [CARDS]: cardPage(),
    [CREATE_POST]: (path, options) => createdPost(JSON.parse(options.body)),
    ...answers,
  }
  vi.mocked(apiRequest).mockImplementation((path, options) => {
    const endpoint = endpointFor(path, options?.method || 'GET')
    let answer = allAnswers[endpoint]
    if (typeof answer === 'function') answer = answer(path, options)
    if (answer instanceof Error) return Promise.reject(answer)
    if (answer === undefined) throw new Error(`No fake answer for ${endpoint}`)
    return Promise.resolve(answer)
  })
}

// Check each resolved fake answer against the fields the backend really sends.
// Rejected and still-waiting requests have no answer.
afterEach(() => {
  const mockedRequest = vi.mocked(apiRequest)
  mockedRequest.mock.calls.forEach(([path, options], index) => {
    const result = mockedRequest.mock.settledResults[index]
    if (result?.type === 'fulfilled') {
      checkBackendAnswer(backendFields, endpointFor(path, options?.method || 'GET'), result.value)
    }
  })
})

export function requestCount(endpoint) {
  return vi.mocked(apiRequest).mock.calls.filter(
    ([path, options]) => endpointFor(path, options?.method || 'GET') === endpoint,
  ).length
}

export function sentBody(endpoint) {
  const call = vi.mocked(apiRequest).mock.calls.findLast(
    ([path, options]) => endpointFor(path, options?.method || 'GET') === endpoint,
  )
  return call ? JSON.parse(call[1].body) : null
}

// Shows where Sign In would return the visitor afterward.
function SignInStub() {
  const location = useLocation()
  return <h1>Sign In, then {location.state?.from}</h1>
}

export function renderNeedASub(initialEntry = '/need-a-sub') {
  const router = createMemoryRouter([
    { path: '/need-a-sub', element: <NeedASubPage /> },
    { path: '/need-a-sub/posts/:postId/published', element: <h1>Sub Post Published</h1> },
    { path: '/sign-in', element: <SignInStub /> },
    { path: '/account-suspended', element: <h1>Account Suspended</h1> },
  ], { initialEntries: [initialEntry] })
  render(<RouterProvider router={router} />)
  return router
}

// Open Need a Sub signed in and switch to the create panel.
export async function openCreatePanel(user) {
  const router = renderNeedASub()
  await user.click(await screen.findByRole('button', { name: 'Create Post' }))
  await screen.findByRole('heading', { name: "Let's start with the game" })
  return router
}

// Fill the Game step with a coed 7v7 game on the default date and move on.
export async function fillGameStep(user, { group = 'coed' } = {}) {
  await user.selectOptions(screen.getByRole('combobox', { name: 'Format' }), '7v7')
  await user.selectOptions(screen.getByRole('combobox', { name: 'Indoor/Outdoor' }), 'outdoor')
  await user.selectOptions(screen.getByRole('combobox', { name: 'Skill level' }), 'intermediate')
  await user.selectOptions(screen.getByRole('combobox', { name: 'Player group' }), group)
  await user.click(screen.getByRole('button', { name: /^Next: Subs/ }))
}

// Ask for two Any field players and move on.
export async function fillSubsStep(user) {
  await screen.findByRole('heading', { name: 'Who do you need?' })
  await user.selectOptions(screen.getByRole('combobox', { name: 'Player group' }), 'open')
  await user.selectOptions(screen.getByRole('combobox', { name: 'Spots' }), '2')
  await user.click(screen.getByRole('button', { name: /^Next: Location/ }))
}

export async function fillLocationStep(user) {
  await screen.findByRole('heading', { name: 'Where is the game?' })
  await user.type(screen.getByRole('textbox', { name: 'Venue name' }), 'Harrison Park')
  await user.type(screen.getByRole('textbox', { name: 'Street address' }), '1824 S Wood St')
  await user.type(screen.getByRole('textbox', { name: 'City' }), 'Chicago')
  await user.selectOptions(screen.getByRole('combobox', { name: 'State' }), 'IL')
  await user.type(screen.getByRole('textbox', { name: 'ZIP' }), '60608')
  await user.click(screen.getByRole('button', { name: /^Next: Notes/ }))
}

// Fill every step with a valid post and open Review.
export async function reachReview(user) {
  await fillGameStep(user)
  await fillSubsStep(user)
  await fillLocationStep(user)
  await screen.findByRole('heading', { name: 'Anything else subs should know?' })
  await user.click(screen.getByRole('button', { name: /^Next: Review/ }))
  await screen.findByRole('heading', { name: 'Review your sub post' })
}
