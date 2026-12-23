import { cleanup, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { apiRequest } from '../../../src/lib/apiClient.js'
import {
  asHost,
  asStaff,
  BOOKING_ID,
  communityGame,
  deferred,
  fakePageApi,
  GAME_ID,
  guestRow,
  HOST_ID,
  hostRow,
  officialGame,
  renderGame,
  requested,
  rosterRow,
  serverError,
  startedAgo,
} from './gameDetailsTestKit.jsx'

const adminAccess = vi.hoisted(() => ({ hasAdminAccess: false }))

vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
  ...(await importOriginal()),
  apiRequest: vi.fn(),
}))
vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))
vi.mock('../../../src/pages/admin/shared/useAdminAccess.js', () => ({
  useAdminAccess: () => ({ hasAdminAccess: adminAccess.hasAdminAccess }),
}))
vi.mock('../../../src/components/BrowseAppNav.jsx', () => ({ default: () => null }))

beforeEach(() => {
  adminAccess.hasAdminAccess = false
  asHost()
})

const HOSTED = communityGame({ showHostId: true })
const CANCELLED_AT = '2026-06-02T18:00:00Z'

function hostGuestRow(number) {
  return rosterRow({
    id: `00000000-0000-4000-8000-00000000005${number}`,
    booking_id: null,
    participant_type: 'guest',
    user_id: null,
    guest_of_user_id: HOST_ID,
    display_name_snapshot: `Host Player guest ${number}`,
    roster_order: number + 1,
  })
}

// The error messages shown inside a dialog.
function alerts(dialog) {
  return within(dialog).queryAllByRole('alert').map((alert) => alert.textContent)
}

async function openManageGuests(user) {
  await screen.findByRole('heading', { name: 'Central Field 7v7' })
  await user.click(screen.getAllByRole('button', { name: /^Manage Guests/ })[0])
  return screen.getByRole('dialog', { name: 'Manage Guests' })
}

