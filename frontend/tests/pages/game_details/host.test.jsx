import { cleanup, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { apiRequest } from '../../../src/lib/apiClient.js'
import {
  asHost,
  asStaff,
  communityGame,
  deferred,
  fakePageApi,
  GAME_ID,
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
