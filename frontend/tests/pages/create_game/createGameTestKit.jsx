import { render, screen } from '@testing-library/react'
import { createMemoryRouter, Navigate, RouterProvider } from 'react-router-dom'
import { afterEach, vi } from 'vitest'
import { useAuth } from '../../../src/hooks/useAuth.js'
import { apiRequest } from '../../../src/lib/apiClient.js'
import CreateGamePage from '../../../src/pages/create-game/CreateGamePage.jsx'
import { RequireActiveAppUser } from '../../../src/routes/RouteGuards.jsx'
import { checkBackendAnswer } from '../../backendFields.js'
import backendFields from './backend_fields.json'

export const HOST_ID = '00000000-0000-4000-8000-000000000003'
export const UID = 'firebase-create-game-host'
export const GAME_ID = '00000000-0000-4000-8000-000000000011'
export const ATTEMPT_ID = '00000000-0000-4000-8000-000000000012'
export const PAYMENT_ID = '00000000-0000-4000-8000-000000000013'
export const CARD_ID = '00000000-0000-4000-8000-000000000014'
export const VENUE_ID = '00000000-0000-4000-8000-000000000015'

export const PUBLISH = 'POST /community-games/publish'
export const PUBLISH_FEE = 'GET /community-games/publish-fee'
export const SAVED_CARDS = 'GET /user-payment-methods'
export const ATTEMPT = 'GET /community-games/publish-attempts/{attempt_id}'

