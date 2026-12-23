import { screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import {
  AUDIT_UNAVAILABLE,
  GAME,
  PARTICIPANTS,
  REMOVAL_CHANGED,
  REMOVAL_PREVIEW,
  REMOVE,
  apiError,
  confirmIdentity,
  declineIdentity,
  departed,
  factValue,
  fakeApi,
  gameAnswer,
  guestOf,
  inTurn,
  officialGame,
  openPage,
  openTab,
  player,
  recentSignInRequired,
  removalPreview,
  removalResult,
  requestsTo,
  rosterNames,
  signIn,
  staffAdded,
  storedTime,
} from './officialGameManageTestKit.jsx'

vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
  ...(await importOriginal()), apiRequest: vi.fn(),
}))
vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))

beforeEach(() => {
  signIn()
})

function impact() {
  return screen.getByRole('dialog', { name: 'Removal impact' })
}

async function openRemoval(user, participant) {
  await openPage()
  await openTab(user, 'Roster')
  await user.click(screen.getByRole('button', {
    name: `Preview removal impact for ${participant.display_name_snapshot}`,
  }))
  await within(impact()).findByText('Removal summary')
}

// A game whose removal the server carries out: everyone in the preview is off
// the roster afterwards, and the game has no host if the host was removed.
function gameAfterRemoval(players, preview, result, fields = {}) {
  const removedIds = preview.affected_participants.map((affected) => affected.id)
  let game = officialGame(fields)
  let roster = players
  return {
    [GAME]: () => gameAnswer(game),
    [PARTICIPANTS]: () => roster,
    [REMOVAL_PREVIEW]: preview,
    [REMOVE]: () => {
      const now = storedTime(Date.now())
      roster = roster.map((row) => (removedIds.includes(row.id) ? departed(row, 'removed', now) : row))
      if (preview.clears_host_designation) game = { ...game, host_user_id: null, updated_at: now }
      return result
    },
  }
}

async function confirmRemoval(user, reason = 'Player asked to leave') {
  await user.type(within(impact()).getByRole('textbox', { name: /Removal reason/ }), reason)
  await user.click(within(impact()).getByRole('button', { name: 'Confirm removal' }))
}

// Player 1 is the host and has a guest, both paid with game credit. Their own
// spot was credited when they became host; the guest's $10 comes back as new
// game credit.
function creditedHostWithGuest() {
  const owner = player(1, { price_cents: 1000 })
  return { owner, guest: guestOf(owner, 2, { price_cents: 1000 }) }
}

function creditedHostRemovalPreview(owner, guest) {
  return removalPreview(owner, {
    classification: 'restore_credit',
    allowed_outcomes: ['restore_credit_and_remove_party'],
    clears_host_designation: true,
    affected_participants: [
      { id: guest.id, display_name: guest.display_name_snapshot, participant_type: 'guest', participant_status: 'confirmed', price_cents: 1000, is_selected: false },
      { id: owner.id, display_name: owner.display_name_snapshot, participant_type: 'registered_user', participant_status: 'confirmed', price_cents: 1000, is_selected: true },
    ],
    booking_total_cents: 0,
    cash_collected_cents: 0,
    cash_refundable_cents: 0,
    credit_redeemed_cents: 2000,
    credit_issuable_cents: 1000,
    payment_statuses: [],
    spots_opened: 2,
  })
}

// Player 1 is in checkout for a $10 spot: $5 of game credit is held and Stripe
// still wants the card confirmed for the other $5.
function checkoutHoldSpot() {
  const started = storedTime(Date.now() - 60_000)
  return { joined_at: started, created_at: started, updated_at: started, participant_status: 'pending_payment', attendance_status: 'not_applicable', price_cents: 1000, roster_order: null, confirmed_at: null }
}