describe('Game Details: hosting', () => {
  it('F16-6: the host sees Hosting with Edit Game, Manage Guests, Cancel Game, and Share Game', async () => {
    fakePageApi(HOSTED)
    renderGame()

    await screen.findByRole('heading', { name: 'Central Field 7v7' })
    expect(screen.getAllByLabelText('Hosting status').length).toBeGreaterThan(0)
    expect(screen.getAllByRole('link', { name: 'Edit Game' })[0]).toHaveAttribute('href', `/games/${GAME_ID}/edit`)
    expect(screen.getAllByRole('button', { name: 'Manage Guests 0/6' })[0]).toBeEnabled()
    expect(screen.getAllByRole('button', { name: 'Cancel Game' })[0]).toBeEnabled()
    expect(screen.getAllByRole('button', { name: 'Share Game' })[0]).toBeEnabled()
  })

  it('F16-8: saving an allowed host guest count updates occupancy after the request succeeds', async () => {
    const user = userEvent.setup()
    const save = deferred()
    let saved = false
    fakePageApi(HOSTED, {
      'GET /games/{game_id}': () => (saved
        ? communityGame({ showHostId: true, roster_counts: { occupied_spots: 2, spots_remaining: 12, waitlist_count: 0 } })
        : HOSTED),
      'GET /games/{game_id}/participants': () => (saved ? [hostRow(), hostGuestRow(1)] : [hostRow()]),
      'POST /games/{game_id}/guests/add': () => save.promise,
    })
    renderGame()
    const dialog = await openManageGuests(user)

    await user.click(within(dialog).getByRole('button', { name: 'Add one guest' }))
    await user.click(within(dialog).getByRole('button', { name: 'Save Changes' }))
    expect(screen.getByLabelText('0 of 6 host guests added')).toBeInTheDocument()
    saved = true
    save.resolve({ status: 'guests_added', message: 'Host guests added.', added_count: 1, booking_id: null })

    expect(await screen.findByLabelText('1 of 6 host guests added')).toBeInTheDocument()
    expect(screen.getByText('2/14')).toBeInTheDocument()
  })

  it('F16-8: cancelling the host guest modal changes nothing', async () => {
    const user = userEvent.setup()
    fakePageApi(HOSTED)
    renderGame()
    const dialog = await openManageGuests(user)

    await user.click(within(dialog).getByRole('button', { name: 'Add one guest' }))
    await user.click(within(dialog).getByRole('button', { name: 'Cancel' }))

    expect(screen.queryAllByRole('dialog', { name: 'Manage Guests' })).toHaveLength(0)
    expect(screen.getByLabelText('0 of 6 host guests added')).toBeInTheDocument()
    expect(requested(`/games/${GAME_ID}/guests/add`)).toBe(false)
  })

  it('F16-8: the host cannot choose more guests than the host guest limit or open capacity allow', async () => {
    const user = userEvent.setup()
    fakePageApi(communityGame({
      showHostId: true, roster_counts: { occupied_spots: 12, spots_remaining: 2, waitlist_count: 0 },
    }))
    renderGame()
    let dialog = await openManageGuests(user)
    await user.click(within(dialog).getByRole('button', { name: 'Add one guest' }))
    await user.click(within(dialog).getByRole('button', { name: 'Add one guest' }))
    expect(within(dialog).getByRole('button', { name: 'Add one guest' })).toBeDisabled()
    expect(within(dialog).getByText('Only 2 can be reserved right now.')).toBeInTheDocument()
    cleanup()

    fakePageApi(HOSTED)
    renderGame()
    dialog = await openManageGuests(user)
    for (let added = 0; added < 6; added += 1) {
      await user.click(within(dialog).getByRole('button', { name: 'Add one guest' }))
    }
    expect(within(dialog).getByText('6/6 reserved for your game')).toBeInTheDocument()
    expect(within(dialog).getByRole('button', { name: 'Add one guest' })).toBeDisabled()
  })

  it('F16-9: confirming cancellation cancels the game and shows the cancelled state', async () => {
    const user = userEvent.setup()
    let cancelled = false
    const cancelledGame = communityGame({ showHostId: true, game_status: 'cancelled', cancelled_at: CANCELLED_AT })
    fakePageApi(HOSTED, {
      'GET /games/{game_id}': () => (cancelled ? cancelledGame : HOSTED),
      'GET /games/{game_id}/participants': () => [hostRow(cancelled ? {
        participant_status: 'cancelled', cancellation_type: 'host_cancelled', cancelled_at: CANCELLED_AT,
      } : {})],
      'POST /games/{game_id}/cancel': () => {
        cancelled = true
        return { ...cancelledGame, roster_counts: null }
      },
    })
    renderGame()

    await screen.findByRole('heading', { name: 'Central Field 7v7' })
    await user.click(screen.getAllByRole('button', { name: 'Cancel Game' })[0])
    await user.click(within(screen.getByRole('dialog', { name: 'Cancel game?' })).getByRole('button', { name: 'Cancel Game' }))

    expect(await screen.findAllByText('Game cancelled. Players were notified.')).not.toHaveLength(0)
    expect(screen.queryAllByLabelText('Cancelled status')).not.toHaveLength(0)
  })

  it('F16-14: after start, Edit Game and Cancel Game are unavailable', async () => {
    fakePageApi(communityGame({ showHostId: true, startsAt: startedAgo(1) }))
    renderGame()

    await screen.findByRole('heading', { name: 'Central Field 7v7' })
    screen.getAllByRole('button', { name: 'Edit Game' }).forEach((button) => expect(button).toBeDisabled())
    expect(screen.queryAllByRole('link', { name: 'Edit Game' })).toHaveLength(0)
    screen.getAllByRole('button', { name: 'Cancel Game' }).forEach((button) => expect(button).toBeDisabled())
  })

  it("F16-15: a rejected stale action shows the server's error in its dialog and does not claim success", async () => {
    const user = userEvent.setup()
    fakePageApi(HOSTED, {
      // The page still shows open places, but a player took the last one first.
      'POST /games/{game_id}/guests/add': serverError(400, 'Not enough spots are available for host guests.'),
    })
    renderGame()
    const dialog = await openManageGuests(user)

    await user.click(within(dialog).getByRole('button', { name: 'Add one guest' }))
    await user.click(within(dialog).getByRole('button', { name: 'Save Changes' }))

    await screen.findAllByText('Not enough spots are available for host guests.')
    expect(alerts(dialog)).toEqual(['Not enough spots are available for host guests.'])
    expect(screen.getByLabelText('0 of 6 host guests added')).toBeInTheDocument()
  })

  it('F16-19: a rejected host change shows the error in its dialog and keeps the game', async () => {
    const user = userEvent.setup()
    fakePageApi(HOSTED, { 'POST /games/{game_id}/cancel': serverError(403, 'Verified email required.') })
    renderGame()

    await screen.findByRole('heading', { name: 'Central Field 7v7' })
    await user.click(screen.getAllByRole('button', { name: 'Cancel Game' })[0])
    const dialog = screen.getByRole('dialog', { name: 'Cancel game?' })
    await user.click(within(dialog).getByRole('button', { name: 'Cancel Game' }))

    await screen.findAllByText('Verified email required.')
    expect(alerts(dialog)).toEqual(['Verified email required.'])
    expect(screen.getAllByLabelText('Hosting status').length).toBeGreaterThan(0)
    expect(screen.queryAllByLabelText('Cancelled status')).toHaveLength(0)
  })

  it('F16-20: a suspended host keeps the host actions', async () => {
    asHost({ account_status: 'suspended' })
    fakePageApi(HOSTED)
    renderGame()

    await screen.findByRole('heading', { name: 'Central Field 7v7' })
    expect(screen.getAllByRole('link', { name: 'Edit Game' })[0]).toHaveAttribute('href', `/games/${GAME_ID}/edit`)
    expect(screen.getAllByRole('button', { name: 'Manage Guests 0/6' })[0]).toBeEnabled()
    expect(screen.getAllByRole('button', { name: 'Cancel Game' })[0]).toBeEnabled()
  })

  it('F16-29: Cancel Game for staff on an official game opens Official Game Manage', async () => {
    const user = userEvent.setup()
    asStaff()
    adminAccess.hasAdminAccess = true
    fakePageApi(officialGame())
    const router = renderGame()

    await screen.findByRole('heading', { name: 'Evening Pickup' })
    await user.click(screen.getAllByRole('button', { name: 'Cancel Game' })[0])

    expect(await screen.findByRole('heading', { name: 'Official Game Manage' })).toBeInTheDocument()
    expect(router.state.location.pathname).toBe(`/admin/official-games/${GAME_ID}`)
    expect(vi.mocked(apiRequest).mock.calls.some(([path]) => path.endsWith('/cancel'))).toBe(false)
  })

  it('F16-29: Cancel Game for staff on a community game they do not host opens Community Game Detail', async () => {
    const user = userEvent.setup()
    asStaff()
    adminAccess.hasAdminAccess = true
    // The server shows staff the community game's host.
    fakePageApi(communityGame({ showHostId: true }))
    const router = renderGame()

    await screen.findByRole('heading', { name: 'Central Field 7v7' })
    await user.click(screen.getAllByRole('button', { name: 'Cancel Game' })[0])

    expect(await screen.findByRole('heading', { name: 'Community Game Detail' })).toBeInTheDocument()
    expect(router.state.location.pathname).toBe(`/admin/community-games/${GAME_ID}`)
    expect(vi.mocked(apiRequest).mock.calls.some(([path]) => path.endsWith('/cancel'))).toBe(false)
  })
})

