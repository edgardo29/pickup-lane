// Helpers for Community Games tests: fake API answers and the page in a router.
//
// Each test file must also mock the API client and sign-in:
//   vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
//     ...(await importOriginal()), apiRequest: vi.fn(),
//   }))
//   vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))

import { render, screen, within } from '@testing-library/react'
import { createMemoryRouter, RouterProvider, useLocation } from 'react-router-dom'
import { afterEach, vi } from 'vitest'
import { ApiRequestError, apiRequest } from '../../../src/lib/apiClient.js'
import { useAuth } from '../../../src/hooks/useAuth.js'
import AdminCommunityGamesPage from '../../../src/pages/admin/community-games/AdminCommunityGamesPage.jsx'
import { checkBackendAnswer } from '../../backendFields.js'
import backendFields from './backend_fields.json'

export const LIST = 'GET /admin/community-games'

function endpointFor(path, method = 'GET') {
  const { pathname } = new URL(path, 'http://test.local')
  return `${method} ${pathname}`
}

// After each test, check every answer the faked API gave the page against the
// fields the backend really sends. Failed answers (simulated errors) and
// answers still waiting when the test ended are skipped. Don't change an
// answer after the page has received it: this check reads the same object.
afterEach(() => {
  const mockedRequest = vi.mocked(apiRequest)
  mockedRequest.mock.calls.forEach(([path, options], index) => {
    const result = mockedRequest.mock.settledResults[index]
    if (result?.type === 'fulfilled') {
      checkBackendAnswer(
        backendFields,
        endpointFor(path, options?.method || 'GET'),
        result.value,
      )
    }
  })
})

// IDs are UUIDs, as the backend sends them: id(1) is
// 00000000-0000-4000-8000-000000000001.
export function id(number) {
  return `00000000-0000-4000-8000-${String(number).padStart(12, '0')}`
}

const CHICAGO = 'America/Chicago'

// The date `days` after today in Chicago, written as the backend writes a
// game's local date (YYYY-MM-DD). Create Game allows a start from now to 21
// days ahead.
export function daysFromToday(days) {
  const today = new Intl.DateTimeFormat('en-CA', { timeZone: CHICAGO }).format(new Date())
  const date = new Date(`${today}T12:00:00Z`)
  date.setUTCDate(date.getUTCDate() + days)
  return date.toISOString().slice(0, 10)
}

// Chicago's offset on `date` (-06:00 in winter, -05:00 in summer).
function chicagoOffset(date) {
  return new Intl.DateTimeFormat('en-US', { timeZone: CHICAGO, timeZoneName: 'longOffset' })
    .formatToParts(new Date(`${date}T12:00:00Z`))
    .find((part) => part.type === 'timeZoneName')
    .value.replace('GMT', '')
}

// A Chicago time on `date` (`HH:MM` or `HH:MM:SS.ffffff`), written as the
// backend writes it: in Chicago's offset on that date.
export function chicagoTime(date, time) {
  const withSeconds = time.length === 5 ? `${time}:00` : time
  return `${date}T${withSeconds}${chicagoOffset(date)}`
}

// The admin who signed in, and who took any staff action in these answers.
const ADMIN_ID = id(999)

// The host of game `number`, as the backend describes an active host eligible
// to host: their first and last name.
export function host(number, overrides = {}) {
  return {
    id: id(800 + number),
    display_name: `Host ${number} Player`,
    account_status: 'active',
    hosting_status: 'eligible',
    ...overrides,
  }
}

// Who is on the roster: by default the host, two players, and one player's
// guest, all confirmed. `left` players joined and then left; they stay on the
// roster as inactive. Community games take no in-app payment, so no place
// waits on one.
export function roster({ confirmed = 4, guests = 1, left = 0 } = {}) {
  return {
    total_count: confirmed + left,
    confirmed_count: confirmed,
    waitlisted_count: 0,
    pending_payment_count: 0,
    inactive_count: left,
    registered_user_count: confirmed - guests,
    guest_count: guests,
  }
}

