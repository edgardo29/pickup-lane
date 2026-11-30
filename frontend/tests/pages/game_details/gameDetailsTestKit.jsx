import { render } from '@testing-library/react'
import { createMemoryRouter, RouterProvider } from 'react-router-dom'
import { afterEach, vi } from 'vitest'
import { useAuth } from '../../../src/hooks/useAuth.js'
import { ApiRequestError, apiRequest } from '../../../src/lib/apiClient.js'
import GameDetailsPage from '../../../src/pages/browse-games/GameDetailsPage.jsx'
import { checkBackendAnswer } from '../../backendFields.js'
import backendFields from './backend_fields.json'

export const GAME_ID = '00000000-0000-4000-8000-000000000001'
export const VENUE_ID = '00000000-0000-4000-8000-000000000002'
export const PLAYER_ID = '00000000-0000-4000-8000-000000000003'
export const HOST_ID = '00000000-0000-4000-8000-000000000004'
export const STAFF_ID = '00000000-0000-4000-8000-000000000005'
export const BOOKING_ID = '00000000-0000-4000-8000-000000000006'
export const CHAT_ID = '00000000-0000-4000-8000-000000000010'
export const VENMO = { type: 'venmo', value: '@test-host' }

// Start times the page compares with the browser clock.
const IN_TWO_DAYS = new Date(Date.now() + 2 * 24 * 60 * 60 * 1000)
const ONE_HOUR = 60 * 60 * 1000

function endpointFor(path, method = 'GET') {
  const pathname = new URL(path, 'http://test.local').pathname
  const patterns = [
    [/^\/games\/[^/]+\/change-removal-requests$/, '/games/{game_id}/change-removal-requests'],
    [/^\/games\/[^/]+\/change-review$/, '/games/{game_id}/change-review'],
    [/^\/games\/[^/]+\/participants$/, '/games/{game_id}/participants'],
    [/^\/games\/[^/]+\/leave$/, '/games/{game_id}/leave'],
    [/^\/games\/[^/]+\/cancel$/, '/games/{game_id}/cancel'],
    [/^\/games\/[^/]+\/guests\/add$/, '/games/{game_id}/guests/add'],
    [/^\/games\/[^/]+\/guests\/remove$/, '/games/{game_id}/guests/remove'],
    [/^\/games\/[^/]+$/, '/games/{game_id}'],
    [/^\/venues\/[^/]+$/, '/venues/{venue_id}'],
    [/^\/game-chats\/for-game\/[^/]+$/, '/game-chats/for-game/{game_id}'],
    [/^\/game-chats\/[^/]+\/read-state$/, '/game-chats/{game_chat_id}/read-state'],
    [/^\/game-chats\/[^/]+\/read$/, '/game-chats/{game_chat_id}/read'],
  ]
  const match = patterns.find(([pattern]) => pattern.test(pathname))
  return `${method} ${match ? match[1] : pathname}`
}

// Check each resolved fake answer, including answers from actions, against the
// response schema saved from the real API. Rejected requests have no answer.
afterEach(() => {
  const mockedRequest = vi.mocked(apiRequest)
  mockedRequest.mock.calls.forEach(([path, options], index) => {
    const result = mockedRequest.mock.settledResults[index]
    if (result?.type === 'fulfilled') {
      checkBackendAnswer(backendFields, endpointFor(path, options?.method || 'GET'), result.value)
    }
  })
})

// A rejected request, carrying the status and detail the server sends.
export function serverError(status, detail) {
  return new ApiRequestError(detail, { status, detail })
}

export const UNEXPECTED_ERROR = () => serverError(500, 'An unexpected error occurred.')

function startTimes(startsAt) {
  const starts = new Date(startsAt)
  return {
    starts_at: starts.toISOString(),
    ends_at: new Date(starts.getTime() + ONE_HOUR).toISOString(),
    starts_on_local: starts.toISOString().slice(0, 10),
  }
}

// An official game as staff create it and as the server sends it: no host, no
// host guests, paid in the app.
export function officialGame(overrides = {}) {
  const { startsAt = IN_TWO_DAYS, ...fields } = overrides
  return {
    id: GAME_ID,
    game_type: 'official',
    payment_collection_type: 'in_app',
    publish_status: 'published',
    game_status: 'active',
    public_visibility_status: 'visible',
    join_enforcement_status: 'open',
    title: 'Evening Pickup',
    description: null,
    venue_id: VENUE_ID,
    venue_name_snapshot: 'Central Field',
    address_snapshot: '100 Main St',
    city_snapshot: 'Chicago',
    state_snapshot: 'IL',
    neighborhood_snapshot: null,
    ...startTimes(startsAt),
    timezone: 'America/Chicago',
    format_label: '7v7',
    game_player_group: 'coed',
    skill_level: 'intermediate',
    environment_type: 'outdoor',
    total_spots: 14,
    price_per_player_cents: 1000,
    currency: 'USD',
    allow_guests: true,
    max_guests_per_booking: 2,
    waitlist_enabled: true,
    is_chat_enabled: true,
    custom_rules_text: null,
    custom_cancellation_text: null,
    game_notes: null,
    parking_notes: null,
    cancelled_at: null,
    cancel_reason: null,
    host_guest_max: 0,
    host_user_id: null,
    roster_counts: { occupied_spots: 0, spots_remaining: 14, waitlist_count: 0 },
    viewer_leaving_returns_money: false,
    ...fields,
  }
}

