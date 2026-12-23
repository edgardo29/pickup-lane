import { act, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import {
  AUDIT_UNAVAILABLE,
  CANCEL,
  CANCEL_CREDIT_FAILED,
  CANCEL_PREVIEW,
  GAME,
  PARTICIPANTS,
  THREE_A_SIDE,
  WAITLIST,
  apiError,
  bookingImpact,
  bookingResult,
  cancelPreview,
  cancelResult,
  cancellationRefund,
  confirmIdentity,
  declineIdentity,
  departed,
  fact,
  fakeApi,
  gameAnswer,
  guestOf,
  inTurn,
  officialGame,
  openPage,
  openTab,
  player,
  recentSignInRequired,
  renderPage,
  requestsTo,
  rosterNames,
  signIn,
  factValue,
  waiting,
  waitlistEntry,
} from './officialGameManageTestKit.jsx'

vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
  ...(await importOriginal()), apiRequest: vi.fn(),
}))
vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))

beforeEach(() => {
  signIn()
})

it('F30-45: Cancel game disables when the game starts while the page stays open', async () => {
  // Hold the browser clock and the page's start-time timer, and move them on purpose.
  vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'] })
  fakeApi({ [GAME]: gameAnswer(officialGame({ startsAt: Date.now() + 60_000 })) })

  renderPage()
  await act(() => vi.advanceTimersByTimeAsync(0))
  expect(screen.getByRole('region', { name: 'Official game summary' })).toBeInTheDocument()

  const cancel = screen.getByRole('button', { name: 'Cancel game' })
  await act(() => vi.advanceTimersByTimeAsync(59_999))
  expect(cancel).toBeEnabled()
  await act(() => vi.advanceTimersByTimeAsync(1))
  expect(cancel).toBeDisabled()
  expect(cancel).toHaveAccessibleDescription('Games cannot be cancelled after start time.')
  expect(screen.getByText('Games cannot be cancelled after start time.')).toBeVisible()
  expect(requestsTo(CANCEL_PREVIEW)).toHaveLength(0)
})

function cancelDialog() {
  return screen.getByRole('dialog', { name: /official game/i })
}

function bookingRows() {
  const rows = within(cancelDialog()).getByLabelText('Cancellation booking impact')
  return [...rows.children].map((row) => row.textContent)
}

async function openCancel(user) {
  await openPage()
  await user.click(screen.getByRole('button', { name: 'Cancel game' }))
  await within(cancelDialog()).findByText('Bookings')
}

async function confirmCancel(user, reason = 'Field closed') {
  await user.type(within(cancelDialog()).getByRole('textbox', { name: /Internal reason/ }), reason)
  await user.click(within(cancelDialog()).getByRole('button', { name: 'Cancel game' }))
}

// A roster row the cancellation just ended.
function cancelledWith(game) {
  return (row) => departed(row, 'game_cancelled', game.cancelled_at)
}

// The spot of a player whose card payment is not finished yet.
const PAYMENT_NOT_FINISHED = {
  participant_status: 'pending_payment',
  attendance_status: 'not_applicable',
  roster_order: null,
  confirmed_at: null,
}

// A game with these players, whose cancellation the backend carries out on the
// second request, after asking for a recent sign-in on the first.
function cancellableGame(players, results, overrides = {}) {
  let game = officialGame()
  let roster = players
  return {
    [GAME]: () => gameAnswer(game),
    [PARTICIPANTS]: () => roster,
    [CANCEL]: inTurn(recentSignInRequired(), () => {
      const result = cancelResult(game, results, overrides)
      game = result.game
      roster = roster.map(cancelledWith(game))
      return result
    }),
  }
}

// Player 1's booking, paid entirely with $10 of game credit.
function paidWithCreditPreview() {
  return cancelPreview({
    booking_count: 1,
    participant_count: 1,
    credit_restorable_cents: 1000,
    booking_impacts: [bookingImpact(1, {
      payment_statuses: [],
      cash_refundable_cents: 0,
      credit_restorable_cents: 1000,
      result_category: 'credit_restore',
    })],
  })
}