// One card of GET /admin/community-games, as the backend builds it for a free
// community game published from Create Game: titled "<venue> <format>", in
// Chicago, hosted by its own host, visible, open to joining, and unflagged. It
// starts at 6 PM Chicago time on `date` and runs two hours. The default date
// is a week from today, as an active game starts at most 21 days ahead; the
// host published it the day before.
export function gameCard(number, { date = daysFromToday(7), ...overrides } = {}) {
  const publishedOn = daysFromToday(-1)
  const publishedAt = chicagoTime(publishedOn, '10:15:30.123456')
  return {
    id: id(number),
    title: `Park ${number} 7v7`,
    publish_status: 'published',
    game_status: 'active',
    payment_collection_type: 'none',
    starts_at: chicagoTime(date, '18:00'),
    ends_at: chicagoTime(date, '20:00'),
    starts_on_local: date,
    timezone: CHICAGO,
    venue_name: `Park ${number}`,
    city: 'Chicago',
    state: 'IL',
    price_per_player_cents: 0,
    total_spots: 14,
    host: host(number),
    participant_summary: roster(),
    moderation_state: {
      host_payment_snapshot_present: false,
      unsafe_payment_text_hidden: false,
      payment_text_hidden_at: null,
      payment_text_hidden_by_user_id: null,
      payment_text_hidden_reason: null,
      review_flag_status: 'not_flagged',
    },
    enforcement_state: {
      public_visibility_status: 'visible',
      join_enforcement_status: 'open',
      game_status: 'active',
      cancellation_source: null,
    },
    created_at: publishedAt,
    updated_at: publishedAt,
    ...overrides,
  }
}

// A game that ended three days ago with `gameStatus`, published a week before
// it started. A host cancelled it the day before it started, which cancelled
// every place on it, host included. No workflow sets the other ended statuses
// yet; such a game keeps its roster.
export function endedGameCard(number, gameStatus) {
  const date = daysFromToday(-3)
  const publishedAt = chicagoTime(daysFromToday(-10), '10:15:30.123456')
  const cancelled = gameStatus === 'cancelled'
  const card = gameCard(number, { date })
  return {
    ...card,
    game_status: gameStatus,
    participant_summary: cancelled
      ? roster({ confirmed: 0, guests: 0, left: 4 })
      : card.participant_summary,
    enforcement_state: {
      ...card.enforcement_state,
      game_status: gameStatus,
      cancellation_source: cancelled ? 'host' : null,
    },
    created_at: publishedAt,
    updated_at: cancelled
      ? chicagoTime(daysFromToday(-4), '09:12:44.204810')
      : publishedAt,
  }
}

// When staff acted on a game in these answers: yesterday afternoon in
// Chicago, after the host published it.
export const STAFF_ACTED_AT = chicagoTime(daysFromToday(-1), '16:40:12.654321')

// A paid game as Create Game publishes it: the host collects payment off the
// app and lists a payment method.
export function paidGameCard(number, overrides = {}) {
  const card = gameCard(number, overrides)
  return {
    ...card,
    payment_collection_type: 'external_host',
    price_per_player_cents: 1000,
    moderation_state: { ...card.moderation_state, host_payment_snapshot_present: true },
    ...overrides,
  }
}

// What the card reports after staff hid the game, as Community Game Detail
// does it.
export function hidden(card) {
  return {
    ...card,
    enforcement_state: { ...card.enforcement_state, public_visibility_status: 'hidden' },
    updated_at: STAFF_ACTED_AT,
  }
}

// After staff paused joining.
export function paused(card) {
  return {
    ...card,
    enforcement_state: { ...card.enforcement_state, join_enforcement_status: 'paused' },
    updated_at: STAFF_ACTED_AT,
  }
}

// After staff flagged the game for review; a resolved flag reads "resolved".
// A flag does not change the game itself.
export function flagged(card, reviewFlagStatus = 'open') {
  return {
    ...card,
    moderation_state: { ...card.moderation_state, review_flag_status: reviewFlagStatus },
  }
}

// After staff hid a paid game's payment text, with their reason.
export function paymentTextHidden(card) {
  return {
    ...card,
    moderation_state: {
      ...card.moderation_state,
      unsafe_payment_text_hidden: true,
      payment_text_hidden_at: STAFF_ACTED_AT,
      payment_text_hidden_by_user_id: ADMIN_ID,
      payment_text_hidden_reason: 'Reported by a player.',
    },
  }
}

// GET /admin/community-games: one batch of cards. `total_count` counts every
// game in the tab and search.
export function listPage(games = [], overrides = {}) {
  return {
    games,
    total_count: games.length,
    limit: 24,
    next_cursor: null,
    has_more: false,
    ...overrides,
  }
}

