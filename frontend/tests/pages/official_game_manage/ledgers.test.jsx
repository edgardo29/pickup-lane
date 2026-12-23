import { renderHook, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { useAdminOfficialGameLedgers } from '../../../src/pages/admin/official-games/manage/useAdminOfficialGameLedgers.js'
import {
  ADMIN_ID,
  AUDIT_UNAVAILABLE,
  BOOKINGS,
  GAME,
  MONEY,
  PARTICIPANTS,
  WAITLIST,
  apiError,
  booking,
  credit,
  creditRestore,
  creditUsage,
  departed,
  fakeApi,
  gameAnswer,
  guestOf,
  historicalGame,
  id,
  inTurn,
  leftForRefund,
  money,
  officialGame,
  openPage,
  openTab,
  payment,
  player,
  refund,
  requestsTo,
  signIn,
  sixPlayers,
  storedTime,
  THREE_A_SIDE,
  waiting,
  waitlistEntry,
  factValue,
} from './officialGameManageTestKit.jsx'

vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
  ...(await importOriginal()), apiRequest: vi.fn(),
}))
vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))

beforeEach(() => {
  signIn()
})

const when = (iso) => new Intl.DateTimeFormat(undefined, { dateStyle: 'medium', timeStyle: 'short' })
  .format(new Date(iso))

function cards(region) {
  return within(region).getAllByRole('article')
}


function rows(table) {
  return within(table).getAllByRole('row').slice(1)
}

// A booking card fact: its value and the note under it.
function bookingFact(card, label) {
  const fact = within(card).getByText(label, { selector: 'span' }).parentElement
  return [fact.querySelector('strong').textContent, fact.querySelector('small')?.textContent ?? null]
}

function cellTexts(table) {
  return rows(table).map((row) => within(row).getAllByRole('cell').map((cell) => cell.textContent))
}

const short = (value) => String(value).slice(0, 8)

// Player `number`'s money records and how the Money tab shows them.
function paidWithCardAndCreditThenLeft(number) {
  const paid = payment(number)
  const returned = refund(number)
  const staffCredit = credit(number)
  const redeemed = creditUsage(number)
  const restored = creditRestore(number)
  // The server lists usage newest first, so the return comes before the use.
  const expected = {
    payment: [
      `Player ${number}${short(paid.payer_user_id)}`, `booking${short(paid.id)}`, '$10stripe',
      'succeededNo failure', `Paid ${when(paid.paid_at)}Updated ${when(paid.updated_at)}`,
    ],
    refund: [
      `player cancelled${short(returned.id)}`, `${short(paid.id)}Booking ${short(paid.booking_id)}`,
      '$10Stripe refund linked', 'succeededNot approved',
      `Refunded ${when(returned.refunded_at)}Updated ${when(returned.updated_at)}`,
    ],
    credit: [
      `Player ${number}${short(staffCredit.user_id)}`, `admin credit${short(staffCredit.id)}`,
      '$5$5 available', 'activeNot reversed',
      `Created ${when(staffCredit.created_at)}Updated ${when(staffCredit.updated_at)}`,
    ],
    usages: [
      [
        `Player ${number}${short(staffCredit.user_id)}`, `restore${short(restored.id)}`, '$5player_cancelled',
        `restoredBooking ${short(paid.booking_id)}`,
        `Created ${when(restored.created_at)}Updated ${when(restored.updated_at)}`,
      ],
      [
        `Player ${number}${short(staffCredit.user_id)}`, `redeem${short(redeemed.id)}`, '$5No reason code',
        `redeemedBooking ${short(paid.booking_id)}`,
        `Redeemed ${when(redeemed.redeemed_at)}Updated ${when(redeemed.updated_at)}`,
      ],
    ],
  }
  return { payment: paid, refund: returned, credit: staffCredit, usages: [restored, redeemed], expected }
}