function checkoutHoldRemovalPreview(owner) {
  return removalPreview(owner, {
    classification: 'release_pending_hold',
    allowed_outcomes: ['release_pending_hold_and_remove_party'],
    booking_status: 'pending_payment',
    booking_payment_status: 'requires_action',
    booking_total_cents: 500,
    cash_collected_cents: 0,
    cash_refundable_cents: 0,
    credit_reserved_cents: 500,
    payment_statuses: ['requires_action'],
  })
}

describe('removal preview', () => {
  it('F30-58: the credited-host removal preview shows the new game credit for their guest', async () => {
    const { owner, guest } = creditedHostWithGuest()
    fakeApi({
      [GAME]: gameAnswer(officialGame({ host_user_id: owner.user_id, price_per_player_cents: 1000 })),
      [PARTICIPANTS]: [owner, guest],
      [REMOVAL_PREVIEW]: creditedHostRemovalPreview(owner, guest),
    })
    const user = userEvent.setup()

    await openRemoval(user, owner)

    expect(within(impact()).getByText('Player 1', { selector: 'strong' })).toBeInTheDocument()
    expect(within(impact()).getByText('Player 1 guest 1', { selector: 'strong' })).toBeInTheDocument()
    expect(factValue(impact(), 'Spots opened')).toBe('2')
    expect(factValue(impact(), 'Game credit to issue')).toBe('$10')
    expect(factValue(impact(), 'Credit restorable')).toBe('$0')
    expect(within(impact()).getByText('Issue game credit and remove party')).toBeInTheDocument()
  })

  it('F30-58: the credited-host removal result shows the new game credit issued for their guest', async () => {
    const { owner, guest } = creditedHostWithGuest()
    fakeApi(gameAfterRemoval([owner, guest], creditedHostRemovalPreview(owner, guest), removalResult(owner, {
      outcome: 'restore_credit_and_remove_party',
      removed_participant_ids: [guest.id, owner.id],
      booking_payment_status: 'credit_restored',
      credit_issued_cents: 1000,
      refunds: [],
      refund_created_count: 0,
      refund_approved_count: 0,
    }), { host_user_id: owner.user_id, price_per_player_cents: 1000 }))
    const user = userEvent.setup()
    await openRemoval(user, owner)

    await confirmRemoval(user)

    expect(await within(impact()).findByText('Player removal completed')).toBeInTheDocument()
    expect(factValue(impact(), 'Players removed')).toBe('2')
    expect(factValue(impact(), 'Game credit issued')).toBe('$10')
    expect(factValue(impact(), 'Credit restored')).toBe('$0')
  })

  it('F30-20: the removal preview shows the affected booking and party, the cash and credit impact, existing refunds, and the outcome', async () => {
    // Player 1 paid $10 by card for their spot and a guest at $5 each, then
    // removed the guest from Game Details with a $5 card refund.
    const owner = player(1, { price_cents: 500 })
    const guest = departed(guestOf(owner, 2, { price_cents: 500 }), 'on_time')
    fakeApi({
      [GAME]: gameAnswer(officialGame({ price_per_player_cents: 500 })),
      [PARTICIPANTS]: [owner, guest],
      [REMOVAL_PREVIEW]: removalPreview(owner, {
        classification: 'refund_cash',
        automatic_outcome_available: true,
        allowed_outcomes: ['refund_cash_and_remove_party'],
        blocking_reasons: [],
        booking_status: 'partially_cancelled',
        booking_payment_status: 'partially_refunded',
        booking_total_cents: 500,
        cash_collected_cents: 1000,
        cash_refunded_cents: 500,
        cash_refund_pending_cents: 0,
        cash_refundable_cents: 500,
        refund_statuses: ['succeeded'],
      }),
    })
    const user = userEvent.setup()

    await openRemoval(user, owner)

    expect(factValue(impact(), 'Scope')).toBe('Booking Party')
    expect(factValue(impact(), 'Booking')).toBe('Partially Cancelled')
    expect(factValue(impact(), 'Payment')).toBe('Partially Refunded')
    expect(factValue(impact(), 'Booking total')).toBe('$5')
    expect(factValue(impact(), 'Cash collected')).toBe('$10')
    expect(factValue(impact(), 'Cash refunded')).toBe('$5')
    expect(factValue(impact(), 'Refund in progress')).toBe('$0')
    expect(factValue(impact(), 'Cash refundable')).toBe('$5')
    expect(factValue(impact(), 'Credit restorable')).toBe('$0')
    expect(within(impact()).getByText('Player 1', { selector: 'strong' })).toBeInTheDocument()
    expect(within(impact()).queryByText('Player 1 guest 1', { selector: 'strong' })).not.toBeInTheDocument()
    expect(factValue(impact(), 'Spots opened')).toBe('1')
    expect(factValue(impact(), 'Outcome')).toBe('Refund Cash')
    expect(within(impact()).getByText('Refund cash and remove party')).toBeInTheDocument()
    expect(impact()).not.toHaveTextContent('Cannot proceed automatically')
    const confirm = within(impact()).getByRole('button', { name: 'Confirm removal' })
    await user.type(within(impact()).getByRole('textbox', { name: /Removal reason/ }), 'Player asked to leave')
    expect(confirm).toBeEnabled()
    expect(requestsTo(REMOVE)).toHaveLength(0)
  })

  it('F30-23: the removal preview of a checkout hold shows the held credit to release', async () => {
    const owner = player(1, checkoutHoldSpot())
    fakeApi({
      [GAME]: gameAnswer(officialGame({ price_per_player_cents: 1000 })),
      [PARTICIPANTS]: [owner],
      [REMOVAL_PREVIEW]: checkoutHoldRemovalPreview(owner),
    })
    const user = userEvent.setup()

    await openRemoval(user, owner)

    expect(factValue(impact(), 'Credit to release')).toBe('$5')
    expect(within(impact()).getByText('Release hold and remove party')).toBeInTheDocument()
    expect(requestsTo(REMOVE)).toHaveLength(0)
  })

  it('F30-23: the removal result of a checkout hold shows the held credit released', async () => {
    const owner = player(1, checkoutHoldSpot())
    fakeApi(gameAfterRemoval([owner], checkoutHoldRemovalPreview(owner), removalResult(owner, {
      outcome: 'release_pending_hold_and_remove_party',
      booking_payment_status: 'failed',
      credit_released_cents: 500,
      refunds: [],
      refund_created_count: 0,
      refund_approved_count: 0,
    }), { price_per_player_cents: 1000 }))
    const user = userEvent.setup()
    await openRemoval(user, owner)

    await confirmRemoval(user)

    expect(await within(impact()).findByText('Player removal completed')).toBeInTheDocument()
    expect(factValue(impact(), 'Credit released')).toBe('$5')
  })

  it('F30-26: the current host\'s removal preview says the host designation will also be removed', async () => {
    const host = staffAdded(1)
    fakeApi({
      [GAME]: gameAnswer(officialGame({ host_user_id: host.user_id })),
      [PARTICIPANTS]: [host],
      [REMOVAL_PREVIEW]: removalPreview(host, {
        classification: 'remove_only',
        allowed_outcomes: ['remove_only'],
        booking_payment_status: 'not_required',
        booking_total_cents: 0,
        cash_collected_cents: 0,
        cash_refundable_cents: 0,
        payment_statuses: [],
        clears_host_designation: true,
      }),
    })
    const user = userEvent.setup()

    await openRemoval(user, host)

    expect(impact()).toHaveTextContent(
      'This player is the host. Removing them also removes the host designation, and the game continues without a host.',
    )
  })

  it('F30-27: a preview that cannot proceed automatically shows why and offers no confirmation', async () => {
    // Player 1 paid $30 by card for their spot and a guest, then removed the
    // guest from Game Details; the guest's $15 card refund is still on its way.
    const owner = player(1)
    const guest = departed(guestOf(owner, 2), 'on_time')
    fakeApi({
      [PARTICIPANTS]: [owner, guest],
      [REMOVAL_PREVIEW]: removalPreview(owner, {
        classification: 'refund_in_progress',
        automatic_outcome_available: false,
        allowed_outcomes: [],
        blocking_reasons: ['A refund is already pending or processing for this booking.'],
        booking_status: 'partially_cancelled',
        cash_collected_cents: 3000,
        cash_refund_pending_cents: 1500,
        refund_statuses: ['approved'],
      }),
    })
    const user = userEvent.setup()

    await openRemoval(user, owner)

    expect(impact()).toHaveTextContent(
      'Cannot proceed automatically. A refund is already pending or processing for this booking.',
    )
    expect(within(impact()).queryByRole('button', { name: 'Confirm removal' })).not.toBeInTheDocument()
    expect(within(impact()).queryByRole('textbox', { name: /Removal reason/ })).not.toBeInTheDocument()
  })

  it('F30-49: when the removal preview view cannot be recorded, the preview shows an error and no impact', async () => {
    const owner = player(1)
    fakeApi({ [PARTICIPANTS]: [owner], [REMOVAL_PREVIEW]: apiError(503, AUDIT_UNAVAILABLE) })
    const user = userEvent.setup()
    await openPage()
    await openTab(user, 'Roster')

    await user.click(screen.getByRole('button', {
      name: `Preview removal impact for ${owner.display_name_snapshot}`,
    }))

    await waitFor(() => expect(impact()).toHaveTextContent(AUDIT_UNAVAILABLE))
    expect(within(impact()).queryByText('Removal summary')).not.toBeInTheDocument()
    expect(within(impact()).queryByRole('button', { name: 'Confirm removal' })).not.toBeInTheDocument()
  })
})