// The Load More position the backend sends after `lastCard` in the Active tab
// with no search: the list it belongs to and the last game's start, creation
// time, and ID, then a 32-byte signature, each in URL-safe base64 without
// padding. The page only sends it back.
export function cursorAfter(lastCard, { query = '', view = 'active' } = {}) {
  const body = {
    context: {
      endpoint: 'admin.community-games.list',
      query,
      sort: view === 'active' || view === 'full' ? 'starts_at_asc' : 'starts_at_desc',
      view,
      viewer_user_id: ADMIN_ID,
    },
    payload: {
      created_at: lastCard.created_at,
      id: lastCard.id,
      starts_at: lastCard.starts_at,
    },
  }
  const encodedBody = btoa(JSON.stringify(body))
    .replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '')
  return `${encodedBody}.${'A'.repeat(43)}`
}

// A first batch of 24 cards with more to load, out of `total` games.
export function firstBatchPage(games, { total = 30, ...cursorContext } = {}) {
  return listPage(games, {
    total_count: total,
    has_more: true,
    next_cursor: cursorAfter(games.at(-1), cursorContext),
  })
}

// The backend's answer to an unexpected failure (500): its detail becomes the
// message the page shows.
export const UNEXPECTED = 'An unexpected error occurred.'
export function unexpectedError() {
  return new ApiRequestError(UNEXPECTED, { code: 'API.UNEXPECTED', detail: UNEXPECTED, status: 500 })
}

export function deferred() {
  let resolve
  const promise = new Promise((onResolve) => {
    resolve = onResolve
  })
  return { promise, resolve }
}

// Answers each request from `answer`: a value, an error, a promise, or a
// function of the request's query returning one of those.
export function fakeApi(answer) {
  vi.mocked(apiRequest).mockImplementation((path, options = {}) => {
    const endpoint = endpointFor(path, options.method || 'GET')
    if (endpoint !== LIST) throw new Error(`No fake answer for ${endpoint}`)
    const query = Object.fromEntries(new URL(path, 'http://test.local').searchParams)
    const result = typeof answer === 'function' ? answer(query) : answer
    if (result instanceof Error) return Promise.reject(result)
    if (result?.then) return result
    if (result === undefined) throw new Error(`No fake answer for ${JSON.stringify(query)}`)
    return Promise.resolve(result)
  })
}

// The query of every list request the page made, in order.
export function requests() {
  return vi.mocked(apiRequest).mock.calls
    .filter(([path, options]) => endpointFor(path, options?.method || 'GET') === LIST)
    .map(([path]) => Object.fromEntries(new URL(path, 'http://test.local').searchParams))
}

export function signIn() {
  vi.mocked(useAuth).mockReturnValue({
    currentUser: { uid: 'firebase-admin', getIdToken: vi.fn().mockResolvedValue('test-token') },
  })
}

function DetailPage() {
  const location = useLocation()
  return <h1>Community Game Detail {location.pathname}</h1>
}

export function renderPage() {
  const router = createMemoryRouter([
    { path: '/admin/community-games', element: <AdminCommunityGamesPage /> },
    { path: '/admin/community-games/:gameId', element: <DetailPage /> },
  ], { initialEntries: ['/admin/community-games'] })
  return { ...render(<RouterProvider router={router} />), router }
}

function listRegion() {
  return screen.getByRole('region', { name: 'Community game search' })
}

// The game cards, in page order.
export function cards() {
  return within(listRegion()).queryAllByRole('link')
}

// The date headings and card titles, in page order.
export function headings() {
  return within(listRegion()).queryAllByRole('heading', { level: 3 })
    .map((heading) => heading.textContent)
}

// A date heading as the page writes it.
export function dateHeading(date) {
  return new Intl.DateTimeFormat(undefined, {
    day: 'numeric', month: 'short', timeZone: 'UTC', weekday: 'short', year: 'numeric',
  }).format(new Date(`${date}T12:00:00Z`)).toUpperCase()
}

// A card's time range as the page writes it, in the game's timezone.
export function timeRange(card) {
  const formatter = new Intl.DateTimeFormat(undefined, {
    hour: 'numeric', minute: '2-digit', timeZone: card.timezone,
  })
  return `${formatter.format(new Date(card.starts_at))} - ${formatter.format(new Date(card.ends_at))}`
}

// The issue labels on a card, in order.
export function issueLabels(card) {
  const issues = within(card).queryByLabelText('Community game issues')
  return issues ? within(issues).queryAllByText(/.+/).map((label) => label.textContent) : []
}
