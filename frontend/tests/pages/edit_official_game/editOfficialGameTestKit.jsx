// Helpers for Edit Official Game tests: made-up backend answers and the page
// in a router.
//
// Each test file must also mock the API client and sign-in:
//   vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
//     ...(await importOriginal()), apiRequest: vi.fn(),
//   }))
//   vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))

import { render } from '@testing-library/react'
import { createMemoryRouter, RouterProvider, useLocation } from 'react-router-dom'
import { afterEach, vi } from 'vitest'
import { apiRequest } from '../../../src/lib/apiClient.js'
import { useAuth } from '../../../src/hooks/useAuth.js'
import AdminEditOfficialGamePage from '../../../src/pages/admin/official-games/edit/AdminEditOfficialGamePage.jsx'
import { checkBackendAnswer } from '../../backendFields.js'
import backendFields from './backend_fields.json'

export const GAME = 'GET /admin/official-games/{game_id}'
export const UPDATE = 'PATCH /admin/official-games/{game_id}'

function endpointFor(path, method = 'GET') {
  const { pathname } = new URL(path, 'http://test.local')
  const isGame = /^\/admin\/official-games\/[^/]+$/.test(pathname)
  return `${method} ${isGame ? '/admin/official-games/{game_id}' : pathname}`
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

const ADMIN_ID = id(999)
const CHICAGO = 'America/Chicago'

// Chicago's offset at an instant (-06:00 in winter, -05:00 in summer).
function chicagoOffset(instant) {
  return new Intl.DateTimeFormat('en-US', { timeZone: CHICAGO, timeZoneName: 'longOffset' })
    .formatToParts(new Date(instant))
    .find((part) => part.type === 'timeZoneName')
    .value.replace('GMT', '')
}

// A stored time as the backend reads it back from PostgreSQL: in Chicago's
// offset, with microseconds only when there are any.
function storedTime(instant) {
  const date = new Date(instant)
  const parts = Object.fromEntries(
    new Intl.DateTimeFormat('en-CA', {
      timeZone: CHICAGO,
      year: 'numeric', month: '2-digit', day: '2-digit',
      hour: '2-digit', minute: '2-digit', second: '2-digit', hourCycle: 'h23',
    }).formatToParts(date).map((part) => [part.type, part.value]),
  )
  const fraction = date.getUTCMilliseconds()
    ? `.${String(date.getUTCMilliseconds()).padStart(3, '0')}000`
    : ''
  return `${parts.year}-${parts.month}-${parts.day}T${parts.hour}:${parts.minute}:${parts.second}${fraction}${chicagoOffset(date)}`
}

// 7:00 PM in Chicago `days` after today, as a UTC instant.
function chicagoEveningInDays(days) {
  const today = new Intl.DateTimeFormat('en-CA', { timeZone: CHICAGO }).format(new Date())
  const date = new Date(`${today}T12:00:00Z`)
  date.setUTCDate(date.getUTCDate() + days)
  const day = date.toISOString().slice(0, 10)
  return { day, instant: new Date(`${day}T19:00:00${chicagoOffset(`${day}T12:00:00Z`)}`) }
}

// An active official game a week ahead, as the backend returns it.
// Create Official Game titles it "<venue> <format>" from the venue's name.
export function savedGame(overrides = {}) {
  const { day, instant } = chicagoEveningInDays(7)
  const createdAt = Date.now() - 24 * 60 * 60 * 1000
  return {
    id: id(1),
    game_type: 'official',
    payment_collection_type: 'in_app',
    publish_status: 'published',
    game_status: 'active',
    public_visibility_status: 'visible',
    join_enforcement_status: 'open',
    title: 'Union Park 7v7',
    description: null,
    venue_id: id(301),
    venue_name_snapshot: 'Union Park',
    address_snapshot: '1501 W Randolph St, Chicago, IL 60607',
    city_snapshot: 'Chicago',
    state_snapshot: 'IL',
    neighborhood_snapshot: null,
    host_user_id: null,
    created_by_user_id: ADMIN_ID,
    starts_at: storedTime(instant),
    ends_at: storedTime(instant.getTime() + 90 * 60 * 1000),
    starts_on_local: day,
    timezone: CHICAGO,
    sport_type: 'soccer',
    format_label: '7v7',
    game_player_group: 'coed',
    skill_level: 'intermediate',
    environment_type: 'outdoor',
    total_spots: 16,
    price_per_player_cents: 1500,
    currency: 'USD',
    allow_guests: true,
    max_guests_per_booking: 2,
    host_guest_max: 0,
    waitlist_enabled: true,
    is_chat_enabled: true,
    policy_mode: 'official_standard',
    custom_rules_text: null,
    custom_cancellation_text: null,
    game_notes: null,
    parking_notes: null,
    published_at: storedTime(createdAt),
    cancelled_at: null,
    cancelled_by_user_id: null,
    cancellation_source: null,
    cancel_reason: null,
    completed_at: null,
    completed_by_user_id: null,
    created_at: storedTime(createdAt),
    updated_at: storedTime(createdAt),
    deleted_at: null,
    ...overrides,
  }
}

// The game the backend returns after saving an update: the sent title and
// notes applied, and the change time.
export function updatedGame(game, body) {
  return {
    game: {
      ...game,
      title: body.title,
      game_notes: body.game_notes,
      parking_notes: body.parking_notes,
      updated_at: storedTime(Date.now()),
    },
  }
}

// Answers each request from ``answers[endpoint]``: a value or a function of
// the request returning one.
export function fakeApi(answers) {
  vi.mocked(apiRequest).mockImplementation((path, options = {}) => {
    const endpoint = endpointFor(path, options.method || 'GET')
    const answer = answers[endpoint]
    if (answer === undefined) throw new Error(`No fake answer for ${endpoint}`)
    const request = { path, body: options.body ? JSON.parse(options.body) : undefined }
    return Promise.resolve(typeof answer === 'function' ? answer(request) : answer)
  })
}

// The requests the page sent to one endpoint, in order.
export function requestsTo(endpoint) {
  return vi.mocked(apiRequest).mock.calls
    .filter(([path, options]) => endpointFor(path, options?.method || 'GET') === endpoint)
    .map(([path, options]) => ({ path, body: options?.body ? JSON.parse(options.body) : undefined }))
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

export function renderPage(gameId = id(1)) {
  const router = createMemoryRouter([
    { path: '/admin/official-games/:gameId/edit', element: <AdminEditOfficialGamePage /> },
    { path: '/admin/official-games/:gameId', element: <ManagePage /> },
  ], { initialEntries: [`/admin/official-games/${gameId}/edit`] })
  return { ...render(<RouterProvider router={router} />), router }
}