describe('Bookings tab', () => {
  it.each(['cancelled', 'completed', 'expired', 'removed'])(
    'F30-50: the %s game Bookings tab shows saved booking details', async (status) => {
      // Completed, expired, removed: State set by hand: no app workflow reaches it yet
      const game = historicalGame(status)
      // Staff cancelling the game cancelled the booking and refunded the card.
      const saved = booking(1, status === 'cancelled' ? {
        booking_status: 'cancelled', payment_status: 'refunded', reservation_status: 'released',
        cancelled_at: game.cancelled_at, cancelled_by_user_id: ADMIN_ID,
        cancel_reason: 'admin_cancelled', updated_at: storedTime(Date.now()),
      } : {})
      fakeApi({
        [GAME]: gameAnswer(game),
        [PARTICIPANTS]: [
          status === 'cancelled' ? departed(player(1), 'game_cancelled', game.cancelled_at) : player(1),
        ],
        [BOOKINGS]: [saved],
      })
      const user = userEvent.setup()
      await openPage()
      await openTab(user, 'Bookings')

      const panel = await screen.findByRole('region', { name: 'Official game bookings' })
      const [card] = await within(panel).findAllByRole('article')
      expect(factValue(card, 'Buyer')).toBe(`Player 1Booking ${saved.id.slice(0, 8)}`)
      expect(bookingFact(card, 'Booking')).toEqual([status === 'cancelled' ? 'Cancelled' : 'Confirmed', null])
      expect(bookingFact(card, 'Payment')).toEqual([status === 'cancelled' ? 'Refunded' : 'Paid', 'USD'])
      expect(bookingFact(card, 'Party')).toEqual(['1 player', '$15 each'])
      expect(bookingFact(card, 'Timeline')).toEqual(
        status === 'cancelled'
          ? ['Cancelled', when(saved.cancelled_at)]
          : ['Booked', when(saved.booked_at)],
      )
    },
  )

  it('F30-35: the Bookings tab shows each booking, beyond the first page, with its booking, payment, party, and timeline details', async () => {
    // Player 1 booked for three, then removed one guest on time. Players 4-103
    // booked after them, one after another, and each left on time for a refund.
    const owner = player(1)
    const left = Array.from({ length: 100 }, (_, index) => departed(player(index + 4), 'on_time'))
    const leftBookings = left.map((row, index) => booking(index + 4, {
      booking_status: 'cancelled',
      payment_status: 'refunded',
      reservation_status: 'released',
      cancelled_at: row.cancelled_at,
      cancelled_by_user_id: row.user_id,
      cancel_reason: 'player_cancelled_on_time',
      updated_at: row.cancelled_at,
    }))
    const first = booking(1, {
      booking_status: 'partially_cancelled',
      payment_status: 'partially_refunded',
      participant_count: 2,
      subtotal_cents: 3000,
      total_cents: 3000,
    })
    fakeApi({
      [PARTICIPANTS]: [
        owner, guestOf(owner, 2), departed(guestOf(owner, 3, { guestNumber: 2 }), 'on_time'), ...left,
      ],
      // Newest first, so Player 1's booking comes last.
      [BOOKINGS]: [...leftBookings.reverse(), first],
    })
    const user = userEvent.setup()
    await openPage()

    await openTab(user, 'Bookings')

    const region = await screen.findByRole('region', { name: 'Official game bookings' })
    await within(region).findByLabelText('Bookings')
    expect(cards(region)).toHaveLength(101)
    const last = cards(region)[100]
    expect(factValue(last, 'Buyer')).toBe(`Player 1Booking ${first.id.slice(0, 8)}`)
    expect(factValue(last, 'Total')).toBe('$30')
    expect(bookingFact(last, 'Booking')).toEqual(['Partially Cancelled', null])
    expect(bookingFact(last, 'Payment')).toEqual(['Partially Refunded', 'USD'])
    expect(bookingFact(last, 'Party')).toEqual(['2 players', '$15 each'])
    expect(bookingFact(last, 'Timeline')).toEqual(['Booked', when(first.booked_at)])
    expect(requestsTo(BOOKINGS).map((sent) => sent.query.offset)).toEqual(['0', '100'])
  })

  it('F30-3: after a price edit, the bookings keep their original paid amounts', async () => {
    fakeApi({
      [GAME]: gameAnswer(officialGame({ price_per_player_cents: 1500 })),
      [PARTICIPANTS]: [player(1, { price_cents: 1000 })],
      [BOOKINGS]: [booking(1, {
        subtotal_cents: 1000, total_cents: 1000, price_per_player_snapshot_cents: 1000,
      })],
    })
    const user = userEvent.setup()
    await openPage()

    await openTab(user, 'Bookings')

    const region = await screen.findByRole('region', { name: 'Official game bookings' })
    const [card] = await within(region).findAllByRole('article')
    expect(factValue(card, 'Total')).toBe('$10')
    expect(bookingFact(card, 'Party')).toEqual(['1 player', '$10 each'])
  })
})

