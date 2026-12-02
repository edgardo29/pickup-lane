// Helpers for Official Games tests: fake API answers and the page in a router.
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
import AdminOfficialGamesPage from '../../../src/pages/admin/official-games/list/AdminOfficialGamesPage.jsx'
import { checkBackendAnswer } from '../../backendFields.js'
import backendFields from './backend_fields.json'

export const LIST = 'GET /admin/official-games'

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

// A venue photo link as the backend signs it for Cloudflare R2: the account's
// host, then the bucket and the published photo's key, valid for an hour.
export function venuePhotoUrl(number) {
  const venueId = id(300 + number)
  const photoId = id(500 + number)
  return (
    `https://test-account.r2.cloudflarestorage.com/pickup-lane-media/venues/${venueId}` +
    `/published/${photoId}/${id(700 + number)}.jpg` +
    '?X-Amz-Algorithm=AWS4-HMAC-SHA256' +
    '&X-Amz-Credential=test-access-key%2F20261201%2Fauto%2Fs3%2Faws4_request' +
    '&X-Amz-Date=20261201T180000Z&X-Amz-Expires=3600&X-Amz-SignedHeaders=host' +
    `&X-Amz-Signature=${'0'.repeat(64)}`
  )
}

const CHICAGO = 'America/Chicago'

// The date `days` after today in Chicago, written as the backend writes a
// game's local date (YYYY-MM-DD). Create Official Game allows a start from
// now to 30 days ahead.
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

// A Chicago time on `date` (`HH:MM`), written as the backend writes it: in
// Chicago's offset on that date.
export function chicagoTime(date, time) {
  return `${date}T${time}:00${chicagoOffset(date)}`
}

// One card of GET /admin/official-games, as the backend builds it for an
// official game created from the admin form: titled "<venue> <format>", in
// Chicago, with a host and a venue photo. It starts at 6 PM Chicago time on
// `date` and runs one hour. The default date is a week from today, as an
// active game starts in the future and at most 30 days ahead.
export function gameCard(number, { date = daysFromToday(7), ...overrides } = {}) {
  return {
    id: id(number),
    title: `Field ${number} 7v7`,
    venue_name_snapshot: `Field ${number}`,
    starts_at: chicagoTime(date, '18:00'),
    ends_at: chicagoTime(date, '19:00'),
    starts_on_local: date,
    timezone: 'America/Chicago',
    city_snapshot: 'Chicago',
    state_snapshot: 'IL',
    format_label: '7v7',
    game_player_group: 'coed',
    environment_type: 'outdoor',
    price_per_player_cents: 1000,
    currency: 'USD',
    total_spots: 14,
    booked_spots: 6,
    host_user_id: id(900 + number),
    primary_venue_image_url: venuePhotoUrl(number),
    issues: [],
    ...overrides,
  }
}

// The issues the backend reports for a game in Active or Full; other tabs
// report none.
export function activeIssues({ hasHost, hasPhoto }) {
  return [
    ...(hasHost ? [] : ['missing_host']),
    ...(hasPhoto ? [] : ['missing_photo']),
  ]
}

// GET /admin/official-games: one batch of cards.
export function listPage(games = [], overrides = {}) {
  return {
    games,
    next_cursor: null,
    has_more: false,
    limit: 24,
    ...overrides,
  }
}

// The signed-in administrator's account ID.
const ADMIN_ID = id(999)

// The Load More position the backend sends after `lastCard` in the Active tab
// with no search or date: the list it belongs to and the last game's start,
// creation time (the day before, as staff create games ahead), and ID, then
// a 32-byte signature, each in URL-safe base64 without padding. The page only
// sends it back.
export function cursorAfter(lastCard) {
  const createdOn = daysFromToday(-1)
  const body = {
    context: {
      endpoint: 'admin.official-games.list',
      search: '',
      sort: 'starts_at,created_at,id:asc',
      starts_on: '',
      view: 'active',
      viewer_user_id: ADMIN_ID,
    },
    payload: {
      created_at: `${createdOn}T10:15:30.123456${chicagoOffset(createdOn)}`,
      id: lastCard.id,
      starts_at: lastCard.starts_at,
    },
  }
  const encodedBody = btoa(JSON.stringify(body))
    .replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '')
  return `${encodedBody}.${'A'.repeat(43)}`
}

// A first Active batch of 24 cards with more to load.
export function firstBatchPage(games) {
  return listPage(games, { has_more: true, next_cursor: cursorAfter(games.at(-1)) })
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

function ManagePage() {
  const location = useLocation()
  return <h1>Official Game Manage {location.pathname}</h1>
}

export function renderPage() {
  const router = createMemoryRouter([
    { path: '/admin/official-games', element: <AdminOfficialGamesPage /> },
    { path: '/admin/official-games/:gameId', element: <ManagePage /> },
  ], { initialEntries: ['/admin/official-games'] })
  return { ...render(<RouterProvider router={router} />), router }
}

function listRegion() {
  return screen.getByRole('region', { name: 'Official games list' })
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
    day: 'numeric', month: 'short', weekday: 'short', year: 'numeric',
  }).format(new Date(`${date}T12:00:00`))
}

// A card's time range as the page writes it, in the game's timezone.
export function timeRange(card) {
  const formatter = new Intl.DateTimeFormat(undefined, {
    hour: 'numeric', minute: '2-digit', timeZone: card.timezone,
  })
  return `${formatter.format(new Date(card.starts_at))} - ${formatter.format(new Date(card.ends_at))}`
}
