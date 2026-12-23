import { screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import {
  GAME,
  GAME_ID,
  PARTICIPANTS,
  apiError,
  departed,
  eveningIn,
  fakeApi,
  gameAnswer,
  guestOf,
  historicalGame,
  officialGame,
  openPage,
  player,
  renderPage,
  openTab,
  requestsTo,
  signIn,
  staffAdded,
  factValue,
} from './officialGameManageTestKit.jsx'

vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
  ...(await importOriginal()), apiRequest: vi.fn(),
}))
vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))

beforeEach(() => {
  signIn()
})

function summary() {
  return screen.getByRole('region', { name: 'Official game summary' })
}

function overview() {
  return screen.getByRole('region', { name: 'Official game overview' })
}

describe('summary and Overview', () => {
  it('F30-1: the summary shows the game details, the roster count, and the venue', async () => {
    const startsAt = eveningIn(3)
    const game = officialGame({ startsAt, minutes: 90, total_spots: 16 })
    fakeApi({
      [GAME]: gameAnswer(game),
      [PARTICIPANTS]: [player(1), player(2), departed(player(3), 'on_time')],
    })

    await openPage()

    const date = new Intl.DateTimeFormat('en-US', {
      weekday: 'short', month: 'short', day: 'numeric', year: 'numeric',
    }).format(new Date(startsAt))
    const time = (instant) => new Intl.DateTimeFormat('en-US', {
      hour: 'numeric', minute: '2-digit',
    }).format(new Date(instant))
    expect(within(summary()).getByRole('heading', { name: 'Union Park 7v7' })).toBeInTheDocument()
    expect(factValue(summary(), 'Date')).toBe(date)
    expect(factValue(summary(), 'Time')).toBe(`${time(startsAt)}-${time(startsAt + 90 * 60 * 1000)}`)
    expect(factValue(summary(), 'Duration')).toBe('90 min')
    expect(factValue(summary(), 'Environment')).toBe('Outdoor')
    expect(factValue(summary(), 'Format')).toBe('7v7')
    expect(factValue(summary(), 'Player group')).toBe('Coed')
    expect(factValue(summary(), 'Skill')).toBe('Intermediate')
    expect(factValue(summary(), 'Price')).toBe('$15 per player')
    expect(factValue(summary(), 'Roster')).toBe('2 / 16')
    expect(factValue(summary(), 'Venue')).toBe('Union Park')
  })

  it('F30-1: the Overview shows status, host, address, neighborhood, roster count, players, and guests', async () => {
    const host = staffAdded(1)
    const owner = player(2)
    fakeApi({
      [GAME]: gameAnswer(officialGame({ host_user_id: host.user_id, total_spots: 16 })),
      [PARTICIPANTS]: [host, owner, guestOf(owner, 3)],
    })

    await openPage()

    expect(factValue(overview(), 'Status')).toBe('Active')
    expect(factValue(overview(), 'Host')).toBe('Player 1')
    expect(factValue(overview(), 'Address')).toBe('1501 W Randolph St, Chicago, IL 60607')
    expect(factValue(overview(), 'Neighborhood')).toBe('West Loop')
    expect(factValue(overview(), 'Roster')).toBe('3/16')
    expect(factValue(overview(), 'Players')).toBe('2')
    expect(factValue(overview(), 'Guests')).toBe('1')
  })

  it('F30-4: the roster count, host, players, and guests count every roster row, beyond the first page', async () => {
    // Players 1-88 left the game: staff removed the odd-numbered ones, and the
    // even-numbered ones dropped on time. Players 89-100 are still on it.
    const left = Array.from({ length: 88 }, (_, index) => (
      departed(player(index + 1), index % 2 === 0 ? 'removed' : 'on_time')))
    const staying = Array.from({ length: 12 }, (_, index) => player(index + 89))
    // The host and the guest come after the first 100 rows.
    const host = staffAdded(101)
    fakeApi({
      [GAME]: gameAnswer(officialGame({ host_user_id: host.user_id, total_spots: 16 })),
      [PARTICIPANTS]: [...left, ...staying, host, guestOf(staying[0], 102)],
    })

    await openPage()

    expect(requestsTo(PARTICIPANTS).map((sent) => sent.query.offset)).toEqual(['0', '100'])
    expect(factValue(summary(), 'Roster')).toBe('14 / 16')
    expect(factValue(overview(), 'Host')).toBe('Player 101')
    expect(factValue(overview(), 'Players')).toBe('13')
    expect(factValue(overview(), 'Guests')).toBe('1')
    await openTab(userEvent.setup(), 'Roster')
    const roster = screen.getByRole('table', { name: 'Active roster' })
    expect(within(roster).getByText('Player 89')).toBeInTheDocument()
    expect(within(roster).getByText('Player 101')).toBeInTheDocument()
    expect(within(roster).getAllByRole('row').slice(1)).toHaveLength(14)
  })

  it('F30-3: after a price edit, the summary shows the new price', async () => {
    fakeApi({
      [GAME]: gameAnswer(officialGame({ price_per_player_cents: 1500 })),
      [PARTICIPANTS]: [player(1, { price_cents: 1000 })],
    })

    await openPage()

    expect(factValue(summary(), 'Price')).toBe('$15 per player')
  })

  it('F30-2: a community or missing game ID shows a not-found error and no summary', async () => {
    fakeApi({ [GAME]: apiError(404, 'Official game not found.') })

    renderPage()

    expect(await screen.findByText('Official game not found.')).toBeInTheDocument()
    expect(screen.queryByRole('region', { name: 'Official game summary' })).not.toBeInTheDocument()
    expect(screen.queryByRole('navigation', { name: 'Official game management' })).not.toBeInTheDocument()
  })

  it('F30-50: a cancelled game opens with its summary and tabs', async () => {
    fakeApi({
      [GAME]: gameAnswer(historicalGame('cancelled')),
    })

    renderPage()

    expect(await screen.findByRole('region', { name: 'Official game summary' })).toBeInTheDocument()
    expect(factValue(overview(), 'Status')).toBe('Cancelled')
    const tabs = screen.getByRole('navigation', { name: 'Official game management' })
    expect(within(tabs).getAllByRole('button').map((tab) => tab.textContent)).toEqual([
      'Overview', 'Roster', 'Bookings', 'Waitlist', 'Money', 'Chat', 'Photos', 'Activity',
    ])
  })

  for (const status of ['completed', 'expired', 'removed']) {
    it(`F30-50: ${status === 'expired' ? 'an' : 'a'} ${status} game opens with its summary and tabs`, async () => {
      // State set by hand: no app workflow reaches it yet
      fakeApi({ [GAME]: gameAnswer(historicalGame(status)) })

      renderPage()

      await waitFor(() => expect(
        screen.queryByRole('region', { name: 'Official game summary' }),
      ).toBeInTheDocument())
      const summary = screen.getByRole('region', { name: 'Official game summary' })
      expect(summary).toBeInTheDocument()
      expect(factValue(overview(), 'Status')).toBe(status[0].toUpperCase() + status.slice(1))
      const tabs = screen.getByRole('navigation', { name: 'Official game management' })
      expect(within(tabs).getAllByRole('button').map((tab) => tab.textContent)).toEqual([
        'Overview', 'Roster', 'Bookings', 'Waitlist', 'Money', 'Chat', 'Photos', 'Activity',
      ])
    })
  }
})