// An official game staff made this player host of: their own spot is free,
// and they hold it on a booking like any other player.
const OFFICIAL_HOST = rosterRow({
  participant_type: 'admin_added',
  user_id: HOST_ID,
  display_name_snapshot: 'Host Player',
})

function hostedOfficialGame({ withGuest = false } = {}) {
  const places = withGuest ? 2 : 1
  fakePageApi(officialGame({
    host_user_id: HOST_ID,
    roster_counts: { occupied_spots: places, spots_remaining: 14 - places, waitlist_count: 0 },
    viewer_leaving_returns_money: withGuest,
  }), {
    'GET /games/{game_id}/participants': withGuest ? [OFFICIAL_HOST, guestRow(OFFICIAL_HOST)] : [OFFICIAL_HOST],
    'POST /games/{game_id}/leave': {
      status: 'left_game',
      message: 'You left the game. $10.00 in game credit was added to your account.',
      refund_eligible: true,
      participant_id: OFFICIAL_HOST.id,
      booking_id: BOOKING_ID,
    },
  })
}

async function openOfficialAttendance(user) {
  await screen.findByRole('heading', { name: 'Evening Pickup' })
  await user.click(screen.getAllByRole('button', { name: 'Edit Attendance' })[0])
  return screen.getByRole('dialog', { name: 'Edit attendance?' })
}

