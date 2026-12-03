// Helpers for Create Official Game tests: made-up backend answers, the page in
// a router, and the steps a staff member fills in.
//
// Each test file must also mock the API client and sign-in:
//   vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
//     ...(await importOriginal()), apiRequest: vi.fn(),
//   }))
//   vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))

import { fireEvent, render, screen } from '@testing-library/react'
import { createMemoryRouter, RouterProvider, useLocation } from 'react-router-dom'
import { afterEach, expect, vi } from 'vitest'
import { ApiRequestError, apiRequest } from '../../../src/lib/apiClient.js'
import { useAuth } from '../../../src/hooks/useAuth.js'
import AdminCreateOfficialGamePage from '../../../src/pages/admin/official-games/create/AdminCreateOfficialGamePage.jsx'
import { checkBackendAnswer } from '../../backendFields.js'
import backendFields from './backend_fields.json'

export const CREATE = 'POST /admin/official-games'
export const SEARCH = 'GET /admin/venues'
export const VENUE_PHOTOS = 'GET /admin/venues/{venue_id}/images'
export const READINESS = 'GET /admin/venue-images/upload-readiness'
export const UPLOAD_URL = 'POST /admin/venues/{venue_id}/images/upload-url'
export const COMPLETE = 'POST /admin/venue-images/{venue_image_id}/complete'

const ENDPOINT_PATTERNS = [
  [/^\/admin\/venues\/[^/]+\/images$/, '/admin/venues/{venue_id}/images'],
  [/^\/admin\/venues\/[^/]+\/images\/upload-url$/, '/admin/venues/{venue_id}/images/upload-url'],
  [/^\/admin\/venue-images\/[^/]+\/complete$/, '/admin/venue-images/{venue_image_id}/complete'],
]