describe('cancellation preview', () => {
  it('F30-40: the cancellation preview shows what is affected, the money returned, and the result for each booking', async () => {
    // Six places at $10 fill the game. Player 1 paid $25 by card and $5 with
    // game credit for three; Player 4 holds three in checkout, $3 of it with
    // game credit. Player 7 is waiting, on a booking of their own.
    const price = { price_cents: 1000 }
    const paid = player(1, price)
    const holding = player(4, { ...price, ...PAYMENT_NOT_FINISHED })
    const entry = waitlistEntry(7, { position: 1, authorized_amount_cents: 1000 })
    fakeApi({
      [GAME]: gameAnswer(officialGame({ ...THREE_A_SIDE, price_per_player_cents: 1000 })),
      [PARTICIPANTS]: [
        paid, guestOf(paid, 2, price), guestOf(paid, 3, { ...price, guestNumber: 2 }),
        holding,
        guestOf(holding, 5, { ...price, ...PAYMENT_NOT_FINISHED }),
        guestOf(holding, 6, { ...price, ...PAYMENT_NOT_FINISHED, guestNumber: 2 }),
        waiting(player(7, price), entry),
      ],
      [WAITLIST]: [entry],
      [CANCEL_PREVIEW]: cancelPreview({
        booking_count: 3,
        participant_count: 7,
        waitlist_entry_count: 1,
        cash_refundable_cents: 2500,
        credit_restorable_cents: 500,
        credit_releasable_cents: 300,
        booking_impacts: [
          bookingImpact(1, {
            participant_count: 3,
            cash_refundable_cents: 2500,
            credit_restorable_cents: 500,
            result_category: 'stripe_refund_and_credit_restore',
          }),
          bookingImpact(4, {
            booking_status: 'pending_payment',
            booking_payment_status: 'requires_action',
            participant_count: 3,
            payment_statuses: ['requires_action'],
            cash_refundable_cents: 0,
            credit_releasable_cents: 300,
            result_category: 'pending_hold_release',
          }),
          bookingImpact(7, {
            booking_status: 'waitlisted',
            booking_payment_status: 'unpaid',
            payment_statuses: [],
            cash_refundable_cents: 0,
            result_category: 'cancel_only',
          }),
        ],
      }),
    })
    const user = userEvent.setup()

    await openCancel(user)

    const totals = fact(cancelDialog(), 'Bookings').parentElement
    expect(factValue(totals, 'Bookings')).toBe('3')
    expect(factValue(totals, 'Roster rows')).toBe('7')
    expect(factValue(totals, 'Waitlist rows')).toBe('1')
    expect(factValue(totals, 'Cash')).toBe('$25')
    expect(factValue(totals, 'Credit restore')).toBe('$5')
    expect(factValue(totals, 'Credit release')).toBe('$3')
    expect(bookingRows()).toEqual([
      'Refund cash + restore creditPaidCash$25Credit$5',
      'Release pending holdRequires ActionCash$0Credit$3',
      'Cancel onlyUnpaidCash$0Credit$0',
    ])
    expect(requestsTo(CANCEL)).toHaveLength(0)
  })

  it('F30-43: the cancellation reason stops at 500 characters', async () => {
    fakeApi({ [CANCEL_PREVIEW]: cancelPreview() })
    const user = userEvent.setup()
    await openCancel(user)

    const reason = within(cancelDialog()).getByRole('textbox', { name: /Internal reason/ })
    await user.click(reason)
    await user.paste('x'.repeat(501))

    expect(reason).toHaveValue('x'.repeat(500))
  })

  it('F30-49: when the cancellation preview view cannot be recorded, the preview shows an error and cannot be confirmed', async () => {
    fakeApi({ [CANCEL_PREVIEW]: apiError(503, AUDIT_UNAVAILABLE) })
    const user = userEvent.setup()
    await openPage()

    await user.click(screen.getByRole('button', { name: 'Cancel game' }))

    await waitFor(() => expect(cancelDialog()).toHaveTextContent(AUDIT_UNAVAILABLE))
    expect(within(cancelDialog()).queryByText('Bookings')).not.toBeInTheDocument()
    expect(within(cancelDialog()).queryByText('Cash')).not.toBeInTheDocument()
    await user.type(within(cancelDialog()).getByRole('textbox', { name: /Internal reason/ }), 'Field closed')
    expect(within(cancelDialog()).getByRole('button', { name: 'Cancel game' })).toBeDisabled()
  })
})

