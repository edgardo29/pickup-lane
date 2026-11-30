import { cleanup, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { apiRequest } from '../../../src/lib/apiClient.js'
import {
  asHost,
  BOOKING_ID,
  communityGame,
  deferred,
  fakePageApi,
  GAME_ID,
  guestRow,
  hostRow,
  renderGame,
  rosterRow,
  serverError,
  signedInAs,
  startedAgo,
  UNEXPECTED_ERROR,
  waitlistedRow,
} from './gameDetailsTestKit.jsx'

vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
  ...(await importOriginal()),
  apiRequest: vi.fn(),
}))
vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))
vi.mock('../../../src/pages/admin/shared/useAdminAccess.js', () => ({
  useAdminAccess: () => ({ hasAdminAccess: false }),
}))
vi.mock('../../../src/components/BrowseAppNav.jsx', () => ({ default: () => null }))

beforeEach(() => {
  signedInAs()
})

const OWNER = rosterRow()
const GUEST = guestRow(OWNER)
const BOOKED = communityGame({ roster_counts: { occupied_spots: 2, spots_remaining: 12, waitlist_count: 0 } })
const BOOKED_WITH_GUEST = communityGame({
  roster_counts: { occupied_spots: 3, spots_remaining: 11, waitlist_count: 0 },
})
const LEFT = {
  status: 'left_game', message: 'You left the game.', refund_eligible: false,
  participant_id: OWNER.id, booking_id: BOOKING_ID,
}
const GUEST_REMOVED = {
  status: 'guests_removed', message: 'Guest attendance updated.', removed_count: 1, booking_id: BOOKING_ID,
}

// The error messages shown inside a dialog.
function alerts(dialog) {
  return within(dialog).queryAllByRole('alert').map((alert) => alert.textContent)
}

async function openAttendance(user, label = 'Edit Attendance') {
  await screen.findByRole('heading', { name: 'Central Field 7v7' })
  await user.click(screen.getAllByRole('button', { name: label })[0])
  return screen.getByRole('dialog', { name: label === 'Leave Waitlist' ? 'Edit waitlist?' : 'Edit attendance?' })
}