describe('Waitlist tab', () => {
  it.each(['cancelled', 'completed', 'expired', 'removed'])(
    'F30-50: the %s game Waitlist tab shows a saved entry', async (status) => {
      // Completed, expired, removed: State set by hand: no app workflow reaches it yet
      const game = { ...historicalGame(status), ...THREE_A_SIDE }
      const endedAt = game.cancelled_at ?? game.ends_at
      const entry = waitlistEntry(1, {
        party_size: 2,
        authorized_amount_cents: 3000,
        updated_at: endedAt,
        ...(status === 'cancelled'
          ? { waitlist_status: 'cancelled', cancelled_at: endedAt }
          // State set by hand: no app workflow reaches it yet
          : { waitlist_status: 'expired', expired_at: endedAt }),
      })
      // Players 2-7 hold all six spots; Player 1 and a guest are waiting.
      const waitingRow = waiting(player(1), entry)
      const roster = [...sixPlayers(2), waitingRow, waiting(guestOf(waitingRow, 8), entry)]
      fakeApi({
        [GAME]: gameAnswer(game),
        [PARTICIPANTS]: status === 'cancelled'
          ? roster.map((row) => departed(row, 'game_cancelled', endedAt))
          : roster,
        [WAITLIST]: [entry],
      })
      const user = userEvent.setup()
      await openPage()
      await openTab(user, 'Waitlist')

      const table = await screen.findByRole('table', { name: 'Waitlist' })
      expect(rows(table).map((row) => within(row).getAllByRole('cell').map((cell) => cell.textContent)))
        .toEqual([[
          `Player 1${id(701).slice(0, 8)}`,
          `#1${entry.waitlist_status}`,
          '2No promoted booking',
          'Visa ending 4242waitlist-auto-charge-v1',
          `$30Consented ${when(entry.auto_charge_consent_at)}`,
          status === 'cancelled'
            ? `Cancelled ${when(entry.cancelled_at)}Updated ${when(entry.updated_at)}`
            : `Expired ${when(entry.expired_at)}Updated ${when(entry.updated_at)}`,
        ]])
    },
  )

  it('F30-35: the Waitlist tab shows each entry, beyond the first page, with player, position, party, auto-charge and authorization state, and timeline', async () => {
    // Players 102-117 hold all 16 spots, so Players 1-101 joined the waitlist,
    // each with a waiting roster row on their waiting booking.
    const entries = Array.from({ length: 101 }, (_, index) => waitlistEntry(index + 1))
    entries[100] = waitlistEntry(101, {
      party_size: 2,
      authorized_amount_cents: 3000,
      authorized_payment_method_brand: 'mastercard',
      authorized_payment_method_last4: '4444',
    })
    const waitingRows = entries.map((entry) => waiting(player(entry.position), entry))
    fakeApi({
      [PARTICIPANTS]: [
        ...Array.from({ length: 16 }, (_, index) => player(102 + index)),
        ...waitingRows,
        waiting(guestOf(waitingRows[100], 118), entries[100]),
      ],
      [WAITLIST]: entries,
    })
    const user = userEvent.setup()
    await openPage()

    await openTab(user, 'Waitlist')

    const table = await screen.findByRole('table', { name: 'Waitlist' })
    expect(rows(table)).toHaveLength(101)
    const cells = within(rows(table)[100]).getAllByRole('cell').map((cell) => cell.textContent)
    expect(cells).toEqual([
      `Player 101${id(801).slice(0, 8)}`,
      '#101active',
      '2No promoted booking',
      'Mastercard ending 4444waitlist-auto-charge-v1',
      `$30Consented ${when(entries[100].auto_charge_consent_at)}`,
      `Joined ${when(entries[100].joined_at)}Updated ${when(entries[100].updated_at)}`,
    ])
    expect(requestsTo(WAITLIST).map((sent) => sent.query.offset)).toEqual(['0', '100'])
  })
})