// Sign in as an active, verified host; pass fields to change the account.
export function signIn(appUser = {}) {
  const auth = {
    appUser: {
      id: HOST_ID, first_name: 'Test', last_name: 'Host', date_of_birth: '1990-01-01',
      account_status: 'active', hosting_status: 'eligible',
      email_verified_at: '2026-06-01T18:00:00Z', ...appUser,
    },
    currentUser: { uid: UID, getIdToken: vi.fn().mockResolvedValue('test-token') },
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

export function card(overrides = {}) {
  return {
    id: CARD_ID, user_id: HOST_ID, card_brand: 'visa', card_last4: '4242',
    exp_month: 12, exp_year: 2099, method_status: 'active', is_default: true,
    created_at: '2026-06-01T18:00:00Z', updated_at: '2026-06-01T18:00:00Z', detached_at: null,
    ...overrides,
  }
}

export function waivedFee() {
  return { amount_cents: 0, currency: 'USD', waiver_reason: 'first_game_free' }
}

export function dueFee() {
  return { amount_cents: 499, currency: 'USD', waiver_reason: 'none' }
}

// The game the server returns once a publication completes.
export function publishedGame(overrides = {}) {
  return {
    id: GAME_ID, game_type: 'community', payment_collection_type: 'none',
    publish_status: 'published', game_status: 'active', public_visibility_status: 'visible',
    join_enforcement_status: 'open', title: 'Harrison Park 7v7', description: null,
    venue_id: VENUE_ID, venue_name_snapshot: 'Harrison Park',
    address_snapshot: '1824 S Wood St, Chicago, IL 60608', city_snapshot: 'Chicago',
    state_snapshot: 'IL', neighborhood_snapshot: null, host_user_id: HOST_ID,
    created_by_user_id: HOST_ID, starts_at: '2030-06-20T23:00:00Z',
    ends_at: '2030-06-21T01:00:00Z', starts_on_local: '2030-06-20',
    timezone: 'America/Chicago', sport_type: 'soccer', format_label: '7v7',
    game_player_group: 'coed', skill_level: 'intermediate', environment_type: 'outdoor',
    total_spots: 14, price_per_player_cents: 0, currency: 'USD', allow_guests: true,
    max_guests_per_booking: 2, host_guest_max: 6, waitlist_enabled: true,
    is_chat_enabled: true, policy_mode: 'custom_hosted', custom_rules_text: null,
    custom_cancellation_text: null, game_notes: null, parking_notes: null,
    published_at: '2026-06-15T17:00:00Z', cancelled_at: null, cancelled_by_user_id: null,
    cancellation_source: null, cancel_reason: null, completed_at: null,
    completed_by_user_id: null, created_at: '2026-06-15T17:00:00Z',
    updated_at: '2026-06-15T17:00:00Z', deleted_at: null,
    ...overrides,
  }
}

export function publishedAnswer() {
  return {
    status: 'published', game: publishedGame(), attempt_id: null, payment_id: null,
    attempt_status: null, payment_status: null, stripe_status: null, client_secret: null,
    created_game_id: null, error_message: null,
  }
}

// A paid publication's answer before its fee is confirmed.
export function attemptAnswer(status, overrides = {}) {
  return {
    status, game: null, attempt_id: ATTEMPT_ID, payment_id: PAYMENT_ID,
    attempt_status: status === 'requires_action' ? 'requires_action' : 'processing',
    payment_status: status, stripe_status: status,
    client_secret: status === 'requires_action' ? 'pi_test_secret' : null,
    created_game_id: null, error_message: null, ...overrides,
  }
}

export function attemptStatus(status, overrides = {}) {
  return {
    status, attempt_id: ATTEMPT_ID, payment_id: PAYMENT_ID,
    attempt_status: status === 'published' ? 'succeeded' : 'processing',
    payment_status: status === 'published' ? 'succeeded' : 'processing',
    stripe_status: status === 'published' ? 'succeeded' : 'processing',
    client_secret: null, created_game_id: status === 'published' ? GAME_ID : null,
    game: status === 'published' ? publishedGame() : null, error_message: null,
    ...overrides,
  }
}

function endpointFor(path, method = 'GET') {
  const pathname = new URL(path, 'http://test.local').pathname
  if (/^\/community-games\/publish-attempts\/[^/]+$/.test(pathname)) {
    return `${method} /community-games/publish-attempts/{attempt_id}`
  }
  return `${method} ${pathname}`
}

// Answer each endpoint with a value, an Error to reject with, or a function
// returning either. The defaults are a verified host with a saved card whose
// first publication is free.
export function fakePageApi(answers = {}) {
  const allAnswers = {
    [SAVED_CARDS]: [card()],
    [PUBLISH_FEE]: waivedFee(),
    [PUBLISH]: publishedAnswer(),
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

// Check each resolved fake answer against the response schema saved from the
// real API. Rejected requests have no answer.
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

export function renderCreateGame(initialEntry = '/create-game') {
  const router = createMemoryRouter([
    // The app's own route: Create Game needs an active signed-in account.
    { path: '/create-game', element: <RequireActiveAppUser><CreateGamePage /></RequireActiveAppUser> },
    // The app's own redirect from /games to Browse Games.
    { path: '/games', element: <Navigate to="/games/browse" replace /> },
    { path: '/games/browse', element: <h1>Browse Games</h1> },
    { path: '/games/:gameId', element: <h1>Game Details</h1> },
    { path: '/sign-in', element: <h1>Sign In</h1> },
    { path: '/account-suspended', element: <h1>Account Suspended</h1> },
    { path: '/my-games', element: <h1>My Games</h1> },
  ], { initialEntries: [initialEntry] })
  render(<RouterProvider router={router} />)
  return router
}

// Fill the Game step with a valid 7v7 game and move on.
export async function fillGameStep(user, { price } = {}) {
  await user.selectOptions(await screen.findByRole('combobox', { name: 'Format' }), '7v7')
  await user.selectOptions(screen.getByRole('combobox', { name: 'Player group' }), 'coed')
  await user.selectOptions(screen.getByRole('combobox', { name: 'Skill level' }), 'intermediate')
  await user.selectOptions(screen.getByRole('combobox', { name: 'Indoor or outdoor' }), 'outdoor')
  if (price !== undefined) {
    const priceInput = screen.getByRole('textbox', { name: 'Price per player' })
    await user.clear(priceInput)
    await user.type(priceInput, String(price))
  }
  await user.click(screen.getByRole('button', { name: /^Next: Location/ }))
}

export async function fillLocationStep(user) {
  await user.type(await screen.findByRole('textbox', { name: 'Venue name' }), 'Harrison Park')
  await user.type(screen.getByRole('textbox', { name: 'Street address' }), '1824 S Wood St')
  await user.type(screen.getByRole('textbox', { name: 'City' }), 'Chicago')
  await user.selectOptions(screen.getByRole('combobox', { name: 'State' }), 'IL')
  await user.type(screen.getByRole('textbox', { name: 'ZIP code' }), '60608')
  await user.click(screen.getByRole('button', { name: /^Next: Notes/ }))
}

// Fill every step with a valid free game and open Review.
export async function reachReview(user, { price } = {}) {
  await fillGameStep(user, { price })
  await fillLocationStep(user)
  if (price) {
    await user.type(screen.getByRole('textbox', { name: 'Venmo details' }), '@harrison-host')
  }
  await user.click(screen.getByRole('button', { name: /^Next: Review/ }))
  await screen.findByRole('heading', { name: 'Review your game' })
}