// A community game as publishing creates it: the host holds one place, the
// title is the venue and format, guests up to the side size less one. The
// server shows host_user_id only to the host and staff; pass showHostId.
export function communityGame(overrides = {}) {
  const { showHostId = false, ...fields } = overrides
  const price = fields.price_per_player_cents ?? 1000
  return officialGame({
    game_type: 'community',
    payment_collection_type: price > 0 ? 'external_host' : 'none',
    title: 'Central Field 7v7',
    description: null,
    host_guest_max: 6,
    host_user_id: showHostId ? HOST_ID : null,
    roster_counts: { occupied_spots: 1, spots_remaining: 13, waitlist_count: 0 },
    ...fields,
  })
}

export function rosterRow(overrides = {}) {
  return {
    id: '00000000-0000-4000-8000-000000000007',
    game_id: GAME_ID,
    booking_id: BOOKING_ID,
    participant_type: 'registered_user',
    user_id: PLAYER_ID,
    guest_of_user_id: null,
    display_name_snapshot: 'Test Player',
    participant_status: 'confirmed',
    cancellation_type: 'none',
    roster_order: 2,
    joined_at: '2026-06-01T18:00:00Z',
    confirmed_at: '2026-06-01T18:00:00Z',
    cancelled_at: null,
    ...overrides,
  }
}

export function hostRow(overrides = {}) {
  return rosterRow({
    id: '00000000-0000-4000-8000-000000000020',
    booking_id: null,
    participant_type: 'host',
    user_id: HOST_ID,
    display_name_snapshot: 'Host Player',
    roster_order: 1,
    ...overrides,
  })
}

export function guestRow(owner, overrides = {}) {
  return rosterRow({
    id: '00000000-0000-4000-8000-000000000021',
    booking_id: owner.booking_id,
    participant_type: 'guest',
    user_id: null,
    guest_of_user_id: owner.user_id,
    display_name_snapshot: `${owner.display_name_snapshot} guest 1`,
    roster_order: owner.roster_order + 1,
    ...overrides,
  })
}

export function waitlistedRow(overrides = {}) {
  return rosterRow({ participant_status: 'waitlisted', roster_order: null, confirmed_at: null, ...overrides })
}

export function communityDetails(overrides = {}) {
  return {
    id: '00000000-0000-4000-8000-000000000008',
    game_id: GAME_ID,
    payment_methods_snapshot: [VENMO],
    payment_instructions_snapshot: null,
    payment_text_moderation_status: 'visible',
    created_at: '2026-06-01T18:00:00Z',
    updated_at: '2026-06-01T18:00:00Z',
    ...overrides,
  }
}

export function venue(overrides = {}) {
  return {
    id: VENUE_ID,
    name: 'Central Field',
    address_line_1: '100 Main St',
    city: 'Chicago',
    state: 'IL',
    postal_code: '60601',
    country_code: 'US',
    neighborhood: null,
    latitude: null,
    longitude: null,
    external_place_id: null,
    venue_status: 'approved',
    created_by_user_id: null,
    approved_by_user_id: null,
    approved_at: '2026-06-01T18:00:00Z',
    is_active: true,
    created_at: '2026-06-01T18:00:00Z',
    updated_at: '2026-06-01T18:00:00Z',
    deleted_at: null,
    ...overrides,
  }
}

export function gameImage(overrides = {}) {
  return {
    id: '00000000-0000-4000-8000-000000000030',
    game_id: GAME_ID,
    image_url: 'https://media.example.test/games/evening-pickup.jpg',
    image_role: 'gallery',
    is_primary: true,
    sort_order: 0,
    ...overrides,
  }
}

export function gameChat(overrides = {}) {
  return {
    id: CHAT_ID,
    game_id: GAME_ID,
    chat_status: 'active',
    created_at: '2026-06-01T18:00:00Z',
    updated_at: '2026-06-01T18:00:00Z',
    closed_at: null,
    message_count: 0,
    needs_review_count: 0,
    removed_count: 0,
    latest_message_id: null,
    latest_message_at: null,
    latest_message_preview: null,
    unread_count: 0,
    last_read_at: null,
    ...overrides,
  }
}

