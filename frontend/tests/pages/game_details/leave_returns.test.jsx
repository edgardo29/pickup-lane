import { screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { apiRequest } from '../../../src/lib/apiClient.js'
import {
  BOOKING_ID,
  fakePageApi,
  GAME_ID,
  guestRow,
  officialGame,
  renderGame,
  rosterRow,
  signedInAs,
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

afterEach(() => {
  vi.useRealTimers()
})

const OWNER = rosterRow()
const GUEST = guestRow(OWNER)
const HOUR = 60 * 60 * 1000

// A player who booked a paid official game. The server tells a booked player
// whether leaving now would return money: 24 or more hours before start.
function bookedOfficialGame({ startsInHours = 48, withGuest = false, price = 1000 } = {}) {
  const places = withGuest ? 2 : 1
  fakePageApi(officialGame({
    startsAt: new Date(Date.now() + startsInHours * HOUR),
    price_per_player_cents: price,
    roster_counts: { occupied_spots: places, spots_remaining: 14 - places, waitlist_count: 0 },
    viewer_leaving_returns_money: startsInHours >= 24,
  }), {
    'GET /games/{game_id}/participants': withGuest ? [OWNER, GUEST] : [OWNER],
    'POST /games/{game_id}/leave': {
      status: 'left_game',
      message: 'You left the game. $10.00 in game credit was added to your account.',
      refund_eligible: true,
      participant_id: OWNER.id,
      booking_id: BOOKING_ID,
    },
    'POST /games/{game_id}/guests/remove': {
      status: 'guests_removed',
      message: 'Guest attendance updated. Your $10.00 refund to your original payment method is being processed.',
      removed_count: 1,
      booking_id: BOOKING_ID,
    },
  })
}

async function openAttendance(user) {
  await screen.findByRole('heading', { name: 'Evening Pickup' })
  await user.click(screen.getAllByRole('button', { name: 'Edit Attendance' })[0])
  return screen.getByRole('dialog', { name: 'Edit attendance?' })
}

// Whether a status message, read out without moving focus, says this text.
async function announced(text) {
  await screen.findAllByText(text)
  return screen.queryAllByRole('status').some((message) => message.textContent === text)
}

// Status messages in the bar fixed to the bottom of narrow screens, where the
// sidebar is hidden.
async function announcedInBottomBar(text) {
  await screen.findAllByText(text)
  const bar = screen.getByRole('complementary', { name: 'Booking bar' })
  return within(bar).queryAllByRole('status').map((message) => message.textContent)
}

function requestBody(path) {
  const call = vi.mocked(apiRequest).mock.calls.find(([calledPath]) => calledPath === path)
  return call && JSON.parse(call[1].body)
}

describe('Game Details: getting money back when leaving a paid official game', () => {
  it('F16-30: leaving a paid official game 24 or more hours before start asks the player to choose a refund or game credit', async () => {
    const user = userEvent.setup()
    bookedOfficialGame()
    renderGame()
    const dialog = await openAttendance(user)

    const choice = within(dialog).getByRole('group', { name: 'How would you like your money back?' })
    expect(within(choice).getByLabelText('Refund to original payment method')).not.toBeChecked()
    expect(within(choice).getByLabelText('Game credit')).not.toBeChecked()
    expect(within(dialog).getByRole('button', { name: 'Leave Game' })).toBeDisabled()
  })

  it('F16-30: after a price drop to free, a player who paid is still asked to choose a refund or game credit', async () => {
    const user = userEvent.setup()
    bookedOfficialGame({ price: 0 })
    renderGame()
    const dialog = await openAttendance(user)

    expect(within(dialog).getByRole('group', { name: 'How would you like your money back?' })).toBeInTheDocument()
    expect(within(dialog).getByRole('button', { name: 'Leave Game' })).toBeDisabled()
  })

  it('F16-30: the chosen refund or game credit is sent with the leave', async () => {
    const user = userEvent.setup()
    bookedOfficialGame()
    renderGame()
    const dialog = await openAttendance(user)

    await user.click(within(dialog).getByLabelText('Game credit'))
    await user.click(within(dialog).getByRole('button', { name: 'Leave Game' }))

    expect(requestBody(`/games/${GAME_ID}/leave`)).toEqual({ relief_choice: 'game_credit' })
  })

  it('F16-34: after leaving with value returned, the page announces what is coming back', async () => {
    const user = userEvent.setup()
    bookedOfficialGame()
    renderGame()
    const dialog = await openAttendance(user)

    await user.click(within(dialog).getByLabelText('Game credit'))
    await user.click(within(dialog).getByRole('button', { name: 'Leave Game' }))

    expect(await announced(
      'You left the game. $10.00 in game credit was added to your account.',
    )).toBe(true)
  })

  it('F16-34: after removing a guest with value returned, the page announces what is coming back', async () => {
    const user = userEvent.setup()
    bookedOfficialGame({ withGuest: true })
    renderGame()
    const dialog = await openAttendance(user)

    await user.click(within(dialog).getByRole('button', { name: 'Decrease guests' }))
    await user.click(within(dialog).getByLabelText('Refund to original payment method'))
    await user.click(within(dialog).getByRole('button', { name: 'Update Guests' }))

    expect(await announced(
      'Guest attendance updated. Your $10.00 refund to your original payment method is being processed.',
    )).toBe(true)
  })

  it('F16-31: removing guests from a paid official booking 24 or more hours before start asks for the same choice and sends it', async () => {
    const user = userEvent.setup()
    bookedOfficialGame({ withGuest: true })
    renderGame()
    const dialog = await openAttendance(user)

    await user.click(within(dialog).getByRole('button', { name: 'Decrease guests' }))
    expect(within(dialog).getByRole('button', { name: 'Update Guests' })).toBeDisabled()
    await user.click(within(dialog).getByLabelText('Refund to original payment method'))
    await user.click(within(dialog).getByRole('button', { name: 'Update Guests' }))

    expect(requestBody(`/games/${GAME_ID}/guests/remove`)).toEqual({
      remove_count: 1, relief_choice: 'original_payment_method',
    })
  })

  it('F16-34: on a narrow screen, after leaving with value returned, the bottom bar announces what is coming back', async () => {
    const user = userEvent.setup()
    bookedOfficialGame()
    renderGame()
    const dialog = await openAttendance(user)

    await user.click(within(dialog).getByLabelText('Game credit'))
    await user.click(within(dialog).getByRole('button', { name: 'Leave Game' }))

    expect(await announcedInBottomBar(
      'You left the game. $10.00 in game credit was added to your account.',
    )).toEqual(['You left the game. $10.00 in game credit was added to your account.'])
  })

  it('F16-34: on a narrow screen, after removing a guest with value returned, the bottom bar announces what is coming back', async () => {
    const user = userEvent.setup()
    bookedOfficialGame({ withGuest: true })
    renderGame()
    const dialog = await openAttendance(user)

    await user.click(within(dialog).getByRole('button', { name: 'Decrease guests' }))
    await user.click(within(dialog).getByLabelText('Refund to original payment method'))
    await user.click(within(dialog).getByRole('button', { name: 'Update Guests' }))

    const message = 'Guest attendance updated. Your $10.00 refund to your original payment method is being processed.'
    expect(await announcedInBottomBar(message)).toEqual([message])
  })

  it('F16-32: within 24 hours of start, leaving or removing guests offers no choice', async () => {
    const user = userEvent.setup()
    bookedOfficialGame({ startsInHours: 23, withGuest: true })
    renderGame()
    const dialog = await openAttendance(user)

    expect(within(dialog).queryAllByRole('group', { name: 'How would you like your money back?' })).toHaveLength(0)
    await user.click(within(dialog).getByRole('button', { name: 'Leave Game' }))

    expect(requestBody(`/games/${GAME_ID}/leave`)).toEqual({})
  })

  it('F16-32: exactly 24 hours before start, leaving still asks for the choice', async () => {
    // Hold the browser clock still so the start is exactly 24 hours away.
    vi.useFakeTimers({ toFake: ['Date'] })
    vi.setSystemTime(new Date('2026-07-01T17:00:00Z'))
    const user = userEvent.setup()
    bookedOfficialGame({ startsInHours: 24 })
    renderGame()
    const dialog = await openAttendance(user)

    expect(within(dialog).getByRole('group', { name: 'How would you like your money back?' })).toBeInTheDocument()
  })
})
