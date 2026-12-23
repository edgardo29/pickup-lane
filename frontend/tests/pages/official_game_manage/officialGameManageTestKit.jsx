// Helpers for Official Game Manage tests: made-up backend answers, the page in
// a router with the real admin access check and identity confirmation, and the
// steps staff take.
//
// Each test file must also mock the API client and sign-in:
//   vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
//     ...(await importOriginal()), apiRequest: vi.fn(),
//   }))
//   vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))

import { render, screen, within } from '@testing-library/react'
import { createMemoryRouter, RouterProvider, useLocation } from 'react-router-dom'
import { afterEach, expect, vi } from 'vitest'
import { ApiRequestError, apiRequest } from '../../../src/lib/apiClient.js'
import { useAuth } from '../../../src/hooks/useAuth.js'
import { StepUpProvider } from '../../../src/context/StepUpProvider.jsx'
import AdminAccessProvider from '../../../src/pages/admin/shared/AdminAccessProvider.jsx'
import AdminOfficialGamePage from '../../../src/pages/admin/official-games/manage/AdminOfficialGamePage.jsx'
import GameDetailsPage from '../../../src/pages/browse-games/GameDetailsPage.jsx'
import { checkBackendAnswer } from '../../backendFields.js'
import backendFields from './backend_fields.json'

const GAMES = '/admin/official-games/{game_id}'
export const ADMIN_ME = 'GET /admin/me'
export const GAME = `GET ${GAMES}`
export const PARTICIPANTS = `GET ${GAMES}/participants`
export const BOOKINGS = `GET ${GAMES}/bookings`
export const WAITLIST = `GET ${GAMES}/waitlist`
export const MONEY = `GET ${GAMES}/money`
export const USER_SEARCH = `GET ${GAMES}/user-search`
export const ASSIGN_HOST = `POST ${GAMES}/host`
export const REMOVE_HOST = `POST ${GAMES}/host/remove`
export const ADD_PLAYER = `POST ${GAMES}/players`
export const REMOVAL_PREVIEW = `POST ${GAMES}/participants/{participant_id}/remove-preview`
export const REMOVE = `POST ${GAMES}/participants/{participant_id}/remove`
export const CANCEL_PREVIEW = `POST ${GAMES}/cancel-preview`
export const CANCEL = `POST ${GAMES}/cancel`
export const CHANGE_REQUESTS = `GET ${GAMES}/change-removal-requests`
export const CHANGE_PREVIEW = `POST ${GAMES}/change-removal-requests/{request_id}/preview`
export const CHANGE_PROCESS = `POST ${GAMES}/change-removal-requests/{request_id}/process`
export const CHANGE_CLOSE = `POST ${GAMES}/change-removal-requests/{request_id}/close`
export const CHAT_SUMMARY = `GET ${GAMES}/chat/summary`
export const CHAT_MESSAGES = `GET ${GAMES}/chat/messages`
export const CHAT_CONTENT = `GET ${GAMES}/chat/messages/{message_id}/content`
export const CHAT_REVIEW = `POST ${GAMES}/chat/messages/{message_id}/review`
export const CHAT_REMOVE = `POST ${GAMES}/chat/messages/{message_id}/remove`
export const CHAT_RESTORE = `POST ${GAMES}/chat/messages/{message_id}/restore`
export const VENUE_IMAGES = 'GET /venue-images'
export const ACTIVITY = 'GET /admin/actions/log'

const UUID = '[0-9a-f-]{36}'
const ENDPOINT_PATTERNS = [
  [`/participants/${UUID}/remove-preview$`, '/participants/{participant_id}/remove-preview'],
  [`/participants/${UUID}/remove$`, '/participants/{participant_id}/remove'],
  [`/change-removal-requests/${UUID}/preview$`, '/change-removal-requests/{request_id}/preview'],
  [`/change-removal-requests/${UUID}/process$`, '/change-removal-requests/{request_id}/process'],
  [`/change-removal-requests/${UUID}/close$`, '/change-removal-requests/{request_id}/close'],
  [`/chat/messages/${UUID}/content$`, '/chat/messages/{message_id}/content'],
  [`/chat/messages/${UUID}/(review|remove|restore)$`, '/chat/messages/{message_id}/$1'],
  // Game Details, where the official host takes part like any player.
  [`^/games/${UUID}/(participants|change-review|leave)$`, '/games/{game_id}/$1'],
  [`^/games/${UUID}$`, '/games/{game_id}'],
  [`^/venues/${UUID}$`, '/venues/{venue_id}'],
  [`^/game-chats/for-game/${UUID}$`, '/game-chats/for-game/{game_id}'],
]

