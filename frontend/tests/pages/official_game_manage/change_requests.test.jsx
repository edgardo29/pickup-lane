import { screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import {
  AUDIT_UNAVAILABLE,
  CHANGE_CLOSE,
  CHANGE_CREDIT_FAILED,
  CHANGE_IMPACT_CHANGED,
  CHANGE_PREVIEW,
  CHANGE_PROCESS,
  CHANGE_REQUESTS,
  GAME,
  PARTICIPANTS,
  apiError,
  changePreview,
  changeRequest,
  changeRequestPages,
  changeResult,
  confirmIdentity,
  declineIdentity,
  departed,
  fakeApi,
  gameAnswer,
  guestOf,
  historicalGame,
  id,
  inTurn,
  NO_LONGER_ELIGIBLE,
  openPage,
  openTab,
  player,
  recentSignInRequired,
  requestsTo,
  rosterNames,
  signIn,
  storedTime,
  factValue,
} from './officialGameManageTestKit.jsx'

vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
  ...(await importOriginal()), apiRequest: vi.fn(),
}))
vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))

const when = (iso) => new Intl.DateTimeFormat(undefined, { dateStyle: 'medium', timeStyle: 'short' })
  .format(new Date(iso))

beforeEach(() => {
  signIn()
})

function requestRows() {
  const table = within(screen.getByRole('region', { name: 'Change-related removal requests' }))
    .getByRole('table', { name: 'Change requests' })
  return within(table).getAllByRole('row').slice(1)
}

// Open the Roster tab and Player 1's change request, and wait for its preview.
async function openProcessing(user) {
  await openPage()
  await openTab(user, 'Roster')
  await screen.findByRole('table', { name: 'Change requests' })
  await user.click(screen.getByRole('button', { name: 'Review change request from Player 1' }))
  const dialog = screen.getByRole('dialog', { name: 'Change request' })
  await within(dialog).findByText('Relief')
  return dialog
}

// The status each listed change request shows.
function requestStatuses() {
  return requestRows().map((row) => within(row).getAllByRole('cell')[2].textContent)
}

async function submitProcessing(user, dialog, reason = 'New time does not work') {
  await user.type(within(dialog).getByRole('textbox', { name: /Processing reason/ }), reason)
  await user.click(within(dialog).getByRole('button', { name: 'Remove and provide relief' }))
}