describe('Money tab', () => {
  it.each(['cancelled', 'completed', 'expired', 'removed'])(
    'F30-50: the %s game Money tab shows each saved ledger kind', async (status) => {
      const left = paidWithCardAndCreditThenLeft(1)
      // Completed, expired, removed: State set by hand: no app workflow reaches it yet
      fakeApi({
        [GAME]: gameAnswer(historicalGame(status)),
        [PARTICIPANTS]: [leftForRefund(1)],
        [MONEY]: money({
          payments: [left.payment], refunds: [left.refund],
          credits: [left.credit], usages: left.usages,
        }),
      })
      const user = userEvent.setup()
      await openPage()
      await openTab(user, 'Money')

      expect(cellTexts(await screen.findByRole('table', { name: 'Payments' }))).toEqual([left.expected.payment])
      expect(cellTexts(screen.getByRole('table', { name: 'Refunds' }))).toEqual([left.expected.refund])
      expect(cellTexts(screen.getByRole('table', { name: 'Credit grants' }))).toEqual([left.expected.credit])
      expect(cellTexts(screen.getByRole('table', { name: 'Credit usage' }))).toEqual(left.expected.usages)
    },
  )

  it('F30-35: Money tab loads every ledger page', { timeout: 40_000 }, async () => {
    // Players 1-101 each paid with a card and game credit, then left on time.
    // Every credit was used and then restored, so there are two uses for each.
    // Over 500 rows are slow to build, so this test gets longer limits.
    const numbers = Array.from({ length: 101 }, (_, index) => index + 1)
    // Newest first; every credit came back after all of them were used.
    const newest = [...numbers].reverse()
    const all = {
      payments: newest.map((number) => payment(number)),
      refunds: newest.map((number) => refund(number)),
      credits: newest.map((number) => credit(number)),
      credit_usages: [
        ...newest.map((number) => creditRestore(number)),
        ...newest.map((number) => creditUsage(number)),
      ],
    }
    fakeApi({
      [PARTICIPANTS]: numbers.map((number) => leftForRefund(number)),
      [MONEY]: ({ query }) => {
        const offset = Number(query.offset || 0)
        const limit = Number(query.limit || 100)
        return {
          payments: all.payments.slice(offset, offset + limit),
          refunds: all.refunds.slice(offset, offset + limit),
          credits: all.credits.slice(offset, offset + limit),
          credit_usages: all.credit_usages.slice(offset, offset + limit),
          offset,
          limit,
          next_offset: offset + limit < all.credit_usages.length ? offset + limit : null,
        }
      },
    })
    const user = userEvent.setup()
    await openPage()
    await openTab(user, 'Money')

    await waitFor(() => {
      expect(rows(screen.getByRole('table', { name: 'Payments' }))).toHaveLength(101)
    }, { timeout: 10_000 })
    expect(rows(screen.getByRole('table', { name: 'Refunds' }))).toHaveLength(101)
    expect(rows(screen.getByRole('table', { name: 'Credit grants' }))).toHaveLength(101)
    expect(rows(screen.getByRole('table', { name: 'Credit usage' }))).toHaveLength(202)
    expect(requestsTo(MONEY).map(({ query }) => query.offset)).toEqual(['0', '100', '200'])
  })

  it('F30-35: the Money tab shows the payments, refunds, credits, and credit usage', async () => {
    const left = paidWithCardAndCreditThenLeft(2)
    const stayed = payment(1, { amount_cents: 1500 })
    fakeApi({
      [PARTICIPANTS]: [player(1), leftForRefund(2)],
      [MONEY]: money({
        payments: [left.payment, stayed],
        refunds: [left.refund],
        credits: [left.credit],
        usages: left.usages,
      }),
    })
    const user = userEvent.setup()
    await openPage()

    await openTab(user, 'Money')

    expect(cellTexts(await screen.findByRole('table', { name: 'Payments' }))).toEqual([
      left.expected.payment,
      [
        `Player 1${short(stayed.payer_user_id)}`, `booking${short(stayed.id)}`, '$15stripe',
        'succeededNo failure', `Paid ${when(stayed.paid_at)}Updated ${when(stayed.updated_at)}`,
      ],
    ])
    expect(cellTexts(screen.getByRole('table', { name: 'Refunds' }))).toEqual([left.expected.refund])
    expect(cellTexts(screen.getByRole('table', { name: 'Credit grants' }))).toEqual([left.expected.credit])
    expect(cellTexts(screen.getByRole('table', { name: 'Credit usage' }))).toEqual(left.expected.usages)
  })

  it('F30-36: selecting a payment in the Money tab opens Payment Detail for that payment', async () => {
    fakeApi({
      [PARTICIPANTS]: [player(1)],
      [MONEY]: money({ payments: [payment(1, { amount_cents: 1500 })] }),
    })
    const user = userEvent.setup()
    const { router } = await openPage()
    await openTab(user, 'Money')

    const payments = await screen.findByRole('table', { name: 'Payments' })
    await user.click(within(payments).getByRole('link', { name: 'booking' }))

    expect(router.state.location.pathname).toBe(`/admin/money/payments/${payment(1).id}`)
  })

  it('F30-36: selecting a refund opens Refund Detail for that refund', async () => {
    // Player 1 paid $15 by card and left on time for a refund.
    fakeApi({
      [PARTICIPANTS]: [leftForRefund(1)],
      [MONEY]: money({
        payments: [payment(1, { amount_cents: 1500 })], refunds: [refund(1, { amount_cents: 1500 })],
      }),
    })
    const user = userEvent.setup()
    const { router } = await openPage()
    await openTab(user, 'Money')

    const refunds = await screen.findByRole('table', { name: 'Refunds' })
    await user.click(within(refunds).getByRole('link'))

    expect(router.state.location.pathname).toBe(`/admin/money/refunds/${refund(1).id}`)
  })

  it('F30-36: selecting a credit grant opens Credit Detail for that credit', async () => {
    // Player 1 paid $15 by card and left on time for game credit.
    const paid = payment(1, { amount_cents: 1500 })
    const left = leftForRefund(1)
    const grant = credit(1, {
      amount_cents: 1500,
      available_cents: 1500,
      credit_reason: 'player_cancelled_on_time',
      source_booking_id: paid.booking_id,
      source_game_id: left.game_id,
      issued_by_user_id: null,
      idempotency_key: `player_cancellation:${id(2400)}:credit`,
      note: null,
      created_at: left.cancelled_at,
      updated_at: left.cancelled_at,
    })
    fakeApi({
      [PARTICIPANTS]: [left],
      [MONEY]: money({ payments: [paid], credits: [grant] }),
    })
    const user = userEvent.setup()
    const { router } = await openPage()
    await openTab(user, 'Money')

    const grants = await screen.findByRole('table', { name: 'Credit grants' })
    await user.click(within(grants).getByRole('link'))

    expect(router.state.location.pathname).toBe(`/admin/money/credits/${grant.id}`)
  })

  it('F30-36: selecting credit usage opens Credit Detail for the credit used', async () => {
    // Player 1 paid $10 by card and $5 with a game credit, now all used.
    const spent = creditUsage(1)
    const grant = credit(1, {
      available_cents: 0, credit_status: 'used', updated_at: spent.redeemed_at,
    })
    fakeApi({
      [PARTICIPANTS]: [player(1)],
      [MONEY]: money({ payments: [payment(1)], credits: [grant], usages: [spent] }),
    })
    const user = userEvent.setup()
    const { router } = await openPage()
    await openTab(user, 'Money')

    const usages = await screen.findByRole('table', { name: 'Credit usage' })
    await user.click(within(usages).getByRole('link'))

    expect(router.state.location.pathname).toBe(`/admin/money/credits/${grant.id}`)
  })
})