describe('confirming the cancellation', () => {
  it('F30-43: confirming the cancellation is disabled while the reason is empty or only spaces', async () => {
    fakeApi({ [CANCEL_PREVIEW]: cancelPreview() })
    const user = userEvent.setup()
    await openCancel(user)
    const confirm = within(cancelDialog()).getByRole('button', { name: 'Cancel game' })

    expect(confirm).toBeDisabled()
    await user.type(within(cancelDialog()).getByRole('textbox', { name: /Internal reason/ }), '   ')
    expect(confirm).toBeDisabled()
    await user.type(within(cancelDialog()).getByRole('textbox', { name: /Internal reason/ }), 'Field closed')
    expect(confirm).toBeEnabled()
    expect(requestsTo(CANCEL)).toHaveLength(0)
  })

  it('F30-40: confirming the cancellation asks for identity confirmation, sends the preview token and reason, and shows the cancelled result', async () => {
    fakeApi({
      [CANCEL_PREVIEW]: cancelPreview({ booking_count: 1, participant_count: 1, cash_refundable_cents: 1500, booking_impacts: [bookingImpact(1)] }),
      ...cancellableGame([player(1)], [bookingResult(1)], { refund_created_count: 1, refund_approved_count: 1 }),
    })
    const user = userEvent.setup()
    await openCancel(user)

    await confirmCancel(user)
    expect(await screen.findByRole('dialog', { name: 'Confirm identity' })).toBeInTheDocument()
    await confirmIdentity(user, 'cancel this official game')

    expect(await screen.findByRole('dialog', { name: 'Official game cancelled' })).toBeInTheDocument()
    expect(bookingRows()).toEqual(['Refund in progressPaidCash$15Credit$0'])
    expect(screen.getByRole('status')).toHaveTextContent(/^Official game cancelled\.$/)
    expect(cancelDialog()).not.toHaveTextContent('Money Issue')
    expect(requestsTo(CANCEL).map((sent) => sent.body)).toEqual([
      { preview_token: 'c'.repeat(64), reason: 'Field closed' },
      { preview_token: 'c'.repeat(64), reason: 'Field closed' },
    ])
    expect(screen.getByRole('button', { name: 'Cancel game', hidden: true })).toBeDisabled()
  })

  it('F30-40: after a cancellation, the game shows as cancelled and its players move to History', async () => {
    const booked = player(1)
    let roster = [booked]
    let game = officialGame()
    fakeApi({
      [GAME]: () => gameAnswer(game),
      [PARTICIPANTS]: () => roster,
      [CANCEL_PREVIEW]: cancelPreview({ booking_count: 1, participant_count: 1, cash_refundable_cents: 1500, booking_impacts: [bookingImpact(1)] }),
      [CANCEL]: () => {
        const result = cancelResult(game, [bookingResult(1)], { refund_created_count: 1, refund_approved_count: 1 })
        game = result.game
        roster = roster.map(cancelledWith(game))
        return result
      },
    })
    const user = userEvent.setup()
    await openCancel(user)

    await confirmCancel(user)
    await screen.findByRole('dialog', { name: 'Official game cancelled' })
    await user.click(within(cancelDialog()).getByRole('button', { name: 'Close' }))

    const overview = screen.getByRole('region', { name: 'Official game overview' })
    expect(factValue(overview, 'Status')).toBe('Cancelled')
    expect(fact(overview, 'Roster')).toHaveTextContent(/^Roster0/)
    await openTab(user, 'Roster')
    expect(rosterNames('Active roster')).toEqual([])
    await user.click(screen.getByRole('button', { name: 'History (1)' }))
    expect(rosterNames('Roster history')).toEqual(['Player 1'])
  })

  it('F30-44: declining identity confirmation for a cancellation changes nothing', async () => {
    fakeApi({ [CANCEL_PREVIEW]: cancelPreview(), [CANCEL]: recentSignInRequired() })
    const user = userEvent.setup()
    await openCancel(user)

    await confirmCancel(user)
    await declineIdentity(user)

    expect(await within(cancelDialog()).findByText('Identity confirmation was cancelled.')).toBeInTheDocument()
    // Only the first attempt, which the server answered by asking for identity.
    expect(requestsTo(CANCEL)).toHaveLength(1)
    expect(screen.getByRole('dialog', { name: 'Cancel official game?' })).toBeInTheDocument()
    expect(within(cancelDialog()).getByRole('button', { name: 'Cancel game' })).toBeEnabled()
    await user.click(within(cancelDialog()).getByRole('button', { name: 'Keep game' }))
    expect(factValue(screen.getByRole('region', { name: 'Official game overview' }), 'Status')).toBe('Active')
    expect(requestsTo(CANCEL)).toHaveLength(1)
  })

  it('F30-46: a cancellation that created Money Issues says so and shows the follow-up for each affected booking', async () => {
    fakeApi({
      // State set by hand: no app workflow reaches it yet
      // The payment has no Stripe charge, so the preview offers no card refund.
      [CANCEL_PREVIEW]: cancelPreview({
        booking_count: 1,
        participant_count: 1,
        refund_follow_up_required: true,
        booking_impacts: [bookingImpact(1, {
          cash_refundable_cents: 0,
          result_category: 'follow_up_required',
          follow_up_required: true,
          follow_up_reason: 'missing_stripe_charge_id',
        })],
      }),
      ...cancellableGame(
        [player(1)],
        [bookingResult(1, {
          cash_refund_in_progress_cents: 0,
          result_category: 'follow_up_required',
          follow_up_required: true,
          follow_up_reason: 'missing_stripe_charge_id',
          refunds: [cancellationRefund(1, { refund_status: 'failed' })],
        })],
        {
          refund_failed_count: 1,
          refund_missing_charge_count: 1,
          refund_follow_up_required: true,
          money_issue_ids: ['00000000-0000-4000-8000-000000001600'],
        },
      ),
    })
    const user = userEvent.setup()
    await openCancel(user)
    expect(bookingRows()).toEqual(['Follow-up requiredPaidCash$0Credit$0Missing Stripe charge'])

    await confirmCancel(user)
    await confirmIdentity(user, 'cancel this official game')

    expect(await screen.findByRole('dialog', { name: 'Official game cancelled' })).toBeInTheDocument()
    expect(cancelDialog()).toHaveTextContent('Money Issues were created for unresolved money state.')
    expect(bookingRows()).toEqual(['Follow-up requiredPaidCash$0Credit$0Missing Stripe charge'])
    expect(screen.getByRole('status')).toHaveTextContent('Official game cancelled. Money Issue review is required.')
  })

  it('F30-42: an outdated cancellation preview is replaced before staff can confirm again', async () => {
    const message = 'Cancellation impact changed. Refresh the preview before cancelling.'
    const priorToken = 'c'.repeat(64)
    const freshToken = 'd'.repeat(64)
    let rejectConfirmation
    const firstConfirmation = new Promise((_resolve, reject) => { rejectConfirmation = reject })
    let resolvePreview
    const nextPreview = new Promise((resolve) => { resolvePreview = resolve })
    let game = officialGame()
    let roster = [player(1)]
    fakeApi({
      [GAME]: () => gameAnswer(game),
      [PARTICIPANTS]: () => roster,
      [CANCEL_PREVIEW]: inTurn(cancelPreview({
        preview_token: priorToken,
        booking_count: 1,
        participant_count: 1,
        cash_refundable_cents: 1500,
        booking_impacts: [bookingImpact(1)],
      }), nextPreview),
      [CANCEL]: inTurn(firstConfirmation, () => {
        const result = cancelResult(game, [bookingResult(1), bookingResult(2)], { refund_created_count: 2, refund_approved_count: 2 })
        game = result.game
        roster = roster.map(cancelledWith(game))
        return result
      }),
    })
    const user = userEvent.setup()
    await openCancel(user)
    await confirmCancel(user)

    // Player 2 booked after staff opened the preview.
    roster = [player(1), player(2)]
    await act(async () => { rejectConfirmation(apiError(409, message)) })

    expect(within(cancelDialog()).getByRole('button', { name: /Cancel game|Cancelling/ })).toBeDisabled()
    expect(requestsTo(CANCEL_PREVIEW)).toHaveLength(2)
    await act(async () => {
      resolvePreview(cancelPreview({
        preview_token: freshToken,
        booking_count: 2,
        participant_count: 2,
        cash_refundable_cents: 3000,
        booking_impacts: [bookingImpact(1), bookingImpact(2)],
      }))
    })

    expect(within(cancelDialog()).getByText(message)).toBeVisible()
    const totals = fact(cancelDialog(), 'Bookings').parentElement
    expect(factValue(totals, 'Bookings')).toBe('2')
    expect(factValue(totals, 'Cash')).toBe('$30')
    await user.click(within(cancelDialog()).getByRole('button', { name: 'Cancel game' }))

    expect(requestsTo(CANCEL).map(({ body }) => body)).toEqual([
      { preview_token: priorToken, reason: 'Field closed' },
      { preview_token: freshToken, reason: 'Field closed' },
    ])
    expect(await screen.findByRole('dialog', { name: 'Official game cancelled' })).toBeInTheDocument()
  })

  it('F30-47: when the cancellation stops because credit could not be returned, the page shows the error and the game stays active', async () => {
    const message = CANCEL_CREDIT_FAILED
    fakeApi({
      [GAME]: gameAnswer(officialGame({ price_per_player_cents: 1000 })),
      [PARTICIPANTS]: [player(1, { price_cents: 1000 })],
      [CANCEL_PREVIEW]: paidWithCreditPreview(),
      [CANCEL]: apiError(409, message),
    })
    const user = userEvent.setup()
    await openCancel(user)

    await confirmCancel(user)

    expect(await within(cancelDialog()).findByText(message)).toBeInTheDocument()
    expect(screen.getByRole('dialog', { name: 'Cancel official game?' })).toBeInTheDocument()
    await user.click(within(cancelDialog()).getByRole('button', { name: 'Keep game' }))
    expect(factValue(screen.getByRole('region', { name: 'Official game overview' }), 'Status')).toBe('Active')
    expect(screen.getByRole('button', { name: 'Cancel game' })).toBeEnabled()
  })
})