describe('Game Details: hosting an official game', () => {
  it('F16-35: an official host sees Hosting with the confirmed player\'s Edit Attendance, not the community host controls', async () => {
    hostedOfficialGame()
    renderGame()

    await screen.findByRole('heading', { name: 'Evening Pickup' })
    expect(screen.queryAllByRole('link', { name: 'Edit Game' })).toHaveLength(0)
    expect(screen.queryAllByRole('button', { name: /^Manage Guests/ })).toHaveLength(0)
    expect(screen.queryAllByRole('button', { name: 'Cancel Game' })).toHaveLength(0)
    expect(screen.getAllByLabelText('Hosting status').length).toBeGreaterThan(0)
    expect(screen.getAllByRole('button', { name: 'Edit Attendance' })[0]).toBeEnabled()
  })

  it('F16-35: an official host adds a guest through checkout like any player', async () => {
    const user = userEvent.setup()
    hostedOfficialGame()
    const router = renderGame()
    const dialog = await openOfficialAttendance(user)

    await user.click(within(dialog).getByRole('button', { name: 'Increase guests' }))
    const toCheckout = within(dialog).getByRole('button', { name: 'Continue to Checkout' })
    expect(toCheckout).toBeEnabled()
    await user.click(toCheckout)

    expect(await screen.findByRole('heading', { name: 'Game Checkout' })).toBeInTheDocument()
    expect(router.state.location.search).toBe('?mode=add-guests&guest_count=1')
  })

  it('F16-35: an official host leaving with a paid guest chooses a refund or game credit, as the usual terms ask', async () => {
    const user = userEvent.setup()
    hostedOfficialGame({ withGuest: true })
    renderGame()
    const dialog = await openOfficialAttendance(user)

    expect(within(dialog).getByRole('group', { name: 'How would you like your money back?' })).toBeInTheDocument()
    await user.click(within(dialog).getByLabelText('Game credit'))
    await user.click(within(dialog).getByRole('button', { name: 'Leave Game' }))

    const leave = vi.mocked(apiRequest).mock.calls.find(([path]) => path === `/games/${GAME_ID}/leave`)
    expect(JSON.parse(leave[1].body)).toEqual({ relief_choice: 'game_credit' })
  })

  it('F16-35: a fully credited solo host can leave without a refund choice', async () => {
    const user = userEvent.setup()
    const host = { ...OFFICIAL_HOST, participant_type: 'registered_user' }
    fakePageApi(officialGame({ host_user_id: HOST_ID, viewer_leaving_returns_money: false }), {
      'GET /games/{game_id}/participants': [host],
      'POST /games/{game_id}/leave': {
        status: 'left_game', message: 'You left the game.', refund_eligible: false,
        participant_id: host.id, booking_id: BOOKING_ID,
      },
    })
    renderGame()
    const dialog = await openOfficialAttendance(user)

    expect(within(dialog).queryByRole('group', { name: 'How would you like your money back?' })).not.toBeInTheDocument()
    await user.click(within(dialog).getByRole('button', { name: 'Leave Game' }))

    const leave = vi.mocked(apiRequest).mock.calls.find(([path]) => path === `/games/${GAME_ID}/leave`)
    expect(JSON.parse(leave[1].body)).toEqual({})
    expect(await screen.findAllByText('You left the game.')).not.toHaveLength(0)
  })
})