function endpointFor(path, method = 'GET') {
  const { pathname } = new URL(path, 'http://test.local')
  const template = ENDPOINT_PATTERNS.find(([pattern]) => pattern.test(pathname))?.[1]
  return `${method} ${template || pathname}`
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

export const ADMIN_ID = id(999)
const CHICAGO = 'America/Chicago'

// Chicago's offset at an instant (-06:00 in winter, -05:00 in summer).
function chicagoOffset(instant) {
  return new Intl.DateTimeFormat('en-US', { timeZone: CHICAGO, timeZoneName: 'longOffset' })
    .formatToParts(new Date(instant))
    .find((part) => part.type === 'timeZoneName')
    .value.replace('GMT', '')
}

// A Chicago date and time (`HH:MM`) as the UTC instant the page sends.
export function chicagoInstant(date, time) {
  return new Date(`${date}T${time}:00${chicagoOffset(`${date}T12:00:00Z`)}`).toISOString()
}

// A stored time as the backend reads it back from PostgreSQL: in Chicago's
// offset, with microseconds only when there are any.
export function storedTime(instant) {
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

// A time the backend sets during the request, written in UTC with
// microseconds, as Python writes it.
export function requestTime(instant) {
  return new Date(instant).toISOString().replace('Z', '000Z')
}

// The Chicago date of an instant, as the backend writes a game's local date.
function chicagoDate(instant) {
  return new Intl.DateTimeFormat('en-CA', { timeZone: CHICAGO }).format(new Date(instant))
}

// A saved venue as the venue search returns it.
export function savedVenue(number, overrides = {}) {
  return {
    id: id(300 + number),
    name: `Field ${number}`,
    address_line_1: `${100 + number} W Randolph St`,
    city: 'Chicago',
    state: 'IL',
    postal_code: '60607',
    neighborhood: null,
    ...overrides,
  }
}

// The game the backend saves from a creation request: titled "<venue>
// <format>" from the venue's own name, published, active, with no host.
// ``venue`` is the saved venue the request named, or the new venue the
// backend made from the entered location.
export function createdGame(body, { venue, gameNumber = 1 } = {}) {
  const now = Date.now()
  const location = venue || {
    id: id(400 + gameNumber),
    name: body.venue.name,
    address_line_1: body.venue.address_line_1,
    city: body.venue.city,
    state: body.venue.state,
    postal_code: body.venue.postal_code,
    neighborhood: body.venue.neighborhood,
  }
  return {
    game: {
      id: id(gameNumber),
      game_type: 'official',
      payment_collection_type: 'in_app',
      publish_status: 'published',
      game_status: 'active',
      public_visibility_status: 'visible',
      join_enforcement_status: 'open',
      title: `${location.name} ${body.format_label}`,
      description: null,
      venue_id: location.id,
      venue_name_snapshot: location.name,
      address_snapshot: `${location.address_line_1}, ${location.city}, ${location.state} ${location.postal_code}`,
      city_snapshot: location.city,
      state_snapshot: location.state,
      neighborhood_snapshot: body.venue ? body.venue.neighborhood : location.neighborhood,
      host_user_id: null,
      created_by_user_id: ADMIN_ID,
      starts_at: storedTime(body.starts_at),
      ends_at: storedTime(body.ends_at),
      starts_on_local: chicagoDate(body.starts_at),
      timezone: body.timezone,
      sport_type: 'soccer',
      format_label: body.format_label,
      game_player_group: body.game_player_group,
      skill_level: body.skill_level,
      environment_type: body.environment_type,
      total_spots: body.total_spots,
      price_per_player_cents: body.price_per_player_cents,
      currency: 'USD',
      allow_guests: body.allow_guests,
      max_guests_per_booking: body.max_guests_per_booking,
      host_guest_max: 0,
      waitlist_enabled: body.waitlist_enabled,
      is_chat_enabled: body.is_chat_enabled,
      policy_mode: 'official_standard',
      custom_rules_text: null,
      custom_cancellation_text: null,
      game_notes: null,
      parking_notes: body.parking_notes,
      published_at: storedTime(now),
      cancelled_at: null,
      cancelled_by_user_id: null,
      cancellation_source: null,
      cancel_reason: null,
      completed_at: null,
      completed_by_user_id: null,
      created_at: storedTime(now),
      updated_at: storedTime(now),
      deleted_at: null,
    },
  }
}

const STORAGE_HOST = 'https://test-account.r2.cloudflarestorage.com/pickup-lane-media'
const SIGNED = 'X-Amz-Algorithm=AWS4-HMAC-SHA256'
  + '&X-Amz-Credential=test-access-key%2F20261201%2Fauto%2Fs3%2Faws4_request'
  + '&X-Amz-Date=20261201T180000Z'

// The file extension the backend gives a photo's storage key, from its type.
const EXTENSIONS = { 'image/jpeg': 'jpg', 'image/png': 'png', 'image/webp': 'webp' }

// The photo record the backend saves when it hands out an upload link, with
// the role, primary flag, and place the request asked for.
function pendingImage({ venueId, imageId, file, imageRole, isPrimary, sortOrder, requestedAt = Date.now() }) {
  const now = requestedAt
  return {
    id: imageId,
    venue_id: venueId,
    uploaded_by_user_id: ADMIN_ID,
    image_url: null,
    storage_provider: 'r2',
    storage_object_key: `venues/${venueId}/staging/${imageId}.${EXTENSIONS[file.type]}`,
    storage_bucket: 'pickup-lane-media',
    storage_account_id: 'test-account',
    content_type: file.type,
    size_bytes: file.size,
    etag: null,
    image_role: imageRole,
    image_status: 'pending_upload',
    is_primary: isPrimary,
    sort_order: sortOrder,
    alt_text: null,
    caption: null,
    upload_requested_at: storedTime(now),
    upload_completed_at: null,
    created_at: storedTime(now),
    updated_at: storedTime(now),
    deleted_at: null,
  }
}

// An upload link for one photo, as the backend signs it for Cloudflare R2:
// a 15-minute PUT link for the staging copy.
export function uploadTicket(body, { venueId, imageId }) {
  const image = pendingImage({
    venueId,
    imageId,
    file: { type: body.content_type, size: body.size_bytes },
    imageRole: body.image_role,
    isPrimary: body.is_primary,
    sortOrder: body.sort_order,
  })
  return {
    image,
    upload_url: `${STORAGE_HOST}/${image.storage_object_key}?${SIGNED}`
      + `&X-Amz-Expires=900&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=${'0'.repeat(64)}`,
    upload_headers: { 'Content-Type': body.content_type },
    expires_at: requestTime(Date.now() + 15 * 60 * 1000),
  }
}

// A 1-hour read link for a published photo, as the backend signs it.
function readLink(objectKey) {
  return `${STORAGE_HOST}/${objectKey}?${SIGNED}`
    + `&X-Amz-Expires=3600&X-Amz-SignedHeaders=host&X-Amz-Signature=${'0'.repeat(64)}`
}

// A photo a saved venue already has, published by an earlier game, as the
// venue photo list returns it.
export function savedVenueImage(venueId, { number, sortOrder, isPrimary }) {
  const imageId = id(600 + number)
  const publishedKey = `venues/${venueId}/published/${imageId}/${id(650 + number)}.jpg`
  const uploadedAt = Date.now() - 7 * 24 * 60 * 60 * 1000
  return {
    id: imageId,
    venue_id: venueId,
    uploaded_by_user_id: ADMIN_ID,
    image_url: readLink(publishedKey),
    storage_provider: 'r2',
    storage_object_key: publishedKey,
    storage_bucket: 'pickup-lane-media',
    storage_account_id: 'test-account',
    content_type: 'image/jpeg',
    size_bytes: 52114,
    etag: `"${'c'.repeat(32)}"`,
    image_role: isPrimary ? 'card' : 'gallery',
    image_status: 'active',
    is_primary: isPrimary,
    sort_order: sortOrder,
    alt_text: null,
    caption: null,
    upload_requested_at: storedTime(uploadedAt),
    upload_completed_at: storedTime(uploadedAt + 60_000),
    created_at: storedTime(uploadedAt),
    updated_at: storedTime(uploadedAt + 60_000),
    deleted_at: null,
  }
}

// A photo an earlier game started to upload for a saved venue but never
// finished, as the venue photo list returns it: it still holds its place.
export function unfinishedVenueImage(venueId, { number, sortOrder, isPrimary }) {
  return pendingImage({
    venueId,
    imageId: id(600 + number),
    file: { type: 'image/jpeg', size: 48210 },
    imageRole: isPrimary ? 'card' : 'gallery',
    isPrimary,
    sortOrder,
    requestedAt: Date.now() - 7 * 24 * 60 * 60 * 1000,
  })
}

// The photo after the backend cleaned and published the uploaded file. The
// cleaned file is encoded again, so its size is not the uploaded file's.
export function completedImage(ticket, { publishedSize = 41237 } = {}) {
  const { image } = ticket
  const attemptId = id(700 + image.sort_order)
  const publishedKey = `venues/${image.venue_id}/published/${image.id}/${attemptId}.${EXTENSIONS[image.content_type]}`
  return {
    ...image,
    size_bytes: publishedSize,
    image_url: readLink(publishedKey),
    storage_object_key: publishedKey,
    etag: `"${'a'.repeat(32)}"`,
    image_status: 'active',
    upload_completed_at: requestTime(Date.now()),
    updated_at: requestTime(Date.now()),
  }
}

// The backend's answer when Cloudflare R2 is not set up (503).
export function storageUnavailableError() {
  const detail = {
    code: 'STORAGE.CONFIG_UNAVAILABLE',
    message: 'Image storage configuration is unavailable.',
    outcome: 'configuration_error',
  }
  return new ApiRequestError(detail.message, { code: detail.code, detail, status: 503 })
}

// The backend's answer when an uploaded file is not a usable image (400).
export function invalidImageError() {
  const detail = {
    code: 'STORAGE.IMAGE_INVALID',
    message: 'Uploaded image content is invalid.',
    outcome: 'unsupported_content',
  }
  return new ApiRequestError(detail.message, { code: detail.code, detail, status: 400 })
}

// The backend's answer when a selected saved venue is no longer in use (404).
export const VENUE_UNAVAILABLE = 'This venue is no longer available. Search again or create a new venue.'
export function venueUnavailableError() {
  return new ApiRequestError(VENUE_UNAVAILABLE, {
    code: 'API.NOT_FOUND', detail: VENUE_UNAVAILABLE, status: 404,
  })
}

// Answers each request from ``answers[endpoint]``: a value, an error, a
// promise, or a function of the request returning one of those.
export function fakeApi(answers) {
  vi.mocked(apiRequest).mockImplementation((path, options = {}) => {
    const endpoint = endpointFor(path, options.method || 'GET')
    const answer = answers[endpoint]
    if (answer === undefined) throw new Error(`No fake answer for ${endpoint}`)
    const request = {
      path,
      query: Object.fromEntries(new URL(path, 'http://test.local').searchParams),
      body: options.body ? JSON.parse(options.body) : undefined,
    }
    const result = typeof answer === 'function' ? answer(request) : answer
    if (result instanceof Error) return Promise.reject(result)
    if (result?.then) return result
    return Promise.resolve(result)
  })
}

// The requests the page sent to one endpoint, in order.
export function requestsTo(endpoint) {
  return vi.mocked(apiRequest).mock.calls
    .filter(([path, options]) => endpointFor(path, options?.method || 'GET') === endpoint)
    .map(([path, options]) => ({
      path,
      query: Object.fromEntries(new URL(path, 'http://test.local').searchParams),
      body: options?.body ? JSON.parse(options.body) : undefined,
    }))
}

// Cloudflare R2 accepting each file the browser sends to its upload link.
export function fakeStorage() {
  const put = vi.fn(async () => new Response(null, {
    status: 200, headers: { ETag: `"${'b'.repeat(32)}"` },
  }))
  vi.stubGlobal('fetch', put)
  return put
}

export function signIn() {
  vi.mocked(useAuth).mockReturnValue({
    currentUser: { uid: 'firebase-admin', getIdToken: vi.fn().mockResolvedValue('test-token') },
  })
}

function OfficialGamesPage() {
  return <h1>Official Games</h1>
}

function ManagePage() {
  const location = useLocation()
  return <h1>Official Game Manage {location.pathname}</h1>
}

export function renderPage() {
  const router = createMemoryRouter([
    { path: '/admin/official-games/new', element: <AdminCreateOfficialGamePage /> },
    { path: '/admin/official-games', element: <OfficialGamesPage /> },
    { path: '/admin/official-games/:gameId', element: <ManagePage /> },
  ], { initialEntries: ['/admin/official-games/new'] })
  return { ...render(<RouterProvider router={router} />), router }
}

// The date `days` after today in Chicago, as the date picker takes it.
export function daysFromToday(days) {
  const today = new Intl.DateTimeFormat('en-CA', { timeZone: CHICAGO }).format(new Date())
  const date = new Date(`${today}T12:00:00Z`)
  date.setUTCDate(date.getUTCDate() + days)
  return date.toISOString().slice(0, 10)
}

export function nextButton() {
  return screen.getByRole('button', { name: /^Next/ })
}

// Fill the game step the way staff do and continue.
export async function fillGameStep(user, values = {}) {
  const game = {
    date: daysFromToday(7),
    startTime: '19:00',
    endTime: '20:30',
    format: '7v7',
    playerGroup: 'coed',
    skillLevel: 'intermediate',
    environment: 'outdoor',
    totalSpots: '16',
    price: '15',
    ...values,
  }
  fireEvent.change(screen.getByLabelText('Date'), { target: { value: game.date } })
  await user.selectOptions(screen.getByRole('combobox', { name: 'Start time' }), game.startTime)
  await user.selectOptions(screen.getByRole('combobox', { name: 'End time' }), game.endTime)
  await user.selectOptions(screen.getByRole('combobox', { name: 'Format' }), game.format)
  await user.selectOptions(screen.getByRole('combobox', { name: 'Player group' }), game.playerGroup)
  await user.selectOptions(screen.getByRole('combobox', { name: 'Skill level' }), game.skillLevel)
  await user.selectOptions(screen.getByRole('combobox', { name: 'Indoor or outdoor' }), game.environment)
  await user.selectOptions(screen.getByRole('combobox', { name: 'Total spots' }), game.totalSpots)
  const price = screen.getByRole('textbox', { name: 'Price per player' })
  await user.clear(price)
  await user.type(price, game.price)
  return game
}

// Choose Create new venue and enter its location.
export async function enterNewVenue(user, values = {}) {
  const location = {
    name: 'Union Park',
    street: '1501 W Randolph St',
    city: 'Chicago',
    state: 'IL',
    zip: '60607',
    neighborhood: 'West Loop',
    ...values,
  }
  await user.click(screen.getByRole('button', { name: 'Create new venue' }))
  if (location.name) await user.type(screen.getByLabelText('Venue name'), location.name)
  if (location.street) await user.type(screen.getByLabelText('Street address'), location.street)
  if (location.city) await user.type(screen.getByLabelText('City'), location.city)
  if (location.state) await user.selectOptions(screen.getByLabelText('State'), location.state)
  if (location.zip) await user.type(screen.getByLabelText('ZIP code'), location.zip)
  if (location.neighborhood) {
    await user.type(screen.getByLabelText('Neighborhood (optional)'), location.neighborhood)
  }
  return location
}

// The body the page sent with its creation request.
export function sentGame() {
  const sent = requestsTo(CREATE)
  expect(sent).toHaveLength(1)
  return sent[0].body
}