describe('confirming a removal', () => {
  it('F30-20: confirming a removal needs a reason with text', async () => {
    const owner = player(1)
    fakeApi({ [PARTICIPANTS]: [owner], [REMOVAL_PREVIEW]: removalPreview(owner) })
    const user = userEvent.setup()
    await openRemoval(user, owner)

    const confirm = within(impact()).getByRole('button', { name: 'Confirm removal' })
    expect(confirm).toBeDisabled()
    const reason = within(impact()).getByRole('textbox', { name: /Removal reason/ })
    await user.type(reason, '   ')
    expect(confirm).toBeDisabled()
    await user.clear(reason)
    await user.type(reason, 'Player asked to leave')
    expect(confirm).toBeEnabled()
  })

  it('F30-20: the removal reason stops at 1,000 characters', async () => {
    const owner = player(1)
    fakeApi({ [PARTICIPANTS]: [owner], [REMOVAL_PREVIEW]: removalPreview(owner) })
    const user = userEvent.setup()
    await openRemoval(user, owner)

    const confirm = within(impact()).getByRole('button', { name: 'Confirm removal' })
    const reason = within(impact()).getByRole('textbox', { name: /Removal reason/ })
    await user.click(reason)
    await user.paste('x'.repeat(1001))

    expect(reason).toHaveValue('x'.repeat(1000))
    expect(confirm).toBeEnabled()
  })

  it('F30-20: confirming a removal asks for identity confirmation, then shows the removal result', async () => {
    const owner = player(1)
    let roster = [owner]
    fakeApi({
      [PARTICIPANTS]: () => roster,
      [REMOVAL_PREVIEW]: removalPreview(owner),
      [REMOVE]: inTurn(recentSignInRequired(), () => {
        roster = [departed(owner, 'removed', storedTime(Date.now()))]
        return removalResult(owner)
      }),
    })
    const user = userEvent.setup()
    await openRemoval(user, owner)

    await confirmRemoval(user)
    expect(await screen.findByRole('dialog', { name: 'Confirm identity' })).toBeInTheDocument()
    await confirmIdentity(user, 'remove this official-game player')

    expect(await within(impact()).findByText('Player removal completed')).toBeInTheDocument()
    expect(factValue(impact(), 'Players removed')).toBe('1')
    expect(factValue(impact(), 'Refunds queued')).toBe('1')
    expect(requestsTo(REMOVE).map((sent) => sent.body)).toEqual([
      { preview_token: 'a'.repeat(64), outcome: 'refund_cash_and_remove_party', reason: 'Player asked to leave' },
      { preview_token: 'a'.repeat(64), outcome: 'refund_cash_and_remove_party', reason: 'Player asked to leave' },
    ])
  })

  it('F30-20: after a removal, the player moves to History and the roster count drops', async () => {
    const removed = player(1)
    let roster = [removed, player(2)]
    fakeApi({
      [PARTICIPANTS]: () => roster,
      [REMOVAL_PREVIEW]: removalPreview(removed, { available_spots_after_removal: 15 }),
      [REMOVE]: inTurn(recentSignInRequired(), () => {
        roster = [departed(removed, 'removed', storedTime(Date.now())), player(2)]
        return removalResult(removed)
      }),
    })
    const user = userEvent.setup()
    await openRemoval(user, removed)
    const summary = screen.getByRole('region', { name: 'Official game summary' })
    expect(factValue(summary, 'Roster')).toBe('2 / 16')

    await confirmRemoval(user)
    await confirmIdentity(user, 'remove this official-game player')
    await within(impact()).findByText('Player removal completed')
    await user.click(within(impact()).getByRole('button', { name: 'Close removal impact' }))

    expect(rosterNames('Active roster')).toEqual(['Player 2'])
    expect(factValue(summary, 'Roster')).toBe('1 / 16')
    await user.click(screen.getByRole('button', { name: 'History (1)' }))
    const history = screen.getByRole('table', { name: 'Roster history' })
    expect(within(history).getByRole('row', { name: /^Player 1/ })).toHaveTextContent('Removed')
  })

  it('F30-30: declining identity confirmation for a removal changes nothing', async () => {
    const owner = player(1)
    fakeApi({
      [PARTICIPANTS]: [owner],
      [REMOVAL_PREVIEW]: removalPreview(owner),
      [REMOVE]: recentSignInRequired(),
    })
    const user = userEvent.setup()
    await openRemoval(user, owner)
    const rosterLoads = requestsTo(PARTICIPANTS).length

    await confirmRemoval(user)
    await declineIdentity(user)

    expect(await within(impact()).findByText('Identity confirmation was cancelled.')).toBeInTheDocument()
    // Only the first attempt, which the server answered by asking for identity.
    expect(requestsTo(REMOVE)).toHaveLength(1)
    expect(requestsTo(PARTICIPANTS)).toHaveLength(rosterLoads)
    expect(within(impact()).queryByText('Player removal completed')).not.toBeInTheDocument()
    expect(within(impact()).getByRole('button', { name: 'Confirm removal' })).toBeEnabled()
  })

  it('F30-28: when the removal is rejected because the booking changed, the page shows the error and the latest preview', async () => {
    // Player 1 paid $30 by card for their spot and a guest. After staff open
    // the preview, Player 1 removes the guest and gets $15 back by card.
    const owner = player(1)
    const guest = guestOf(owner, 2)
    let roster = [owner, guest]
    const latest = removalPreview(owner, {
      booking_status: 'partially_cancelled',
      booking_payment_status: 'partially_refunded',
      cash_collected_cents: 3000,
      cash_refunded_cents: 1500,
      refund_statuses: ['succeeded'],
      preview_token: 'd'.repeat(64),
    })
    const earlier = removalPreview(owner, {
      affected_participants: [
        { id: guest.id, display_name: guest.display_name_snapshot, participant_type: 'guest', participant_status: 'confirmed', price_cents: 1500, is_selected: false },
        ...latest.affected_participants,
      ],
      booking_total_cents: 3000,
      cash_collected_cents: 3000,
      cash_refundable_cents: 3000,
      spots_opened: 2,
    })
    fakeApi({
      [PARTICIPANTS]: () => roster,
      [REMOVAL_PREVIEW]: inTurn(earlier, latest),
      [REMOVE]: () => {
        roster = [owner, departed(guest, 'on_time', storedTime(Date.now()))]
        return apiError(409, REMOVAL_CHANGED)
      },
    })
    const user = userEvent.setup()
    await openRemoval(user, owner)
    expect(factValue(impact(), 'Cash refundable')).toBe('$30')

    await confirmRemoval(user)

    expect(await within(impact()).findByText(REMOVAL_CHANGED)).toBeInTheDocument()
    expect(factValue(impact(), 'Cash refundable')).toBe('$15')
    expect(requestsTo(REMOVAL_PREVIEW)).toHaveLength(2)
  })

  it('F30-64: when the game starts before a removal is confirmed, the page shows the error and a preview that offers no removal', async () => {
    const owner = player(1)
    const refused = 'This removal outcome cannot be executed automatically.'
    const started = 'Players can only be removed before the game starts.'
    // The game starts just before the removal request arrives.
    vi.useFakeTimers({ toFake: ['Date'] })
    const startsAt = Date.now() + 60_000
    fakeApi({
      [GAME]: gameAnswer(officialGame({ startsAt })),
      [PARTICIPANTS]: [owner],
      [REMOVAL_PREVIEW]: inTurn(
        removalPreview(owner),
        removalPreview(owner, {
          classification: 'blocked_game_started',
          automatic_outcome_available: false,
          allowed_outcomes: [],
          blocking_reasons: [started],
          preview_token: 'd'.repeat(64),
        }),
      ),
      [REMOVE]: () => {
        vi.setSystemTime(startsAt)
        return apiError(409, refused)
      },
    })
    const user = userEvent.setup()
    await openRemoval(user, owner)

    await confirmRemoval(user)

    expect(await within(impact()).findByText(refused)).toBeInTheDocument()
    expect(requestsTo(REMOVAL_PREVIEW)).toHaveLength(2)
    expect(impact()).toHaveTextContent(`Cannot proceed automatically. ${started}`)
    expect(within(impact()).queryByRole('textbox', { name: /Removal reason/ })).not.toBeInTheDocument()
    expect(within(impact()).queryByRole('button', { name: 'Confirm removal' })).not.toBeInTheDocument()
  })

  it('F30-29: a removal whose refund did not finish says a Money Issue review is required', async () => {
    const owner = player(1)
    // State set by hand: no app workflow reaches it yet
    // The payment has no Stripe charge, so its refund failed at once.
    fakeApi(gameAfterRemoval([owner], removalPreview(owner), removalResult(owner, {
      refund_follow_up_required: true,
      refund_approved_count: 0,
      refund_processing_count: 0,
      money_issue_ids: ['00000000-0000-4000-8000-000000001600'],
      refunds: [{
        id: '00000000-0000-4000-8000-000000000901',
        payment_id: '00000000-0000-4000-8000-000000000801',
        amount_cents: 1500,
        currency: 'USD',
        refund_status: 'failed',
      }],
    })))
    const user = userEvent.setup()
    await openRemoval(user, owner)

    await confirmRemoval(user)

    expect(await within(impact()).findByText('Player removed, follow-up required')).toBeInTheDocument()
    expect(impact()).toHaveTextContent('Money Issue review is required.')
    expect((await screen.findByRole('status')).textContent).toBe('Player removed. Money Issue review is required.')
  })

  it('F30-20: the removal result shows a refund Stripe has not confirmed yet as in progress with its amount', async () => {
    const owner = player(1)
    fakeApi(gameAfterRemoval([owner], removalPreview(owner), removalResult(owner)))
    const user = userEvent.setup()
    await openRemoval(user, owner)

    await confirmRemoval(user)

    expect(await within(impact()).findByText('Player removal completed')).toBeInTheDocument()
    const refund = within(impact()).getByText('Refund in progress').closest('div')
    expect(refund.textContent).toBe('Refund in progress$15')
    expect(impact()).not.toHaveTextContent('Money Issue review is required.')
  })
})