export function readState(overrides = {}) {
  return {
    chat_id: CHAT_ID,
    user_id: PLAYER_ID,
    last_read_at: '2026-06-01T18:05:00Z',
    last_read_message_id: null,
    unread_count: 0,
    ...overrides,
  }
}

export function chatMessage(overrides = {}) {
  return {
    id: '00000000-0000-4000-8000-000000000011',
    chat_id: CHAT_ID,
    sender_user_id: HOST_ID,
    message_type: 'text',
    message_body: 'See you there',
    is_pinned: false,
    pinned_at: null,
    created_at: '2026-06-01T18:00:00Z',
    updated_at: '2026-06-01T18:00:00Z',
    ...overrides,
  }
}

// Fakes every request the page makes. A function answer receives the path and
// options; an Error answer rejects.
export function fakePageApi(gameAnswer, extraAnswers = {}) {
  const isCommunity = !(gameAnswer instanceof Error) && gameAnswer.game_type === 'community'
  const answers = {
    'GET /games/{game_id}': gameAnswer,
    'GET /game-images': [],
    'GET /venue-images': [],
    'GET /games/{game_id}/participants': isCommunity ? [hostRow()] : [],
    'GET /venues/{venue_id}': venue(),
    'GET /community-game-details': [communityDetails({
      payment_methods_snapshot: gameAnswer.price_per_player_cents > 0 ? [VENMO] : [],
    })],
    'GET /games/{game_id}/change-review': { changes: [], active_request: null, can_request_removal: false },
    'POST /game-chats/for-game/{game_id}': gameChat(),
    'GET /chat-messages': [],
    'POST /game-chats/{game_chat_id}/read': readState(),
    ...extraAnswers,
  }
  vi.mocked(apiRequest).mockImplementation((path, options) => {
    const endpoint = endpointFor(path, options?.method || 'GET')
    const answer = answers[endpoint]
    if (answer instanceof Error) return Promise.reject(answer)
    if (typeof answer === 'function') return Promise.resolve(answer(path, options))
    if (answer === undefined) throw new Error(`No fake answer for ${endpoint}`)
    return Promise.resolve(answer)
  })
}

export function requested(path) {
  return vi.mocked(apiRequest).mock.calls.some(([calledPath]) => calledPath === path)
}

const firebaseUser = { getIdToken: vi.fn().mockResolvedValue('test-token'), emailVerified: true }

function appUser(overrides) {
  return {
    id: PLAYER_ID,
    role: 'player',
    account_status: 'active',
    first_name: 'Test',
    last_name: 'Player',
    date_of_birth: '1990-01-01',
    ...overrides,
  }
}

export function signedOut() {
  vi.mocked(useAuth).mockReturnValue({ appUser: null, currentUser: null, isLoading: false })
}

export function signedInAs(overrides = {}, firebaseOverrides = {}) {
  vi.mocked(useAuth).mockReturnValue({
    appUser: appUser(overrides),
    currentUser: { ...firebaseUser, ...firebaseOverrides },
    isLoading: false,
  })
}

export const asHost = (overrides = {}) =>
  signedInAs({ id: HOST_ID, first_name: 'Host', last_name: 'Player', ...overrides })

export const asStaff = () =>
  signedInAs({ id: STAFF_ID, role: 'admin', first_name: 'Staff', last_name: 'Member' })

export function renderGame() {
  const router = createMemoryRouter([
    { path: '/games/:gameId', element: <GameDetailsPage /> },
    { path: '/games/browse', element: <h1>Browse Games</h1> },
    { path: '/games/:gameId/checkout', element: <h1>Game Checkout</h1> },
    { path: '/games/:gameId/edit', element: <h1>Edit Game</h1> },
    { path: '/create-account', element: <h1>Create Account</h1> },
    { path: '/finish-profile', element: <h1>Finish Profile</h1> },
    { path: '/sign-in', element: <h1>Sign In</h1> },
    { path: '/admin/official-games/:gameId', element: <h1>Official Game Manage</h1> },
    { path: '/admin/community-games/:gameId', element: <h1>Community Game Detail</h1> },
  ], { initialEntries: [`/games/${GAME_ID}`] })
  render(<RouterProvider router={router} />)
  return router
}

// A promise the test settles when it chooses, to see the page while a request
// is still waiting.
export function deferred() {
  let resolve
  let reject
  const promise = new Promise((resolvePromise, rejectPromise) => {
    resolve = resolvePromise
    reject = rejectPromise
  })
  return { promise, resolve, reject }
}

export function startedAgo(minutes) {
  return new Date(Date.now() - minutes * 60 * 1000)
}