describe('Game Details: changing attendance', () => {
  it('F16-6: a confirmed player sees Joined with Edit Attendance', async () => {
    fakePageApi(BOOKED, { 'GET /games/{game_id}/participants': [hostRow(), OWNER] })
    renderGame()

    await screen.findByRole('heading', { name: 'Central Field 7v7' })
    expect(screen.getAllByLabelText('Joined status').length).toBeGreaterThan(0)
    expect(screen.getAllByRole('button', { name: 'Edit Attendance' })[0]).toBeEnabled()
    expect(screen.queryAllByRole('button', { name: 'Join Game' })).toHaveLength(0)
  })

  it('F16-6: a waitlisted player sees Waitlisted with Leave Waitlist', async () => {
    fakePageApi(communityGame({ roster_counts: { occupied_spots: 14, spots_remaining: 0, waitlist_count: 1 } }), {
      'GET /games/{game_id}/participants': [hostRow(), waitlistedRow()],
    })
    renderGame()

    await screen.findByRole('heading', { name: 'Central Field 7v7' })
    expect(screen.getAllByLabelText('Waitlisted status').length).toBeGreaterThan(0)
    expect(screen.getAllByRole('button', { name: 'Leave Waitlist' })[0]).toBeEnabled()
  })

  it('F16-7: leaving updates the roster only after the request succeeds', async () => {
    const user = userEvent.setup()
    const leave = deferred()
    let left = false
    fakePageApi(BOOKED, {
      'GET /games/{game_id}': () => (left ? communityGame() : BOOKED),
      'GET /games/{game_id}/participants': () => (left ? [hostRow()] : [hostRow(), OWNER]),
      'POST /games/{game_id}/leave': () => leave.promise,
    })
    renderGame()
    const dialog = await openAttendance(user)

    await user.click(within(dialog).getByRole('button', { name: 'Leave Game' }))
    expect(screen.getAllByLabelText('Joined status').length).toBeGreaterThan(0)
    left = true
    leave.resolve(LEFT)

    expect((await screen.findAllByRole('button', { name: 'Join Game' }))[0]).toBeEnabled()
    expect(screen.queryAllByLabelText('Joined status')).toHaveLength(0)
  })

  it('F16-7: removing a guest updates the roster only after the request succeeds', async () => {
    const user = userEvent.setup()
    const removal = deferred()
    let removed = false
    fakePageApi(BOOKED_WITH_GUEST, {
      'GET /games/{game_id}': () => (removed ? BOOKED : BOOKED_WITH_GUEST),
      'GET /games/{game_id}/participants': () => (removed ? [hostRow(), OWNER] : [hostRow(), OWNER, GUEST]),
      'POST /games/{game_id}/guests/remove': () => removal.promise,
    })
    renderGame()
    const dialog = await openAttendance(user)

    await user.click(within(dialog).getByRole('button', { name: 'Decrease guests' }))
    await user.click(within(dialog).getByRole('button', { name: 'Update Guests' }))
    expect(screen.getByText('3/14')).toBeInTheDocument()
    removed = true
    removal.resolve(GUEST_REMOVED)

    expect(await screen.findByText('2/14')).toBeInTheDocument()
    expect(apiRequest).toHaveBeenCalledWith(`/games/${GAME_ID}/guests/remove`, expect.objectContaining({
      method: 'POST', body: JSON.stringify({ remove_count: 1 }),
    }))
  })

  it('F16-7: adding guests opens add-guest checkout without changing attendance first', async () => {
    const user = userEvent.setup()
    fakePageApi(BOOKED, { 'GET /games/{game_id}/participants': [hostRow(), OWNER] })
    const router = renderGame()
    const dialog = await openAttendance(user)

    await user.click(within(dialog).getByRole('button', { name: 'Increase guests' }))
    await user.click(within(dialog).getByRole('button', { name: 'Continue to Checkout' }))

    expect(await screen.findByRole('heading', { name: 'Game Checkout' })).toBeInTheDocument()
    expect(router.state.location.search).toBe('?mode=add-guests&guest_count=1')
    const attendanceRequests = vi.mocked(apiRequest).mock.calls
      .map(([path]) => path)
      .filter((path) => /\/(leave|guests\/add|guests\/remove|booking-guests\/add)$/.test(path))
    expect(attendanceRequests).toEqual([])
  })

  it('F16-14: after the five-minute cutoff, Edit Attendance and Manage Guests are unavailable', async () => {
    const started = { startsAt: startedAgo(5), roster_counts: BOOKED.roster_counts }
    fakePageApi(communityGame(started), { 'GET /games/{game_id}/participants': [hostRow(), OWNER] })
    renderGame()
    await screen.findByRole('heading', { name: 'Central Field 7v7' })
    expect(screen.queryAllByRole('button', { name: 'Edit Attendance' })).toHaveLength(0)
    cleanup()

    asHost()
    fakePageApi(communityGame({ ...started, showHostId: true }), {
      'GET /games/{game_id}/participants': [hostRow(), OWNER],
    })
    renderGame()
    await screen.findByRole('heading', { name: 'Central Field 7v7' })
    screen.getAllByRole('button', { name: /^Manage Guests/ }).forEach((button) => {
      expect(button).toBeDisabled()
    })
  })

  it('F16-17: a failed action keeps the game and shows feedback in its dialog', async () => {
    const user = userEvent.setup()
    fakePageApi(BOOKED, {
      'GET /games/{game_id}/participants': [hostRow(), OWNER],
      'POST /games/{game_id}/leave': UNEXPECTED_ERROR(),
    })
    renderGame()
    const dialog = await openAttendance(user)

    await user.click(within(dialog).getByRole('button', { name: 'Leave Game' }))

    await screen.findAllByText('An unexpected error occurred.')
    expect(alerts(dialog)).toEqual(['An unexpected error occurred.'])
    expect(screen.getByRole('heading', { name: 'Central Field 7v7' })).toBeInTheDocument()
    expect(screen.getAllByLabelText('Joined status').length).toBeGreaterThan(0)
  })

  it('F16-19: a rejected attendance change shows the error in its dialog and keeps the booking', async () => {
    const user = userEvent.setup()
    fakePageApi(BOOKED, {
      'GET /games/{game_id}/participants': [hostRow(), OWNER],
      'POST /games/{game_id}/leave': serverError(403, 'Verified email required.'),
    })
    renderGame()
    const dialog = await openAttendance(user)

    await user.click(within(dialog).getByRole('button', { name: 'Leave Game' }))

    await screen.findAllByText('Verified email required.')
    expect(alerts(dialog)).toEqual(['Verified email required.'])
    expect(screen.getAllByLabelText('Joined status').length).toBeGreaterThan(0)
  })

  it('F16-20: a suspended confirmed player keeps Edit Attendance', async () => {
    const user = userEvent.setup()
    signedInAs({ account_status: 'suspended' })
    fakePageApi(BOOKED, { 'GET /games/{game_id}/participants': [hostRow(), OWNER] })
    renderGame()
    const dialog = await openAttendance(user)

    expect(within(dialog).getByRole('button', { name: 'Leave Game' })).toBeEnabled()
  })

  it('F16-20: a suspended confirmed player cannot add guests', async () => {
    const user = userEvent.setup()
    signedInAs({ account_status: 'suspended' })
    fakePageApi(BOOKED, { 'GET /games/{game_id}/participants': [hostRow(), OWNER] })
    renderGame()
    const dialog = await openAttendance(user)

    expect(within(dialog).getByRole('button', { name: 'Increase guests' })).toBeDisabled()
  })

  it('F16-24: an existing participant can still leave while paused', async () => {
    const user = userEvent.setup()
    fakePageApi(communityGame({ join_enforcement_status: 'paused', roster_counts: BOOKED.roster_counts }), {
      'GET /games/{game_id}/participants': [hostRow(), OWNER],
    })
    renderGame()
    const dialog = await openAttendance(user)

    expect(within(dialog).getByRole('button', { name: 'Leave Game' })).toBeEnabled()
  })

  it('F16-24: an existing participant cannot add or remove guests while paused', async () => {
    const user = userEvent.setup()
    fakePageApi(communityGame({ join_enforcement_status: 'paused', roster_counts: BOOKED_WITH_GUEST.roster_counts }), {
      'GET /games/{game_id}/participants': [hostRow(), OWNER, GUEST],
    })
    renderGame()
    const dialog = await openAttendance(user)

    expect(within(dialog).getByRole('button', { name: 'Increase guests' })).toBeDisabled()
    expect(within(dialog).getByRole('button', { name: 'Decrease guests' })).toBeDisabled()
  })

  it('F16-25: an existing player can add guests again after the pause is lifted', async () => {
    const user = userEvent.setup()
    fakePageApi(BOOKED, { 'GET /games/{game_id}/participants': [hostRow(), OWNER] })
    renderGame()
    const dialog = await openAttendance(user)

    expect(within(dialog).getByRole('button', { name: 'Increase guests' })).toBeEnabled()
  })
})