describe('header', () => {
  it('F30-1: the header offers Back to Official Games, Edit game to its edit page, and Cancel game', async () => {
    fakeApi()
    const user = userEvent.setup()
    const { router } = await openPage()

    expect(screen.getByRole('link', { name: 'Edit game' }))
      .toHaveAttribute('href', `/admin/official-games/${GAME_ID}/edit`)
    expect(screen.getByRole('button', { name: 'Cancel game' })).toBeEnabled()
    await user.click(screen.getByRole('link', { name: 'Back' }))
    expect(router.state.location.pathname).toBe('/admin/official-games')
  })

  it('F30-45: for a game that started an hour ago, Cancel game is disabled and the reason is shown', async () => {
    fakeApi({ [GAME]: gameAnswer(officialGame({ startsAt: Date.now() - 60 * 60 * 1000 })) })

    await openPage()

    const cancel = screen.getByRole('button', { name: 'Cancel game' })
    expect(cancel).toBeDisabled()
    expect(cancel).toHaveAccessibleDescription('Games cannot be cancelled after start time.')
    expect(screen.queryByText('Games cannot be cancelled after start time.')).toBeVisible()
  })

  it('F30-45: for a cancelled game, Cancel game is disabled and the reason is shown', async () => {
    fakeApi({
      [GAME]: gameAnswer(historicalGame('cancelled')),
    })

    await openPage()

    const cancel = screen.getByRole('button', { name: 'Cancel game' })
    expect(cancel).toBeDisabled()
    expect(cancel).toHaveAccessibleDescription('Game already cancelled.')
    expect(screen.queryByText('Game already cancelled.')).toBeVisible()
  })

  for (const status of ['completed', 'expired', 'removed']) {
    it(`F30-45: for ${status === 'expired' ? 'an' : 'a'} ${status} game, Cancel game is disabled and the reason is shown`, async () => {
      // State set by hand: no app workflow reaches it yet
      fakeApi({ [GAME]: gameAnswer(historicalGame(status)) })

      await openPage()

      const cancel = screen.getByRole('button', { name: 'Cancel game' })
      expect(cancel).toBeDisabled()
      expect(cancel).toHaveAccessibleDescription('Only active games can be cancelled.')
      expect(screen.getByText('Only active games can be cancelled.')).toBeVisible()
    })
  }
})