describe('recorded views', () => {
  // Players 1-6 fill the game, and Player 7 waits.
  const firstWaiting = waitlistEntry(7, { position: 1 })
  const fullGame = {
    [GAME]: gameAnswer(officialGame(THREE_A_SIDE)),
    [PARTICIPANTS]: [...sixPlayers(), waiting(player(7), firstWaiting)],
  }
  // The game behind each tab's one record: the waitlist needs a full game.
  const gameFor = (tab) => (tab === 'Waitlist' ? fullGame : { [PARTICIPANTS]: [player(1)] })

  it('F30-48: the bookings, waitlist, and money are requested only when their tab is opened', async () => {
    fakeApi({ [BOOKINGS]: [], [WAITLIST]: [], [MONEY]: money() })
    const user = userEvent.setup()
    await openPage()
    await openTab(user, 'Roster')
    await openTab(user, 'Chat')
    expect([requestsTo(BOOKINGS), requestsTo(WAITLIST), requestsTo(MONEY)].map((sent) => sent.length))
      .toEqual([0, 0, 0])

    await openTab(user, 'Bookings')
    await screen.findByText('No bookings yet')
    expect([requestsTo(BOOKINGS), requestsTo(WAITLIST), requestsTo(MONEY)].map((sent) => sent.length))
      .toEqual([1, 0, 0])
    await openTab(user, 'Waitlist')
    await screen.findByText('No waitlist entries yet')
    await openTab(user, 'Money')
    await screen.findByText('No money ledger rows yet')
    expect([requestsTo(BOOKINGS), requestsTo(WAITLIST), requestsTo(MONEY)].map((sent) => sent.length))
      .toEqual([1, 1, 1])
  })

  it.each([
    ['Bookings', BOOKINGS, 'Official game bookings', 'Booking summary', [booking(1)]],
    ['Waitlist', WAITLIST, 'Official game waitlist', 'Waitlist summary', [firstWaiting]],
    ['Money', MONEY, 'Official game money ledger', 'Money summary', money({ payments: [payment(1, { amount_cents: 1500 })] })],
  ])('F30-49: when the %s view cannot be recorded, that tab shows an error and no data', async (tab, endpoint, regionName, summaryName, earlierAnswer) => {
    // The tab first loads, then the view cannot be recorded when it is opened again.
    fakeApi({
      ...gameFor(tab),
      [endpoint]: inTurn(earlierAnswer, apiError(503, AUDIT_UNAVAILABLE)),
    })
    const user = userEvent.setup()
    await openPage()
    await openTab(user, tab)
    expect(await within(screen.getByRole('region', { name: regionName })).findByLabelText(summaryName))
      .toBeInTheDocument()
    await openTab(user, 'Overview')

    await openTab(user, tab)

    const region = screen.getByRole('region', { name: regionName })
    expect(await within(region).findByText(AUDIT_UNAVAILABLE)).toBeInTheDocument()
    expect(within(region).queryByLabelText(summaryName)).not.toBeInTheDocument()
    expect(within(region).queryByRole('article')).not.toBeInTheDocument()
    expect(within(region).queryByRole('table')).not.toBeInTheDocument()
  })

  it.each([
    ['Bookings', BOOKINGS, 'Official game bookings', 'Booking summary', [booking(1)]],
    ['Waitlist', WAITLIST, 'Official game waitlist', 'Waitlist summary', [firstWaiting]],
    ['Money', MONEY, 'Official game money ledger', 'Money summary', money({ payments: [payment(1, { amount_cents: 1500 })] })],
  ])('F30-49: reopening %s never renders cached data before a failed audit', async (tab, endpoint, regionName, summaryName, earlierAnswer) => {
    let failAudit
    const pendingAudit = new Promise((_, reject) => {
      failAudit = () => reject(apiError(503, AUDIT_UNAVAILABLE))
    })
    fakeApi({ ...gameFor(tab), [endpoint]: inTurn(earlierAnswer, pendingAudit) })
    const user = userEvent.setup()
    await openPage()
    await openTab(user, tab)
    expect(await within(screen.getByRole('region', { name: regionName })).findByLabelText(summaryName))
      .toBeInTheDocument()
    await openTab(user, 'Overview')

    let renderedCachedData = false
    const observeAddedNodes = (records) => {
      for (const record of records) {
        for (const node of record.addedNodes) {
          if (node.nodeType !== Node.ELEMENT_NODE) continue
          if (node.getAttribute('aria-label') === summaryName
            || node.querySelector(`[aria-label="${summaryName}"]`)) {
            renderedCachedData = true
          }
        }
      }
    }
    const observer = new MutationObserver(observeAddedNodes)
    observer.observe(document.body, { childList: true, subtree: true })
    try {
      await openTab(user, tab)
      const region = screen.getByRole('region', { name: regionName })
      expect(requestsTo(endpoint)).toHaveLength(2)
      observeAddedNodes(observer.takeRecords())
      expect(renderedCachedData).toBe(false)
      expect(within(region).queryByLabelText(summaryName)).not.toBeInTheDocument()
      expect(within(region).queryByRole('article')).not.toBeInTheDocument()
      expect(within(region).queryByRole('table')).not.toBeInTheDocument()
      failAudit()
      expect(await within(region).findByText(AUDIT_UNAVAILABLE)).toBeInTheDocument()
      observeAddedNodes(observer.takeRecords())
      expect(renderedCachedData).toBe(false)
      expect(within(region).queryByLabelText(summaryName)).not.toBeInTheDocument()
      expect(within(region).queryByRole('article')).not.toBeInTheDocument()
      expect(within(region).queryByRole('table')).not.toBeInTheDocument()
    } finally {
      observer.disconnect()
    }

    // Inspect the first render as well as the DOM: React can flush the
    // request Effect before a click test observes the committed page.
    let hookRequests = 0
    fakeApi({
      [endpoint]: () => {
        hookRequests += 1
        return hookRequests === 1 ? earlierAnswer : new Promise(() => {})
      },
    })
    const hookProps = {
      canViewMoneyData: true,
      currentUser: { uid: 'firebase-admin', getIdToken: vi.fn().mockResolvedValue('test-token') },
      gameId: id(1),
      isAdminAccessLoading: false,
      openTab: tab.toLowerCase(),
      tabOpenCount: 1,
    }
    const snapshots = []
    const ledgerRows = (state) => tab === 'Bookings'
      ? state.bookings
      : tab === 'Waitlist' ? state.waitlistEntries : state.moneyLedger.payments
    const { rerender, result, unmount } = renderHook((props) => {
      const state = useAdminOfficialGameLedgers(props)
      snapshots.push(ledgerRows(state))
      return state
    }, { initialProps: hookProps })
    try {
      await waitFor(() => expect(ledgerRows(result.current)).toHaveLength(1))
      rerender({ ...hookProps, openTab: 'overview', tabOpenCount: 2 })
      snapshots.length = 0
      rerender({ ...hookProps, tabOpenCount: 3 })
      expect(snapshots[0]).toEqual([])
    } finally {
      unmount()
    }
  })
})