describe('change requests', () => {
  it('F30-31: the Roster tab lists each changed-game removal request with the player, booking, and chosen relief, and the player is still on the roster', async () => {
    const owner = player(1)
    const second = player(3)
    // The list shows the newest request first.
    const ownerRequest = changeRequest(owner, { party_size: 2 })
    const secondRequest = changeRequest(second, {
      relief_choice: 'game_credit',
      submitted_at: storedTime(Date.now() - 2 * 60 * 60 * 1000),
    })
    fakeApi({
      [PARTICIPANTS]: [owner, guestOf(owner, 2), second],
      [CHANGE_REQUESTS]: changeRequestPages([ownerRequest, secondRequest]),
    })
    const user = userEvent.setup()
    await openPage()

    await openTab(user, 'Roster')

    await screen.findByRole('table', { name: 'Change requests' })
    const rows = requestRows()
    expect(rows.map((row) => within(row).getAllByRole('cell').map((cell) => cell.textContent)))
      .toEqual([
        [
          `Player 1Booking ${owner.booking_id} · Confirmed · 2 players on booking · Asked ${when(ownerRequest.submitted_at)}`,
          'Refund to original payment', 'Waiting for review', '',
        ],
        [
          `Player 3Booking ${second.booking_id} · Confirmed · 1 player on booking · Asked ${when(secondRequest.submitted_at)}`,
          'Game credit', 'Waiting for review', '',
        ],
      ])
    expect(rosterNames('Active roster')).toEqual(['Player 1', 'Player 1 guest 1', 'Player 3'])
  })

  it('F30-31: the Roster tab lists every change request, beyond the first page', async () => {
    // Newest first. The first 100 were processed, so each player's place went to
    // the next; only Player 101 is still in the game.
    const players = Array.from({ length: 101 }, (_, index) => player(index + 1))
    const requests = players.map((row, index) => changeRequest(row, {
      submitted_at: storedTime(Date.now() - (60 + index) * 60_000),
      ...(index < 100 && {
        request_status: 'completed',
        booking_status: 'cancelled',
        party_size: 0,
        processed_at: storedTime(Date.now() - (30 + index) * 60_000),
      }),
    }))
    const roster = players.map((row, index) => (
      index < 100 ? departed(row, 'removed', requests[index].processed_at) : row
    ))
    fakeApi({
      [PARTICIPANTS]: roster,
      [CHANGE_REQUESTS]: changeRequestPages(requests),
    })
    const user = userEvent.setup()
    await openPage()

    await openTab(user, 'Roster')

    await screen.findByRole('table', { name: 'Change requests' })
    expect(requestsTo(CHANGE_REQUESTS).map((sent) => sent.query.offset)).toEqual(['0', '100'])
    expect(requestRows()).toHaveLength(101)
    expect(within(requestRows()[100]).getAllByRole('cell').map((cell) => cell.textContent)).toEqual([
      `Player 101Booking ${players[100].booking_id} · Confirmed · 1 player on booking · Asked ${when(requests[100].submitted_at)}`,
      'Refund to original payment', 'Waiting for review', '',
    ])
  })

  it('F30-32: processing a request shows its removal and relief preview', async () => {
    const owner = player(1)
    const guest = guestOf(owner, 2)
    const request = changeRequest(owner, { party_size: 2 })
    fakeApi({
      [PARTICIPANTS]: [owner, guest],
      [CHANGE_REQUESTS]: changeRequestPages([request]),
      [CHANGE_PREVIEW]: changePreview(request, [guest, owner], { return_cents: 3000, cash_refund_cents: 3000 }),
    })
    const user = userEvent.setup()

    const dialog = await openProcessing(user)

    expect(factValue(dialog, 'Chosen relief')).toBe('Refund to original payment')
    expect(factValue(dialog, 'Card refund')).toBe('$30')
    expect(within(dialog).getByText('Player 1', { selector: 'strong' })).toBeInTheDocument()
    expect(within(dialog).getByText('Player 1 guest 1', { selector: 'strong' })).toBeInTheDocument()
  })

  it('F30-32: processing a request needs a reason with text', async () => {
    const owner = player(1)
    const guest = guestOf(owner, 2)
    const request = changeRequest(owner, { party_size: 2 })
    fakeApi({
      [PARTICIPANTS]: [owner, guest],
      [CHANGE_REQUESTS]: changeRequestPages([request]),
      [CHANGE_PREVIEW]: changePreview(request, [guest, owner], { return_cents: 3000, cash_refund_cents: 3000 }),
    })
    const user = userEvent.setup()
    const dialog = await openProcessing(user)

    const submit = within(dialog).getByRole('button', { name: 'Remove and provide relief' })
    expect(submit).toBeDisabled()
    const reason = within(dialog).getByRole('textbox', { name: /Processing reason/ })
    await user.type(reason, '   ')
    expect(submit).toBeDisabled()
    await user.clear(reason)
    await user.type(reason, 'New time does not work')
    expect(submit).toBeEnabled()
  })

  it('F30-32: processing a request asks for identity confirmation, then sends the preview token and reason and shows the result', async () => {
    const owner = player(1)
    const guest = guestOf(owner, 2)
    let roster = [owner, guest]
    const request = changeRequest(owner, { party_size: 2 })
    let requests = [request]
    fakeApi({
      [PARTICIPANTS]: () => roster,
      [CHANGE_REQUESTS]: (sent) => changeRequestPages(requests)(sent),
      [CHANGE_PREVIEW]: changePreview(request, [guest, owner], { return_cents: 3000, cash_refund_cents: 3000 }),
      [CHANGE_PROCESS]: inTurn(recentSignInRequired(), () => {
        const result = changeResult(request, [guest, owner], { cash_refund_cents: 3000 })
        roster = roster.map((row) => departed(row, 'removed', storedTime(Date.now())))
        requests = [result.request]
        return result
      }),
    })
    const user = userEvent.setup()
    const dialog = await openProcessing(user)

    await submitProcessing(user, dialog)
    expect(await screen.findByRole('dialog', { name: 'Confirm identity' })).toBeInTheDocument()
    await confirmIdentity(user, 'process this change request')

    expect(await within(dialog).findByText('Refund in progress', { selector: 'strong' })).toBeInTheDocument()
    expect(factValue(dialog, 'Players removed')).toBe('2')
    expect(factValue(dialog, 'Card refund')).toBe('$30')
    expect(requestsTo(CHANGE_PROCESS).map((sent) => sent.body)).toEqual([
      { preview_token: 'b'.repeat(64), reason: 'New time does not work' },
      { preview_token: 'b'.repeat(64), reason: 'New time does not work' },
    ])
  })

  it('F30-32: after a request is processed, its player leaves the roster and the list shows its new status', async () => {
    const owner = player(1)
    const request = changeRequest(owner)
    let roster = [owner, player(2)]
    let requests = [request]
    fakeApi({
      [PARTICIPANTS]: () => roster,
      [CHANGE_REQUESTS]: (sent) => changeRequestPages(requests)(sent),
      [CHANGE_PREVIEW]: changePreview(request, [owner]),
      [CHANGE_PROCESS]: () => {
        const result = changeResult(request, [owner])
        roster = [departed(owner, 'removed', storedTime(Date.now())), player(2)]
        requests = [result.request]
        return result
      },
    })
    const user = userEvent.setup()
    const dialog = await openProcessing(user)

    await submitProcessing(user, dialog)
    await within(dialog).findByText('Refund in progress', { selector: 'strong' })
    await user.click(within(dialog).getByRole('button', { name: 'Close change request' }))

    expect(rosterNames('Active roster')).toEqual(['Player 2'])
    await waitFor(() => expect(requestStatuses()).toEqual(['Refund in progress']))
  })

  it('F30-32: declining identity confirmation processes nothing', async () => {
    const owner = player(1)
    const request = changeRequest(owner)
    fakeApi({
      [PARTICIPANTS]: [owner],
      [CHANGE_REQUESTS]: changeRequestPages([request]),
      [CHANGE_PREVIEW]: changePreview(request, [owner]),
      [CHANGE_PROCESS]: recentSignInRequired(),
    })
    const user = userEvent.setup()
    const dialog = await openProcessing(user)

    await submitProcessing(user, dialog)
    await declineIdentity(user)

    expect(await within(dialog).findByText('Identity confirmation was cancelled.')).toBeInTheDocument()
    // Only the first attempt, which the server answered by asking for identity.
    expect(requestsTo(CHANGE_PROCESS)).toHaveLength(1)
    expect(within(dialog).queryByText('Players removed')).not.toBeInTheDocument()
    expect(within(dialog).getByRole('button', { name: 'Remove and provide relief' })).toBeEnabled()
  })

  it('F30-32: a processing reason stops at 1,000 characters', async () => {
    const owner = player(1)
    const request = changeRequest(owner)
    fakeApi({
      [PARTICIPANTS]: [owner],
      [CHANGE_REQUESTS]: changeRequestPages([request]),
      [CHANGE_PREVIEW]: changePreview(request, [owner]),
    })
    const user = userEvent.setup()
    const dialog = await openProcessing(user)

    const reason = within(dialog).getByRole('textbox', { name: /Processing reason/ })
    await user.click(reason)
    await user.paste(`${'a'.repeat(1000)}b`)

    expect(reason).toHaveValue('a'.repeat(1000))
  })

  it('F30-28: when processing is refused because the booking changed, the page shows the error and the latest preview', async () => {
    const owner = player(1)
    const guest = guestOf(owner, 2)
    const request = changeRequest(owner, { party_size: 2 })
    let roster = [owner, guest]
    let requests = [request]
    // The latest preview arrives only when the test lets it.
    let sendLatestPreview
    const latestPreview = new Promise((resolve) => { sendLatestPreview = resolve })
    fakeApi({
      [PARTICIPANTS]: () => roster,
      [CHANGE_REQUESTS]: (sent) => changeRequestPages(requests)(sent),
      [CHANGE_PREVIEW]: inTurn(
        changePreview(request, [guest, owner], { return_cents: 3000, cash_refund_cents: 3000 }),
        () => latestPreview,
      ),
      // Player 1 removed their guest after staff opened the preview.
      [CHANGE_PROCESS]: () => {
        roster = [owner, departed(guest, 'on_time', storedTime(Date.now()))]
        requests = [{ ...request, party_size: 1, booking_status: 'partially_cancelled' }]
        return apiError(409, CHANGE_IMPACT_CHANGED)
      },
    })
    const user = userEvent.setup()
    const dialog = await openProcessing(user)
    expect(factValue(dialog, 'Card refund')).toBe('$30')

    await submitProcessing(user, dialog)

    expect(await within(dialog).findByText(CHANGE_IMPACT_CHANGED)).toBeInTheDocument()
    await waitFor(() => expect(requestsTo(CHANGE_PREVIEW)).toHaveLength(2))
    expect(within(dialog).queryByText('Card refund')).not.toBeInTheDocument()
    expect(within(dialog).queryByRole('button', { name: 'Remove and provide relief' }))
      .not.toBeInTheDocument()
    sendLatestPreview(changePreview(requests[0], [owner], { preview_token: 'c'.repeat(64) }))
    await waitFor(() => expect(factValue(dialog, 'Card refund')).toBe('$15'))
  })

  it('F30-33: when game credit cannot be returned, the error shows and the request shows as failed, ready to try again', async () => {
    const owner = player(1)
    const pending = changeRequest(owner)
    const failed = { ...pending, request_status: 'failed' }
    const relief = { return_cents: 1500, cash_refund_cents: 1000, credit_restore_cents: 500 }
    let requests = [pending]
    fakeApi({
      [PARTICIPANTS]: [owner],
      [CHANGE_REQUESTS]: (sent) => changeRequestPages(requests)(sent),
      [CHANGE_PREVIEW]: inTurn(
        changePreview(pending, [owner], relief),
        changePreview(failed, [owner], { ...relief, preview_token: 'c'.repeat(64) }),
      ),
      [CHANGE_PROCESS]: () => {
        requests = [failed]
        return apiError(409, CHANGE_CREDIT_FAILED)
      },
    })
    const user = userEvent.setup()
    const dialog = await openProcessing(user)
    expect(factValue(dialog, 'Status')).toBe('Waiting for review')

    await submitProcessing(user, dialog)

    expect(await within(dialog).findByText(CHANGE_CREDIT_FAILED)).toBeInTheDocument()
    await waitFor(() => expect(factValue(dialog, 'Status')).toBe('Failed'))
    expect(within(dialog).getByRole('button', { name: 'Remove and provide relief' })).toBeEnabled()
    await user.click(within(dialog).getByRole('button', { name: 'Close change request' }))
    await waitFor(() => expect(requestStatuses()).toEqual(['Failed']))
  })

  it('F30-33: when the refund fails during processing, the result says it needs Money Issue review', async () => {
    const owner = player(1)
    // State set by hand: no app workflow reaches it yet
    // The payment has no Stripe charge, so its refund failed at once.
    const request = changeRequest(owner)
    let roster = [owner]
    let requests = [request]
    fakeApi({
      [PARTICIPANTS]: () => roster,
      [CHANGE_REQUESTS]: (sent) => changeRequestPages(requests)(sent),
      [CHANGE_PREVIEW]: changePreview(request, [owner]),
      [CHANGE_PROCESS]: () => {
        const result = changeResult(request, [owner], {
          refund_follow_up_required: true,
          money_issue_ids: [id(1500)],
        })
        roster = [departed(owner, 'removed', storedTime(Date.now()))]
        requests = [{ ...result.request, request_status: 'failed' }]
        return { ...result, request: requests[0] }
      },
    })
    const user = userEvent.setup()
    const dialog = await openProcessing(user)

    await submitProcessing(user, dialog)

    expect(await within(dialog).findByText('Player removed, refund needs Money Issue review')).toBeInTheDocument()
  })

  it('F30-49: when a change request preview view cannot be recorded, the preview shows an error and no relief', async () => {
    const owner = player(1)
    const request = changeRequest(owner)
    fakeApi({
      [PARTICIPANTS]: [owner],
      [CHANGE_REQUESTS]: changeRequestPages([request]),
      [CHANGE_PREVIEW]: apiError(503, AUDIT_UNAVAILABLE),
    })
    const user = userEvent.setup()
    await openPage()
    await openTab(user, 'Roster')
    await screen.findByRole('table', { name: 'Change requests' })

    await user.click(screen.getByRole('button', { name: 'Review change request from Player 1' }))

    const dialog = screen.getByRole('dialog', { name: 'Change request' })
    await waitFor(() => expect(dialog).toHaveTextContent(AUDIT_UNAVAILABLE))
    expect(within(dialog).queryByText('Relief')).not.toBeInTheDocument()
    expect(within(dialog).queryByText('Player 1', { selector: 'strong' })).not.toBeInTheDocument()
    expect(within(dialog).queryByRole('button', { name: 'Remove and provide relief' })).not.toBeInTheDocument()
  })

  it('F30-34: a request whose player has left is closed with a reason and shows as no longer eligible', async () => {
    const owner = player(1)
    // The player left after asking, so their booking is cancelled and no one is left to remove.
    const request = changeRequest(owner, { booking_status: 'cancelled', party_size: 0 })
    let requests = [request]
    fakeApi({
      [PARTICIPANTS]: [departed(owner, 'on_time', storedTime(Date.now() - 30 * 60_000))],
      [CHANGE_REQUESTS]: (sent) => changeRequestPages(requests)(sent),
      [CHANGE_PREVIEW]: changePreview(request, [], {
        can_process: false,
        can_close: true,
        blocking_reason: NO_LONGER_ELIGIBLE,
        return_cents: 0,
        cash_refund_cents: 0,
        preview_token: '',
      }),
      [CHANGE_CLOSE]: () => {
        const closed = { ...request, request_status: 'rejected', processed_at: storedTime(Date.now()) }
        requests = [closed]
        return closed
      },
    })
    const user = userEvent.setup()
    await openPage()
    await openTab(user, 'Roster')
    await screen.findByRole('table', { name: 'Change requests' })

    await user.click(screen.getByRole('button', { name: 'Review change request from Player 1' }))
    const dialog = screen.getByRole('dialog', { name: 'Change request' })
    expect(await within(dialog).findByText(NO_LONGER_ELIGIBLE)).toBeInTheDocument()
    expect(within(dialog).queryByRole('button', { name: 'Remove and provide relief' })).not.toBeInTheDocument()
    const submit = within(dialog).getByRole('button', { name: 'Close request' })
    expect(submit).toBeDisabled()
    await user.type(within(dialog).getByRole('textbox', { name: /Closing reason/ }), 'Player already left')
    await user.click(submit)

    expect(await within(dialog).findByText('No longer eligible', { selector: 'strong' })).toBeInTheDocument()
    expect(requestsTo(CHANGE_CLOSE).map((sent) => sent.body)).toEqual([{ reason: 'Player already left' }])
    await user.keyboard('{Escape}')
    expect(screen.queryByRole('dialog', { name: 'Change request' })).not.toBeInTheDocument()
    await waitFor(() => expect(requestStatuses()).toEqual(['No longer eligible']))
  })

  it('F30-65: the preview of a request for a completed game says why it cannot be processed and offers no processing', async () => {
    const owner = player(1)
    // Player 1 asked before the game, which has since been completed.
    const request = changeRequest(owner, { submitted_at: storedTime(Date.now() - 3 * 24 * 60 * 60_000) })
    const blocked = 'Only requests for published active official games can be processed.'
    fakeApi({
      // State set by hand: no app workflow reaches it yet
      [GAME]: gameAnswer(historicalGame('completed')),
      [PARTICIPANTS]: [owner],
      [CHANGE_REQUESTS]: changeRequestPages([request]),
      [CHANGE_PREVIEW]: changePreview(request, [owner], {
        can_process: false,
        blocking_reason: blocked,
        return_cents: 0,
        cash_refund_cents: 0,
      }),
    })
    const user = userEvent.setup()

    const dialog = await openProcessing(user)

    expect(within(dialog).getByText(blocked)).toBeInTheDocument()
    expect(within(dialog).queryByRole('button', { name: 'Remove and provide relief' })).not.toBeInTheDocument()
  })
})