describe('cancellation results that need no Money Issue review', () => {
  it('F30-62: a cancellation that succeeds after a credit failure does not say Money Issues were created', async () => {
    let game = officialGame({ price_per_player_cents: 1000 })
    let roster = [player(1, { price_cents: 1000 })]
    fakeApi({
      [GAME]: () => gameAnswer(game),
      [PARTICIPANTS]: () => roster,
      [CANCEL_PREVIEW]: paidWithCreditPreview(),
      [CANCEL]: inTurn(apiError(409, CANCEL_CREDIT_FAILED), () => {
        const result = cancelResult(game, [bookingResult(1, {
          booking_payment_status: 'credit_restored',
          result_category: 'credit_restored',
          cash_refund_in_progress_cents: 0,
          credit_restored_cents: 1000,
          refunds: [],
        })], { credit_restored_count: 1, credit_restored_cents: 1000 })
        game = result.game
        roster = roster.map(cancelledWith(game))
        return result
      }),
    })
    const user = userEvent.setup()
    await openCancel(user)
    await confirmCancel(user)
    expect(await within(cancelDialog()).findByText(CANCEL_CREDIT_FAILED)).toBeInTheDocument()

    await user.click(within(cancelDialog()).getByRole('button', { name: 'Cancel game' }))

    expect(await screen.findByRole('dialog', { name: 'Official game cancelled' })).toBeInTheDocument()
    expect(cancelDialog()).not.toHaveTextContent('Money Issues were created')
    expect(screen.getByRole('status').textContent).toBe('Official game cancelled.')
  })

  it('F30-60: a payment still processing shows as processing and needs no Money Issue review', async () => {
    const processing = {
      booking_payment_status: 'processing',
      payment_statuses: ['processing'],
      result_category: 'payment_processing',
    }
    fakeApi({
      [CANCEL_PREVIEW]: cancelPreview({
        booking_count: 1,
        participant_count: 1,
        booking_impacts: [bookingImpact(1, {
          ...processing,
          booking_status: 'pending_payment',
          cash_refundable_cents: 0,
        })],
      }),
      ...cancellableGame([player(1, PAYMENT_NOT_FINISHED)], [bookingResult(1, {
        booking_payment_status: 'processing',
        result_category: 'payment_processing',
        cash_refund_in_progress_cents: 0,
        refunds: [],
      })]),
    })
    const user = userEvent.setup()
    await openCancel(user)
    expect(bookingRows()).toEqual(['Payment processing, refunded if it succeedsProcessingCash$0Credit$0'])

    await confirmCancel(user)
    await confirmIdentity(user, 'cancel this official game')

    expect(await screen.findByRole('dialog', { name: 'Official game cancelled' })).toBeInTheDocument()
    expect(bookingRows()).toEqual(['Payment processing, refunded if it succeedsProcessingCash$0Credit$0'])
    expect(cancelDialog()).not.toHaveTextContent('Money Issues were created')
    expect(screen.getByRole('status').textContent).toBe('Official game cancelled.')
  })
})