function endpointFor(path, method = 'GET') {
  let { pathname } = new URL(path, 'http://test.local')
  pathname = pathname.replace(new RegExp(`^/admin/official-games/${UUID}`), GAMES)
  for (const [pattern, template] of ENDPOINT_PATTERNS) {
    pathname = pathname.replace(new RegExp(pattern), template)
  }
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

export const ADMIN_ID = id(999)
export const GAME_ID = id(1)
export const VENUE_ID = id(2)
const OTHER_GAME_ID = id(3)
const CHICAGO = 'America/Chicago'
const DAY = 24 * 60 * 60 * 1000

// Chicago's offset at an instant (-06:00 in winter, -05:00 in summer).
function chicagoOffset(instant) {
  return new Intl.DateTimeFormat('en-US', { timeZone: CHICAGO, timeZoneName: 'longOffset' })
    .formatToParts(new Date(instant))
    .find((part) => part.type === 'timeZoneName')
    .value.replace('GMT', '')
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

function chicagoDate(instant) {
  return new Intl.DateTimeFormat('en-CA', { timeZone: CHICAGO }).format(new Date(instant))
}

// 7:00 PM in Chicago `days` after today, as a UTC instant.
export function eveningIn(days) {
  const today = chicagoDate(Date.now())
  const date = new Date(`${today}T12:00:00Z`)
  date.setUTCDate(date.getUTCDate() + days)
  const day = date.toISOString().slice(0, 10)
  return new Date(`${day}T19:00:00${chicagoOffset(`${day}T12:00:00Z`)}`).getTime()
}

const CREATED = Date.now() - 10 * DAY

// An official game as staff created it, two days out unless `startsAt` says
// otherwise, with no host.
export function officialGame(overrides = {}) {
  const { startsAt = eveningIn(2), minutes = 90, ...fields } = overrides
  return {
    id: GAME_ID,
    game_type: 'official',
    payment_collection_type: 'in_app',
    game_status: 'active',
    public_visibility_status: 'visible',
    join_enforcement_status: 'open',
    title: 'Union Park 7v7',
    description: null,
    venue_id: VENUE_ID,
    venue_name_snapshot: 'Union Park',
    address_snapshot: '1501 W Randolph St, Chicago, IL 60607',
    city_snapshot: 'Chicago',
    state_snapshot: 'IL',
    neighborhood_snapshot: 'West Loop',
    host_user_id: null,
    created_by_user_id: ADMIN_ID,
    starts_at: storedTime(startsAt),
    ends_at: storedTime(startsAt + minutes * 60 * 1000),
    starts_on_local: chicagoDate(startsAt),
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
    published_at: storedTime(CREATED),
    cancelled_at: null,
    cancelled_by_user_id: null,
    cancellation_source: null,
    cancel_reason: null,
    completed_at: null,
    completed_by_user_id: null,
    created_at: storedTime(CREATED),
    updated_at: storedTime(CREATED),
    deleted_at: null,
    ...fields,
  }
}

// A game that is no longer active. Staff cancelled it, or it ended.
export function historicalGame(status) {
  const fields = { game_status: status }
  if (status === 'cancelled') {
    Object.assign(fields, {
      cancelled_at: storedTime(Date.now() - 60_000),
      cancelled_by_user_id: ADMIN_ID,
      cancellation_source: 'admin',
      cancel_reason: 'Field closed',
    })
  } else {
    // State set by hand: no app workflow reaches it yet
    fields.startsAt = eveningIn(-2)
    if (status === 'completed') fields.completed_at = storedTime(Date.now() - 60_000)
  }
  return officialGame(fields)
}

// The game as the game endpoint answers: with the host's account status.
export function gameAnswer(game = officialGame(), hostAccountStatus = null) {
  return { game, host_account_status: game.host_user_id ? hostAccountStatus ?? 'active' : null }
}

// A roster row. Players are numbered: player(3) is "Player 3" with user
// id(100 + 3) on booking id(200 + 3).
export function player(number, overrides = {}) {
  const joined = CREATED + number * 60 * 1000
  return {
    id: id(500 + number),
    game_id: GAME_ID,
    booking_id: id(200 + number),
    participant_type: 'registered_user',
    user_id: id(100 + number),
    guest_name: null,
    guest_email: null,
    guest_phone: null,
    guest_of_user_id: null,
    display_name_snapshot: `Player ${number}`,
    user_email: `player${number}@example.com`,
    participant_status: 'confirmed',
    attendance_status: 'unknown',
    cancellation_type: 'none',
    price_cents: 1500,
    currency: 'USD',
    roster_order: number,
    joined_at: storedTime(joined),
    confirmed_at: storedTime(joined),
    cancelled_at: null,
    checked_in_at: null,
    marked_attendance_by_user_id: null,
    attendance_decided_at: null,
    attendance_notes: null,
    created_at: storedTime(joined),
    updated_at: storedTime(joined),
    ...overrides,
  }
}

const DEPARTURES = {
  on_time: { participant_status: 'cancelled', cancellation_type: 'on_time' },
  late: { participant_status: 'late_cancelled', cancellation_type: 'late' },
  removed: { participant_status: 'removed', cancellation_type: 'admin_cancelled' },
  game_cancelled: { participant_status: 'cancelled', cancellation_type: 'admin_cancelled' },
}

// A roster row after its person left on time or late, staff removed them, or
// staff cancelled the game. Unless a test gives the time, they left 30 seconds
// after joining, before the next numbered player joined.
export function departed(row, how, at = storedTime(Date.parse(row.joined_at) + 30_000)) {
  return {
    ...row,
    ...DEPARTURES[how],
    attendance_status: 'not_applicable',
    cancelled_at: at,
    updated_at: at,
  }
}

// The players who fill every spot of a 3v3 game.
export function sixPlayers(firstNumber = 1) {
  return Array.from({ length: 6 }, (_, index) => player(firstNumber + index))
}

export const THREE_A_SIDE = { title: 'Union Park 3v3', format_label: '3v3', total_spots: 6 }

// The roster row of a person waiting on the waitlist.
export function waiting(row, entry) {
  return {
    ...row,
    participant_status: 'waitlisted',
    attendance_status: 'not_applicable',
    roster_order: null,
    joined_at: entry.joined_at,
    confirmed_at: null,
    created_at: entry.joined_at,
    updated_at: entry.joined_at,
  }
}

// A guest a player brought on their own booking. The server numbers each
// player's guests in their names.
export function guestOf(owner, number, overrides = {}) {
  const { guestNumber = 1, ...fields } = overrides
  return player(number, {
    participant_type: 'guest',
    user_id: null,
    user_email: null,
    booking_id: owner.booking_id,
    guest_of_user_id: owner.user_id,
    guest_name: `Guest ${number}`,
    display_name_snapshot: `${owner.display_name_snapshot} guest ${guestNumber}`,
    ...fields,
  })
}

// A player staff added: a free spot.
export function staffAdded(number, overrides = {}) {
  return player(number, { participant_type: 'admin_added', price_cents: 0, ...overrides })
}

// A booking as the bookings endpoint answers.
export function booking(number, overrides = {}) {
  const booked = CREATED + number * 60 * 1000
  return {
    id: id(200 + number),
    game_id: GAME_ID,
    buyer_user_id: id(100 + number),
    booking_status: 'confirmed',
    payment_status: 'paid',
    reservation_status: 'confirmed',
    participant_count: 1,
    subtotal_cents: 1500,
    platform_fee_cents: 0,
    discount_cents: 0,
    total_cents: 1500,
    currency: 'USD',
    price_per_player_snapshot_cents: 1500,
    platform_fee_snapshot_cents: 0,
    booked_at: storedTime(booked),
    expires_at: null,
    cancelled_at: null,
    cancelled_by_user_id: null,
    cancel_reason: null,
    created_at: storedTime(booked),
    updated_at: storedTime(booked),
    ...overrides,
  }
}

// A waitlist entry as the waitlist endpoint answers.
export function waitlistEntry(number, overrides = {}) {
  const joined = CREATED + DAY + number * 60 * 1000
  return {
    id: id(700 + number),
    game_id: GAME_ID,
    user_id: id(100 + number),
    party_size: 1,
    position: number,
    waitlist_status: 'active',
    joined_at: storedTime(joined),
    promoted_at: null,
    promotion_expires_at: null,
    promoted_booking_id: null,
    cancelled_at: null,
    expired_at: null,
    auto_charge_consent_at: storedTime(joined),
    auto_charge_consent_version: 'waitlist-auto-charge-v1',
    authorized_payment_method_brand: 'visa',
    authorized_payment_method_last4: '4242',
    authorized_amount_cents: 1500,
    created_at: storedTime(joined),
    updated_at: storedTime(joined),
    ...overrides,
  }
}

// The money records of one player, as the server saves them. Player `number`
// pays for a $15 spot with $10 by card and a $5 game credit staff gave them for
// a booking on another game, then leaves on time for a refund: the card part is
// refunded and the credit is restored.
export function payment(number, overrides = {}) {
  const paid = CREATED + number * 60 * 1000
  return {
    id: id(800 + number),
    payer_user_id: id(100 + number),
    booking_id: id(200 + number),
    game_id: null,
    payment_type: 'booking',
    provider: 'stripe',
    provider_payment_intent_id: `pi_test_${number}`,
    provider_charge_id: `ch_test_${number}`,
    provider_customer_id: `cus_test_${number}`,
    provider_status: 'succeeded',
    amount_cents: 1000,
    currency: 'USD',
    payment_status: 'succeeded',
    paid_at: storedTime(paid),
    failure_code: null,
    failure_message: null,
    idempotency_key: `checkout:${id(200 + number)}:payment_intent`,
    creation_fingerprint: 'f'.repeat(64),
    metadata: { source: 'game_checkout' },
    created_at: storedTime(paid),
    updated_at: storedTime(paid),
    ...overrides,
  }
}

export function refund(number, overrides = {}) {
  const requested = CREATED + DAY + number * 60 * 1000
  return {
    id: id(900 + number),
    payment_id: id(800 + number),
    booking_id: id(200 + number),
    participant_id: null,
    host_publish_fee_id: null,
    requested_by_user_id: id(100 + number),
    approved_by_user_id: null,
    amount_cents: 1000,
    currency: 'USD',
    refund_reason: 'player_cancelled',
    refund_status: 'succeeded',
    provider: 'stripe',
    provider_refund_id: `re_test_${number}`,
    provider_charge_id: `ch_test_${number}`,
    provider_status: 'succeeded',
    provider_status_observed_at: storedTime(requested + 60_000),
    provider_attempt_started_at: storedTime(requested),
    current_attempt_number: 1,
    stripe_request_key: `refund:${id(900 + number)}:attempt:1`,
    origin_workflow: 'player_cancellation',
    origin_operation_key: `player_cancellation:${id(200 + number)}:payment:${id(800 + number)}`,
    automatic_mutation_blocked_at: null,
    automatic_mutation_blocked_reason: null,
    last_refund_event_at: storedTime(requested + 60_000),
    requested_at: storedTime(requested),
    approved_at: storedTime(requested),
    refunded_at: storedTime(requested + 60_000),
    created_at: storedTime(requested),
    updated_at: storedTime(requested + 60_000),
    ...overrides,
  }
}

export function credit(number, overrides = {}) {
  const issued = CREATED - DAY + number * 60 * 1000
  return {
    id: id(1000 + number),
    user_id: id(100 + number),
    amount_cents: 500,
    available_cents: 500,
    currency: 'USD',
    credit_reason: 'admin_credit',
    credit_status: 'active',
    source_booking_id: id(2200 + number),
    source_game_id: OTHER_GAME_ID,
    source_payment_id: null,
    issued_by_user_id: ADMIN_ID,
    idempotency_key: `admin-credit:${ADMIN_ID}:${id(100 + number)}:${id(2300 + number)}`,
    note: 'Goodwill credit',
    reversed_at: null,
    reversed_by_user_id: null,
    created_at: storedTime(issued),
    updated_at: refund(number).requested_at,
    ...overrides,
  }
}

export function creditUsage(number, overrides = {}) {
  const used = CREATED + number * 60 * 1000
  return {
    id: id(1100 + number),
    game_credit_id: id(1000 + number),
    booking_id: id(200 + number),
    game_id: GAME_ID,
    payment_id: id(800 + number),
    original_usage_id: null,
    usage_type: 'redeem',
    usage_status: 'redeemed',
    amount_cents: 500,
    currency: 'USD',
    reason_code: null,
    idempotency_key: `usage:${id(200 + number)}`,
    reserved_at: storedTime(used),
    redeemed_at: storedTime(used),
    released_at: null,
    created_at: storedTime(used),
    updated_at: storedTime(used),
    ...overrides,
  }
}

// The credit going back when the player leaves on time.
export function creditRestore(number) {
  const redeemed = creditUsage(number)
  const returned = refund(number).requested_at
  return {
    ...redeemed,
    id: id(1700 + number),
    original_usage_id: redeemed.id,
    usage_type: 'restore',
    usage_status: 'restored',
    reason_code: 'player_cancelled',
    idempotency_key: `restore:${redeemed.booking_id}:usage:${redeemed.id}:player_cancelled`,
    reserved_at: null,
    redeemed_at: null,
    created_at: returned,
    updated_at: returned,
  }
}

// The roster row of the player whose money records those are.
export function leftForRefund(number) {
  return departed(player(number), 'on_time', refund(number).requested_at)
}

export function money({ payments = [], refunds = [], credits = [], usages = [] } = {}) {
  return { payments, refunds, credits, credit_usages: usages, offset: 0, limit: 50, next_offset: null }
}

// A user search result. A user not on the roster can be added and made host.
export function searchResult(number, overrides = {}) {
  const { eligibility, hostEligibility, ...fields } = overrides
  return {
    user_id: id(100 + number),
    display_name: `User ${number}`,
    email: `user${number}@example.com`,
    status: 'active',
    eligibility: { can_add: true, reason: null, ...eligibility },
    host_eligibility: { can_assign: true, reason: null, credit_paid_spot: false, ...hostEligibility },
    ...fields,
  }
}

export function searchAnswer(...results) {
  return { results }
}

// The participant the player-add endpoint creates: a free, confirmed spot.
export function addedParticipant(number, name) {
  return Object.fromEntries(
    Object.entries(staffAdded(number, { display_name_snapshot: name }))
      .filter(([key]) => key !== 'user_email'),
  )
}

// The removal preview for one roster row. Defaults to the only player of a
// 16-spot game, on a card-paid single booking that refunds and removes them.
export function removalPreview(participant, overrides = {}) {
  return {
    game_id: GAME_ID,
    selected_participant_id: participant.id,
    selected_participant_name: participant.display_name_snapshot,
    booking_id: participant.booking_id,
    buyer_user_id: participant.user_id,
    booking_status: 'confirmed',
    booking_payment_status: 'paid',
    removal_scope: 'booking_party',
    classification: 'refund_cash',
    automatic_outcome_available: true,
    allowed_outcomes: ['refund_cash_and_remove_party'],
    blocking_reasons: [],
    affected_participants: [{
      id: participant.id,
      display_name: participant.display_name_snapshot,
      participant_type: participant.participant_type,
      participant_status: participant.participant_status,
      price_cents: participant.price_cents,
      is_selected: true,
    }],
    currency: 'USD',
    booking_total_cents: 1500,
    cash_collected_cents: 1500,
    cash_refunded_cents: 0,
    cash_refund_pending_cents: 0,
    cash_refundable_cents: 1500,
    credit_redeemed_cents: 0,
    credit_reserved_cents: 0,
    credit_released_cents: 0,
    credit_restored_cents: 0,
    credit_reversed_cents: 0,
    credit_restorable_cents: 0,
    credit_issuable_cents: 0,
    payment_statuses: ['succeeded'],
    refund_statuses: [],
    spots_opened: 1,
    available_spots_after_removal: 16,
    active_waitlist_entry_count: 0,
    active_waitlist_player_count: 0,
    next_waitlist_party_size: null,
    waitlist_promotion_possible: false,
    clears_host_designation: false,
    preview_token: 'a'.repeat(64),
    ...overrides,
  }
}

export function removalResult(participant, overrides = {}) {
  return {
    game_id: GAME_ID,
    selected_participant_id: participant.id,
    booking_id: participant.booking_id,
    outcome: 'refund_cash_and_remove_party',
    booking_status: 'cancelled',
    booking_payment_status: 'paid',
    removed_participant_ids: [participant.id],
    refund_created_count: 1,
    refund_approved_count: 1,
    refund_processing_count: 0,
    refund_follow_up_required: false,
    credit_restored_count: 0,
    credit_restored_cents: 0,
    credit_released_cents: 0,
    credit_issued_cents: 0,
    money_issue_ids: [],
    waitlist_advanced_entry_ids: [],
    refunds: [{
      id: id(900 + 1),
      payment_id: id(800 + 1),
      amount_cents: 1500,
      currency: 'USD',
      refund_status: 'approved',
    }],
    ...overrides,
  }
}

export function cancelPreview(overrides = {}) {
  return {
    game_id: GAME_ID,
    game_status: 'active',
    booking_count: 0,
    participant_count: 0,
    waitlist_entry_count: 0,
    cash_refundable_cents: 0,
    credit_restorable_cents: 0,
    credit_releasable_cents: 0,
    refund_follow_up_required: false,
    booking_impacts: [],
    preview_token: 'c'.repeat(64),
    ...overrides,
  }
}

export function bookingImpact(number, overrides = {}) {
  return {
    booking_id: id(200 + number),
    buyer_user_id: id(100 + number),
    booking_status: 'confirmed',
    booking_payment_status: 'paid',
    participant_count: 1,
    payment_statuses: ['succeeded'],
    refund_statuses: [],
    cash_refundable_cents: 1500,
    credit_restorable_cents: 0,
    credit_releasable_cents: 0,
    result_category: 'stripe_refund',
    follow_up_required: false,
    follow_up_reason: null,
    ...overrides,
  }
}

// One booking's result right after cancelling: its card refund still waits for Stripe.
export function bookingResult(number, overrides = {}) {
  return {
    booking_id: id(200 + number),
    buyer_user_id: id(100 + number),
    booking_status: 'cancelled',
    booking_payment_status: 'paid',
    cash_refunded_cents: 0,
    cash_refund_in_progress_cents: 1500,
    credit_restored_cents: 0,
    credit_released_cents: 0,
    result_category: 'stripe_refund_in_progress',
    follow_up_required: false,
    follow_up_reason: null,
    refunds: [cancellationRefund(number)],
    ...overrides,
  }
}

export function cancellationRefund(number, overrides = {}) {
  return {
    id: id(900 + number),
    payment_id: id(800 + number),
    amount_cents: 1500,
    currency: 'USD',
    refund_status: 'approved',
    ...overrides,
  }
}

// What cancelling returns: the cancelled game and what happened to each booking.
export function cancelResult(game, bookingResults = [], overrides = {}) {
  const now = Date.now()
  return {
    game: {
      ...game,
      game_status: 'cancelled',
      cancelled_at: storedTime(now),
      cancelled_by_user_id: ADMIN_ID,
      cancellation_source: 'admin',
      cancel_reason: 'Field closed',
      updated_at: storedTime(now),
    },
    preview_token: 'c'.repeat(64),
    cancelled_booking_count: bookingResults.length,
    cancelled_participant_count: bookingResults.length,
    cancelled_waitlist_entry_count: 0,
    refund_created_count: 0,
    refund_approved_count: 0,
    refund_processing_count: 0,
    refund_failed_count: 0,
    refund_missing_charge_count: 0,
    credit_restored_count: 0,
    credit_restored_cents: 0,
    credit_released_count: 0,
    credit_released_cents: 0,
    notified_user_count: bookingResults.length,
    refund_follow_up_required: false,
    money_issue_ids: [],
    booking_results: bookingResults,
    ...overrides,
  }
}

// A player's request to leave because staff changed the game.
export function changeRequest(participant, overrides = {}) {
  return {
    id: id(1200 + participant.roster_order),
    booking_id: participant.booking_id,
    booking_status: 'confirmed',
    requester_user_id: participant.user_id,
    requester_name: participant.display_name_snapshot,
    requester_email: participant.user_email,
    relief_choice: 'original_payment_method',
    request_status: 'pending',
    party_size: 1,
    submitted_at: storedTime(Date.now() - 60 * 60 * 1000),
    processed_at: null,
    ...overrides,
  }
}

// The paged change requests endpoint answering from every request of the game.
export function changeRequestPages(requests) {
  return ({ query }) => {
    const offset = Number(query.offset)
    const limit = Number(query.limit)
    return {
      requests: requests.slice(offset, offset + limit),
      offset,
      limit,
      has_more: offset + limit < requests.length,
    }
  }
}

export function changePreview(request, party, overrides = {}) {
  return {
    request,
    party: party.map((participant) => ({
      id: participant.id,
      display_name: participant.display_name_snapshot,
      participant_type: participant.participant_type,
      participant_status: participant.participant_status,
      price_cents: participant.price_cents,
      is_selected: participant.user_id === request.requester_user_id,
    })),
    currency: 'USD',
    return_cents: 1500,
    cash_refund_cents: 1500,
    credit_restore_cents: 0,
    credit_issue_cents: 0,
    can_process: true,
    can_close: false,
    blocking_reason: null,
    preview_token: 'b'.repeat(64),
    ...overrides,
  }
}

export function changeResult(request, party, overrides = {}) {
  return {
    request: { ...request, request_status: 'processing', booking_status: 'cancelled', party_size: 0 },
    removed_participant_ids: party.map((participant) => participant.id),
    cash_refund_cents: 1500,
    credit_returned_cents: 0,
    refund_follow_up_required: false,
    money_issue_ids: [],
    ...overrides,
  }
}

export function chatSummary(overrides = {}) {
  return {
    chat_status: 'active',
    message_count: 0,
    needs_review_count: 0,
    removed_count: 0,
    ...overrides,
  }
}

// A message too long for the message list, which shows its first 157
// characters followed by "...".
export const LONG_MESSAGE = 'You are all going to lose tonight, and nobody on your side should show up here again, '
  + 'because every one of you plays like it is your first time touching a ball. Stay home.'
export const LONG_EXCERPT = `${LONG_MESSAGE.slice(0, 157).trimEnd()}...`

// Chat messages are listed newest first, so message 1 is the newest.
export function chatMessage(number, overrides = {}) {
  return {
    id: id(1300 + number),
    sender_display_name: `Player ${number}`,
    message_excerpt: `Message ${number}`,
    created_at: storedTime(CREATED + DAY - number * 60 * 1000),
    visibility_status: 'visible',
    review_status: 'clear',
    removed_source: null,
    detections: [],
    ...overrides,
  }
}

// What staff removing a message saves on it.
export const REMOVED_BY_STAFF = {
  visibility_status: 'removed', removed_source: 'admin', review_status: 'reviewed',
}

export function chatPage(messages, { offset = 0, total = messages.length } = {}) {
  return { messages, total_count: total, offset, limit: 20 }
}

export function moderationResult(messageId) {
  return { message_id: messageId, audit_action_id: id(1400), idempotent_replay: false }
}

export function activityAction(number, overrides = {}) {
  return {
    id: id(1500 + number),
    action_label: 'Official host assigned',
    target_label: 'Union Park 7v7',
    admin_label: 'Staff Admin',
    reason_preview: null,
    created_at: storedTime(CREATED + number * 60 * 60 * 1000),
    ...overrides,
  }
}

export function activityPage(actions, nextCursor = null) {
  return {
    actions,
    action_type_options: [],
    next_cursor: nextCursor,
    has_more: Boolean(nextCursor),
    limit: 50,
  }
}

// A venue photo's private link, as the server signs it for one hour.
const STORAGE_HOST = 'https://test-account.r2.cloudflarestorage.com/pickup-lane-media'
const SIGNATURE = [
  'X-Amz-Algorithm=AWS4-HMAC-SHA256',
  'X-Amz-Credential=test-access-key%2F20261201%2Fauto%2Fs3%2Faws4_request',
  'X-Amz-Date=20261201T180000Z',
  'X-Amz-Expires=3600',
  'X-Amz-SignedHeaders=host',
  `X-Amz-Signature=${'0'.repeat(64)}`,
].join('&')

export function venueImage(number, { isPrimary = false } = {}) {
  return {
    id: id(600 + number),
    venue_id: VENUE_ID,
    image_url: `${STORAGE_HOST}/venues/${VENUE_ID}/published/${id(600 + number)}/${id(650 + number)}.jpg?${SIGNATURE}`,
    image_role: isPrimary ? 'card' : 'gallery',
    is_primary: isPrimary,
    sort_order: number,
    alt_text: null,
    caption: null,
  }
}

// The error code the server sends for each status, unless the error names its own.
const STATUS_CODES = {
  400: 'API.BAD_REQUEST',
  403: 'AUTH.FORBIDDEN',
  404: 'API.NOT_FOUND',
  409: 'API.CONFLICT',
  503: 'API.SERVICE_UNAVAILABLE',
}

// The backend's error answers, as the API client turns them into errors.
export function apiError(status, detail) {
  const message = typeof detail === 'string' ? detail : detail.message
  const code = typeof detail === 'string' ? STATUS_CODES[status] : detail.code
  return new ApiRequestError(message, { code, detail, status })
}

// The server's messages for the errors these tests fake.
export const REMOVAL_CHANGED = 'Removal impact changed. Review the latest preview before confirming.'
export const HOST_OVERLAP = 'This person already hosts an official game at an overlapping time.'
export const AUDIT_UNAVAILABLE = 'Administrative audit recording is unavailable.'
export const GAME_FULL = 'Cannot add player because the game is already full.'
export const CANCEL_CREDIT_FAILED = 'Game credit could not be restored. The game was not cancelled and a Money Issue was created.'
export const CHANGE_IMPACT_CHANGED = "The request's removal impact changed. Review the latest preview."
export const CHANGE_CREDIT_FAILED = 'Game credit could not be restored. No player was removed; a Money Issue was created.'
export const NO_LONGER_ELIGIBLE = 'This request is no longer eligible because the booking is no longer confirmed for the player who asked to leave.'

// The backend asking for a recent sign-in before a protected action.
export function recentSignInRequired() {
  return apiError(403, {
    code: 'AUTH.RECENT_AUTH_REQUIRED',
    message: 'Confirm your identity to continue.',
  })
}

// The roster, bookings, and waitlist endpoints answer one page of rows. A test
// gives every row of the game; the fake answers the page the request asks for.
const ROWS_KEY = {
  [PARTICIPANTS]: 'participants',
  [BOOKINGS]: 'bookings',
  [WAITLIST]: 'waitlist_entries',
}

function pageOfRows(endpoint, query, answer) {
  if (!(endpoint in ROWS_KEY) || !Array.isArray(answer)) return answer
  const offset = Number(query.offset)
  const limit = Number(query.limit)
  return {
    [ROWS_KEY[endpoint]]: answer.slice(offset, offset + limit),
    offset,
    limit,
    has_more: offset + limit < answer.length,
  }
}

// Answers each request from ``answers[endpoint]``: a value, an error, a
// promise, or a function of the request returning one of those. For the
// roster, bookings, and waitlist the value is every row of the game. The
// page's background requests answer empty unless a test says otherwise.
export function fakeApi(answers = {}) {
  const defaults = {
    [ADMIN_ME]: {
      user_id: ADMIN_ID, role: 'admin', account_status: 'active', role_updated_at: null,
    },
    [GAME]: gameAnswer(),
    [PARTICIPANTS]: [],
    [CHAT_SUMMARY]: chatSummary(),
    [ACTIVITY]: activityPage([]),
    [CHANGE_REQUESTS]: changeRequestPages([]),
    [VENUE_IMAGES]: [],
  }
  const all = { ...defaults, ...answers }
  vi.mocked(apiRequest).mockImplementation((path, options = {}) => {
    const endpoint = endpointFor(path, options.method || 'GET')
    let answer = all[endpoint]
    if (answer === undefined) throw new Error(`No fake answer for ${endpoint}`)
    const request = {
      path,
      query: Object.fromEntries(new URL(path, 'http://test.local').searchParams),
      body: options.body ? JSON.parse(options.body) : undefined,
    }
    // A list of answers is used one per request, the last one repeating.
    if (Array.isArray(answer?.sequence)) {
      const sent = requestsTo(endpoint).length
      answer = answer.sequence[Math.min(sent - 1, answer.sequence.length - 1)]
    }
    const result = typeof answer === 'function' ? answer(request) : answer
    if (result instanceof Error) return Promise.reject(result)
    if (result?.then) return result.then((rows) => pageOfRows(endpoint, request.query, rows))
    return Promise.resolve(pageOfRows(endpoint, request.query, result))
  })
}

// Answers in turn, one per request; the last answer repeats.
export function inTurn(...sequence) {
  return { sequence }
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

export const reauthenticateWithPassword = vi.fn()

export function signIn() {
  reauthenticateWithPassword.mockReset().mockResolvedValue(undefined)
  vi.mocked(useAuth).mockReturnValue({
    appUser: { id: ADMIN_ID, role: 'admin' },
    currentUser: { uid: 'firebase-admin', getIdToken: vi.fn().mockResolvedValue('test-token') },
    isLoading: false,
    getReauthenticationProviderId: () => 'password',
    reauthenticateWithPassword,
    reauthenticateWithGoogle: vi.fn(),
  })
}

function OtherPage() {
  const location = useLocation()
  return <h1>Other page {location.pathname}</h1>
}

export function renderPage(gameId = GAME_ID) {
  const router = createMemoryRouter([
    { path: '/admin/official-games/:gameId', element: <AdminOfficialGamePage /> },
    { path: '*', element: <OtherPage /> },
  ], { initialEntries: [`/admin/official-games/${gameId}`] })
  return {
    ...render(
      <AdminAccessProvider>
        <StepUpProvider>
          <RouterProvider router={router} />
        </StepUpProvider>
      </AdminAccessProvider>,
    ),
    router,
  }
}

// Render the page and wait for the summary. A game with over 100 players takes
// longer than the usual one second to appear when the computer is busy.
export async function openPage(gameId) {
  const view = renderPage(gameId)
  await screen.findByRole('region', { name: 'Official game summary' }, { timeout: 10_000 })
  return view
}

export async function openTab(user, name) {
  await user.click(screen.getByRole('button', { name }))
}

// The value shown next to a label inside a part of the page.
export function fact(container, label) {
  const labelElement = within(container).getByText(label, { selector: 'span, small' })
  return labelElement.parentElement
}

// The exact value shown next to a label, so a check for "$5" cannot also
// match "$50" or "$5 available".
export function factValue(container, label) {
  const labelElement = within(container).getByText(label, { selector: 'span, small' })
  return labelElement.parentElement.textContent.slice(labelElement.textContent.length).trim()
}

// The names in the Roster tab's Active roster or Roster history table, in order.
export function rosterNames(table) {
  return within(screen.getByRole('table', { name: table })).queryAllByRole('row').slice(1)
    .map((row) => within(row).getAllByRole('cell')[0].querySelector('strong').textContent)
}

// Confirm identity in the dialog the page opens.
export async function confirmIdentity(user, actionLabel) {
  const dialog = await screen.findByRole('dialog', { name: 'Confirm identity' })
  expect(dialog).toHaveTextContent(`Confirm identity to ${actionLabel}.`)
  await user.type(within(dialog).getByLabelText('Password'), 'correct-password')
  await user.click(within(dialog).getByRole('button', { name: 'Confirm' }))
}

export async function declineIdentity(user) {
  const dialog = await screen.findByRole('dialog', { name: 'Confirm identity' })
  await user.click(within(dialog).getByRole('button', { name: 'Cancel' }))
}

// Game Details, where staff's chosen host of an official game takes part like
// any confirmed player (Sections 3.4 and 3.5). The answers are what the server
// sends that player; the host is player 3, whose own spot staff added free.
export const DETAILS_GAME = 'GET /games/{game_id}'
export const DETAILS_ROSTER = 'GET /games/{game_id}/participants'
export const LEAVE = 'POST /games/{game_id}/leave'
export const HOST_USER_ID = id(103)
const HOST_BOOKING_ID = id(203)
const CHAT_ID = id(700)

// The game as Game Details reads it: its host, roster counts, and whether
// leaving now would return money to the viewer. After the host leaves, the
// game has no host and none of their places.
export function detailsGame({ places = 1, leavingReturnsMoney = false } = {}) {
  const game = officialGame({ host_user_id: places ? HOST_USER_ID : null, price_per_player_cents: 1000 })
  return {
    id: game.id,
    game_type: game.game_type,
    payment_collection_type: game.payment_collection_type,
    game_status: game.game_status,
    public_visibility_status: game.public_visibility_status,
    join_enforcement_status: game.join_enforcement_status,
    title: game.title,
    description: game.description,
    venue_id: game.venue_id,
    venue_name_snapshot: game.venue_name_snapshot,
    address_snapshot: game.address_snapshot,
    city_snapshot: game.city_snapshot,
    state_snapshot: game.state_snapshot,
    neighborhood_snapshot: game.neighborhood_snapshot,
    starts_at: game.starts_at,
    ends_at: game.ends_at,
    starts_on_local: game.starts_on_local,
    timezone: game.timezone,
    format_label: game.format_label,
    game_player_group: game.game_player_group,
    skill_level: game.skill_level,
    environment_type: game.environment_type,
    total_spots: game.total_spots,
    price_per_player_cents: game.price_per_player_cents,
    currency: game.currency,
    allow_guests: game.allow_guests,
    max_guests_per_booking: game.max_guests_per_booking,
    waitlist_enabled: game.waitlist_enabled,
    is_chat_enabled: game.is_chat_enabled,
    custom_rules_text: game.custom_rules_text,
    custom_cancellation_text: game.custom_cancellation_text,
    game_notes: game.game_notes,
    parking_notes: game.parking_notes,
    cancelled_at: game.cancelled_at,
    cancel_reason: game.cancel_reason,
    host_guest_max: game.host_guest_max,
    host_user_id: game.host_user_id,
    roster_counts: {
      occupied_spots: places,
      spots_remaining: game.total_spots - places,
      waitlist_count: 0,
    },
    viewer_leaving_returns_money: leavingReturnsMoney,
  }
}

// The host's own place on Game Details' roster: staff-added, or booked
// through checkout when they joined before staff made them host.
export function hostPlace(participantType = 'admin_added') {
  return {
    id: id(503),
    game_id: GAME_ID,
    booking_id: HOST_BOOKING_ID,
    participant_type: participantType,
    user_id: HOST_USER_ID,
    guest_of_user_id: null,
    display_name_snapshot: 'Player 3',
    participant_status: 'confirmed',
    cancellation_type: 'none',
    roster_order: 1,
    joined_at: storedTime(CREATED),
    confirmed_at: storedTime(CREATED),
    cancelled_at: null,
  }
}

export function hostGuestPlace() {
  return {
    ...hostPlace(),
    id: id(504),
    participant_type: 'guest',
    user_id: null,
    guest_of_user_id: HOST_USER_ID,
    display_name_snapshot: 'Player 3 guest 1',
    roster_order: 2,
  }
}

// The host's places after they left two days before the game.
export function leftPlaces(...places) {
  return places.map((place) => ({
    ...place,
    participant_status: 'cancelled',
    cancellation_type: 'on_time',
    cancelled_at: storedTime(Date.now()),
  }))
}

// The answer to the host leaving, as the server words it.
export function leftGame({ refundEligible, message }) {
  return {
    status: 'left_game',
    message,
    refund_eligible: refundEligible,
    participant_id: id(503),
    booking_id: HOST_BOOKING_ID,
  }
}

// Answers every request Game Details makes for the signed-in host.
export function fakeGameDetailsApi(answers = {}) {
  fakeApi({
    [DETAILS_GAME]: detailsGame(),
    [DETAILS_ROSTER]: [hostPlace()],
    'GET /game-images': [],
    'GET /venues/{venue_id}': {
      id: VENUE_ID,
      name: 'Union Park',
      address_line_1: '1501 W Randolph St',
      city: 'Chicago',
      state: 'IL',
      postal_code: '60607',
      country_code: 'US',
      neighborhood: 'West Loop',
      latitude: null,
      longitude: null,
      external_place_id: null,
      venue_status: 'approved',
      created_by_user_id: ADMIN_ID,
      approved_by_user_id: ADMIN_ID,
      approved_at: storedTime(CREATED),
      is_active: true,
      created_at: storedTime(CREATED),
      updated_at: storedTime(CREATED),
      deleted_at: null,
    },
    'GET /games/{game_id}/change-review': {
      changes: [], active_request: null, can_request_removal: false,
    },
    'POST /game-chats/for-game/{game_id}': {
      id: CHAT_ID,
      game_id: GAME_ID,
      chat_status: 'active',
      created_at: storedTime(CREATED),
      updated_at: storedTime(CREATED),
      closed_at: null,
      message_count: 0,
      needs_review_count: 0,
      removed_count: 0,
      latest_message_id: null,
      latest_message_at: null,
      latest_message_preview: null,
      unread_count: 0,
      last_read_at: null,
    },
    'GET /chat-messages': [],
    ...answers,
  })
}

// Sign in as the host, a verified player with a complete profile.
export function signInAsHost() {
  vi.mocked(useAuth).mockReturnValue({
    appUser: {
      id: HOST_USER_ID,
      role: 'player',
      account_status: 'active',
      first_name: 'Player',
      last_name: 'Three',
      date_of_birth: '1990-01-01',
    },
    currentUser: {
      uid: 'firebase-player-3',
      emailVerified: true,
      getIdToken: vi.fn().mockResolvedValue('test-token'),
    },
    isLoading: false,
  })
}

// Open Game Details and wait for the game.
export async function openGameDetails() {
  const router = createMemoryRouter([
    { path: '/games/:gameId', element: <GameDetailsPage /> },
    { path: '/games/:gameId/checkout', element: <h1>Game Checkout</h1> },
    { path: '*', element: <OtherPage /> },
  ], { initialEntries: [`/games/${GAME_ID}`] })
  render(<RouterProvider router={router} />)
  await screen.findByRole('heading', { name: 'Union Park 7v7' })
  return router
}
