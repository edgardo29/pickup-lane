import { screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import {
  ADD_PLAYER,
  ASSIGN_HOST,
  GAME,
  HOST_OVERLAP,
  PARTICIPANTS,
  REMOVE_HOST,
  USER_SEARCH,
  addedParticipant,
  apiError,
  departed,
  fakeApi,
  gameAnswer,
  guestOf,
  historicalGame,
  officialGame,
  openPage,
  openTab,
  player,
  requestsTo,
  rosterNames,
  searchAnswer,
  searchResult,
  signIn,
  sixPlayers,
  staffAdded,
  storedTime,
  THREE_A_SIDE,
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

const ADD_AFTER_START = 'Players can only be added before the game starts.'
const ASSIGN_AFTER_START = 'Host can only be assigned before the game starts.'

function rosterPanel() {
  return screen.getByRole('region', { name: 'Official game roster' })
}

function hostPanel() {
  return screen.getByRole('region', { name: 'Official game host' })
}

function activeNames() {
  return rosterNames('Active roster')
}

// Type into a panel's user search and wait for the results.
async function search(user, panel, query) {
  await user.type(within(panel).getByRole('searchbox'), query)
  return within(panel).findAllByRole('button', { name: /@example\.com/ })
}

function result(panel, name) {
  return within(panel).getByRole('button', { name: new RegExp(`^${name}(?!\\d)`) })
}

// The roster row of a person the search also finds, under the same name and email.
function onRoster(row, found) {
  return { ...row, display_name_snapshot: found.display_name, user_email: found.email }
}

// Open the Roster tab and the Remove host dialog.
async function openHostRemoval(user) {
  await openPage()
  await openTab(user, 'Roster')
  await user.click(within(hostPanel()).getByRole('button', { name: 'Remove host' }))
  const dialog = screen.getByRole('dialog', { name: 'Remove host?' })
  return {
    confirm: within(dialog).getByRole('button', { name: 'Remove host' }),
    reason: within(dialog).getByRole('textbox', { name: /Internal reason/ }),
  }
}

describe('roster views', () => {
  it.each(['cancelled', 'completed', 'expired', 'removed'])(
    'F30-50: the %s game Roster tab shows saved players and history', async (status) => {
      // Completed, expired, removed: State set by hand: no app workflow reaches it yet
      const game = historicalGame(status)
      // Staff cancelling the game cancels everyone still on it at that moment.
      const atTheEnd = (row) => (status === 'cancelled'
        ? departed(row, 'game_cancelled', game.cancelled_at)
        : row)
      const current = atTheEnd(player(1))
      const guest = atTheEnd(guestOf(player(1), 2))
      const previous = departed(player(3), 'removed')
      fakeApi({
        [GAME]: gameAnswer(game),
        [PARTICIPANTS]: [current, guest, previous],
      })
      const user = userEvent.setup()
      await openPage()
      await openTab(user, 'Roster')

      const panel = rosterPanel()
      if (status !== 'cancelled') {
        expect(rosterNames('Active roster')).toEqual(['Player 1', 'Player 1 guest 1'])
      }
      await user.click(within(panel).getByRole('button', { name: /History \(/ }))
      const history = within(panel).getByRole('table', { name: 'Roster history' })
      const historyRows = within(history).getAllByRole('row').slice(1)
        .map((row) => within(row).getAllByRole('cell').map((cell) => cell.textContent))
      const day = (iso) => new Intl.DateTimeFormat(undefined, { dateStyle: 'medium' }).format(new Date(iso))
      const removedRow = ['Player 3player3@example.com', 'Removed', day(previous.cancelled_at)]
      if (status === 'cancelled') {
        expect(historyRows).toEqual([
          ['Player 1player1@example.com', 'Game cancelled', day(game.cancelled_at)],
          ['Player 1 guest 1', 'Game cancelled', day(game.cancelled_at)],
          removedRow,
        ])
      } else {
        expect(historyRows).toEqual([removedRow])
      }
    },
  )

  it('F30-4: the Roster tab shows the Active and History views', async () => {
    fakeApi({ [PARTICIPANTS]: [player(1), departed(player(2), 'on_time')] })
    const user = userEvent.setup()
    await openPage()

    await openTab(user, 'Roster')

    const views = within(rosterPanel()).getByRole('group', { name: 'Roster views' })
    expect(within(views).getByRole('button', { name: 'Active (1)' })).toHaveAttribute('aria-pressed', 'true')
    expect(within(views).getByRole('button', { name: 'History (1)' })).toHaveAttribute('aria-pressed', 'false')
    expect(activeNames()).toEqual(['Player 1'])

    await user.click(within(views).getByRole('button', { name: 'History (1)' }))

    expect(rosterNames('Roster history')).toEqual(['Player 2'])
    expect(within(rosterPanel()).queryByRole('table', { name: 'Active roster' })).not.toBeInTheDocument()
  })

  it('F30-4: the History view lists each removed or cancelled roster row with its event and date', async () => {
    const day = (iso) => new Intl.DateTimeFormat(undefined, { dateStyle: 'medium' }).format(new Date(iso))
    const removedAt = storedTime(Date.now() - 2 * 24 * 60 * 60 * 1000)
    const droppedAt = storedTime(Date.now() - 3 * 24 * 60 * 60 * 1000)
    // The game starts in two hours, so leaving an hour ago was late.
    const lateAt = storedTime(Date.now() - 60 * 60 * 1000)
    fakeApi({
      [GAME]: gameAnswer(officialGame({ startsAt: Date.now() + 2 * 60 * 60 * 1000 })),
      [PARTICIPANTS]: [
        player(1),
        departed(player(2), 'removed', removedAt),
        departed(player(3), 'on_time', droppedAt),
        departed(player(4), 'late', lateAt),
      ],
    })
    const user = userEvent.setup()
    await openPage()
    await openTab(user, 'Roster')

    await user.click(within(rosterPanel()).getByRole('button', { name: 'History (3)' }))

    const table = within(rosterPanel()).getByRole('table', { name: 'Roster history' })
    const rows = within(table).getAllByRole('row').slice(1).map((row) =>
      within(row).getAllByRole('cell').map((cell) => cell.textContent))
    expect(rows).toEqual([
      ['Player 2player2@example.com', 'Removed', day(removedAt)],
      ['Player 3player3@example.com', 'Dropped', day(droppedAt)],
      ['Player 4player4@example.com', 'Late drop', day(lateAt)],
    ])
  })
})

describe('adding players', () => {
  it('F30-5: searching, choosing an eligible user, and confirming adds them, and the roster shows the player', async () => {
    let roster = [player(1)]
    fakeApi({
      [PARTICIPANTS]: () => roster,
      [USER_SEARCH]: searchAnswer(searchResult(5, { display_name: 'Jordan Lee' })),
      [ADD_PLAYER]: () => {
        const added = addedParticipant(5, 'Jordan Lee')
        roster = [...roster, { ...added, user_email: 'user5@example.com' }]
        return added
      },
    })
    const user = userEvent.setup()
    await openPage()
    await openTab(user, 'Roster')

    await search(user, rosterPanel(), 'Jor')
    await user.click(result(rosterPanel(), 'Jordan Lee'))
    await user.click(within(rosterPanel()).getByRole('button', { name: 'Add' }))
    const dialog = screen.getByRole('dialog', { name: 'Add Jordan Lee?' })
    await user.click(within(dialog).getByRole('button', { name: 'Add player' }))

    expect((await screen.findByRole('status')).textContent).toBe('Player added.')
    expect(requestsTo(ADD_PLAYER).map((sent) => sent.body)).toEqual([{ user_id: searchResult(5).user_id }])
    expect(activeNames()).toEqual(['Player 1', 'Jordan Lee'])
  })

  it('F30-6: on an open game, each search result that cannot be added shows why and cannot be chosen', async () => {
    // The server lists active users first, then suspended ones.
    const results = [
      searchResult(1, { eligibility: { can_add: false, reason: 'already_on_roster' }, hostEligibility: { credit_paid_spot: true } }),
      searchResult(4),
      searchResult(6, { eligibility: { can_add: false, reason: 'current_host' }, hostEligibility: { can_assign: false, reason: 'current_host' } }),
      searchResult(2, { status: 'suspended', eligibility: { can_add: false, reason: 'inactive_user' }, hostEligibility: { can_assign: false, reason: 'inactive_user' } }),
    ]
    const host = onRoster(staffAdded(6), results[2])
    fakeApi({
      [GAME]: gameAnswer(officialGame({ host_user_id: host.user_id })),
      [PARTICIPANTS]: [onRoster(player(1), results[0]), host],
      [USER_SEARCH]: searchAnswer(...results),
    })
    const user = userEvent.setup()
    await openPage()
    await openTab(user, 'Roster')

    await search(user, rosterPanel(), 'Use')

    const reasons = { 'User 1': 'Already on roster', 'User 2': 'Inactive user', 'User 6': 'Current host' }
    for (const [name, reason] of Object.entries(reasons)) {
      expect(result(rosterPanel(), name)).toHaveTextContent(reason)
      expect(result(rosterPanel(), name)).toBeDisabled()
    }
    expect(result(rosterPanel(), 'User 4')).toBeEnabled()
  })

  // The game's own state decides every result.
  it.each([
    ['full', officialGame(THREE_A_SIDE), 'game_full', 'game_full', 'Game is full'],
    ['started', officialGame({ startsAt: Date.now() - 10 * 60 * 1000 }), 'game_started', 'game_started', 'Game already started'],
    ['cancelled', historicalGame('cancelled'), 'game_not_addable', 'game_not_changeable', 'Game cannot add players'],
  ])('F30-6: on a %s game, no user can be added and the search says why', async (
    state, game, addReason, hostReason, addLabel,
  ) => {
    fakeApi({
      [GAME]: gameAnswer(game),
      // Six other players fill the full game; staff cancelling a game cancels them all.
      [PARTICIPANTS]: sixPlayers(11).map((row) => (
        state === 'cancelled' ? departed(row, 'game_cancelled', game.cancelled_at) : row)),
      [USER_SEARCH]: searchAnswer(searchResult(5, {
        eligibility: { can_add: false, reason: addReason },
        hostEligibility: { can_assign: false, reason: hostReason },
      })),
    })
    const user = userEvent.setup()
    await openPage()
    await openTab(user, 'Roster')

    await search(user, rosterPanel(), 'Use')

    expect(result(rosterPanel(), 'User 5')).toHaveTextContent(addLabel)
    expect(result(rosterPanel(), 'User 5')).toBeDisabled()
  })

  it('F30-6: when a player addition is rejected, the page shows the error', async () => {
    // The game starts just before the add request arrives.
    vi.useFakeTimers({ toFake: ['Date'] })
    const startsAt = Date.now() + 60_000
    fakeApi({
      [GAME]: gameAnswer(officialGame({ startsAt })),
      [PARTICIPANTS]: [player(1)],
      [USER_SEARCH]: searchAnswer(searchResult(5)),
      [ADD_PLAYER]: () => {
        vi.setSystemTime(startsAt)
        return apiError(409, ADD_AFTER_START)
      },
    })
    const user = userEvent.setup()
    await openPage()
    await openTab(user, 'Roster')

    await search(user, rosterPanel(), 'Use')
    await user.click(result(rosterPanel(), 'User 5'))
    await user.click(within(rosterPanel()).getByRole('button', { name: 'Add' }))
    await user.click(within(screen.getByRole('dialog')).getByRole('button', { name: 'Add player' }))

    expect(await screen.findByText(ADD_AFTER_START)).toBeInTheDocument()
    expect(activeNames()).toEqual(['Player 1'])
  })
})

describe('host', () => {
  it('F30-7: searching for a roster player and choosing them as host asks for confirmation, then shows them as the current host', async () => {
    const found = searchResult(5, {
      display_name: 'Jordan Lee', eligibility: { can_add: false, reason: 'already_on_roster' },
    })
    const jordan = onRoster(staffAdded(5), found)
    let game = officialGame()
    fakeApi({
      [GAME]: () => gameAnswer(game),
      [PARTICIPANTS]: [player(1), jordan],
      [USER_SEARCH]: searchAnswer(found),
      [ASSIGN_HOST]: () => {
        game = { ...game, host_user_id: jordan.user_id, updated_at: storedTime(Date.now()) }
        return gameAnswer(game)
      },
    })
    const user = userEvent.setup()
    await openPage()
    await openTab(user, 'Roster')
    expect(within(hostPanel()).getByText('No host assigned')).toBeInTheDocument()

    await search(user, hostPanel(), 'Jor')
    expect(result(hostPanel(), 'Jordan Lee')).toHaveTextContent('On roster')
    await user.click(result(hostPanel(), 'Jordan Lee'))
    await user.click(within(hostPanel()).getByRole('button', { name: 'Assign host' }))
    const dialog = screen.getByRole('dialog', { name: 'Assign Jordan Lee as host?' })
    expect(requestsTo(ASSIGN_HOST)).toHaveLength(0)
    await user.click(within(dialog).getByRole('button', { name: 'Assign host' }))

    expect((await screen.findByRole('status')).textContent).toBe('Host updated.')
    expect(requestsTo(ASSIGN_HOST).map((sent) => sent.body)).toEqual([{ host_user_id: jordan.user_id }])
    expect(within(hostPanel()).getByText('Jordan Lee', { selector: 'strong' })).toBeInTheDocument()
  })

  it('F30-12: assigning a user not on the roster as host shows them as the current host and on the roster', async () => {
    let game = officialGame()
    let roster = [player(1)]
    fakeApi({
      [GAME]: () => gameAnswer(game),
      [PARTICIPANTS]: () => roster,
      [USER_SEARCH]: searchAnswer(searchResult(7, { display_name: 'Sam Rivera' })),
      [ASSIGN_HOST]: () => {
        roster = [...roster, staffAdded(7, { display_name_snapshot: 'Sam Rivera', user_email: 'user7@example.com' })]
        game = { ...game, host_user_id: searchResult(7).user_id, updated_at: storedTime(Date.now()) }
        return gameAnswer(game)
      },
    })
    const user = userEvent.setup()
    await openPage()
    await openTab(user, 'Roster')

    await search(user, hostPanel(), 'Sam')
    expect(result(hostPanel(), 'Sam Rivera')).toHaveTextContent('Added free')
    await user.click(result(hostPanel(), 'Sam Rivera'))
    await user.click(within(hostPanel()).getByRole('button', { name: 'Assign host' }))
    const dialog = screen.getByRole('dialog', {
      name: 'Add Sam Rivera to the roster for free and make them host?',
    })
    await user.click(within(dialog).getByRole('button', { name: 'Assign host' }))

    expect((await screen.findByRole('status')).textContent).toBe('Host updated.')
    expect(activeNames()).toEqual(['Player 1', 'Sam Rivera'])
    expect(within(hostPanel()).getByText('Sam Rivera', { selector: 'strong' })).toBeInTheDocument()
  })

  it('F30-10: assigning a confirmed paid player explains their spot credit before confirming', async () => {
    let game = officialGame({ total_spots: 14, price_per_player_cents: 1000 })
    const roster = Array.from({ length: 12 }, (_, index) => player(index + 1, { price_cents: 1000 }))
    const paid = roster[0]
    fakeApi({
      [GAME]: () => gameAnswer(game),
      [PARTICIPANTS]: roster,
      [USER_SEARCH]: searchAnswer(searchResult(1, {
        display_name: 'Player 1',
        email: 'player1@example.com',
        eligibility: { can_add: false, reason: 'already_on_roster' },
        hostEligibility: { credit_paid_spot: true },
      })),
      [ASSIGN_HOST]: () => {
        game = { ...game, host_user_id: paid.user_id }
        return gameAnswer(game)
      },
    })
    const user = userEvent.setup()
    await openPage()
    await openTab(user, 'Roster')
    expect(within(hostPanel()).getByText('No host assigned')).toBeInTheDocument()

    await search(user, hostPanel(), 'player1@')
    const candidate = result(hostPanel(), 'Player 1')
    expect(candidate).toBeEnabled()
    await user.click(candidate)
    await user.click(within(hostPanel()).getByRole('button', { name: 'Assign host' }))
    const dialog = screen.getByRole('dialog', { name: 'Assign Player 1 as host?' })
    expect(within(dialog).getByText(/their own spot will be returned as game credit/)).toBeInTheDocument()
    expect(requestsTo(ASSIGN_HOST)).toHaveLength(0)

    await user.click(within(dialog).getByRole('button', { name: 'Assign host' }))

    expect((await screen.findByRole('status')).textContent).toBe('Host updated.')
    expect(requestsTo(ASSIGN_HOST).map((sent) => sent.body)).toEqual([{ host_user_id: paid.user_id }])
    expect(within(hostPanel()).getByText('Player 1', { selector: 'strong' })).toBeInTheDocument()
    expect(activeNames()).toEqual(roster.map((spot) => spot.display_name_snapshot))
  })

  it('F30-11: assigning a player whose own spot is free says nothing about game credit', async () => {
    const free = staffAdded(1)
    fakeApi({
      [PARTICIPANTS]: [free],
      [USER_SEARCH]: searchAnswer(searchResult(1, {
        display_name: 'Player 1',
        email: 'player1@example.com',
        eligibility: { can_add: false, reason: 'already_on_roster' },
      })),
    })
    const user = userEvent.setup()
    await openPage()
    await openTab(user, 'Roster')
    expect(within(hostPanel()).getByText('No host assigned')).toBeInTheDocument()

    await search(user, hostPanel(), 'Pla')
    await user.click(result(hostPanel(), 'Player 1'))
    await user.click(within(hostPanel()).getByRole('button', { name: 'Assign host' }))

    const dialog = screen.getByRole('dialog', { name: 'Assign Player 1 as host?' })
    expect(dialog).not.toHaveTextContent(/credit/i)
  })

  it('F30-57: a failed host credit shows the assignment error and keeps the existing host', async () => {
    const candidate = searchResult(1, {
      eligibility: { can_add: false, reason: 'already_on_roster' },
      hostEligibility: { credit_paid_spot: true },
    })
    const currentHost = searchResult(6, {
      eligibility: { can_add: false, reason: 'current_host' },
      hostEligibility: { can_assign: false, reason: 'current_host' },
    })
    const previousHost = onRoster(staffAdded(6), currentHost)
    const message = 'Game could not be saved.'
    fakeApi({
      [GAME]: gameAnswer(officialGame({ host_user_id: previousHost.user_id })),
      [PARTICIPANTS]: [onRoster(player(1), candidate), previousHost],
      [USER_SEARCH]: searchAnswer(candidate, currentHost),
      [ASSIGN_HOST]: apiError(409, message),
    })
    const user = userEvent.setup()
    await openPage()
    await openTab(user, 'Roster')

    await search(user, hostPanel(), 'Use')
    await user.click(result(hostPanel(), 'User 1'))
    await user.click(within(hostPanel()).getByRole('button', { name: 'Assign host' }))
    await user.click(within(screen.getByRole('dialog')).getByRole('button', { name: 'Assign host' }))

    expect(await screen.findByText(message)).toBeInTheDocument()
    expect(within(hostPanel()).getByText(previousHost.display_name_snapshot, { selector: 'strong' })).toBeInTheDocument()
    expect(screen.queryByText('Host updated.')).not.toBeInTheDocument()
  })

  it('F30-9: on an open game, each host search result that cannot become host shows why and cannot be chosen', async () => {
    // Player 1 joined the waitlist for two when the game was full. One player
    // then left, and the one open spot does not fit them.
    // The server lists active users first, then suspended ones.
    const results = [
      searchResult(1, { eligibility: { can_add: false, reason: 'already_on_roster' }, hostEligibility: { can_assign: false, reason: 'spot_not_confirmed' } }),
      searchResult(2, { hostEligibility: { can_assign: false, reason: 'overlapping_hosted_game' } }),
      searchResult(5),
      searchResult(6, { eligibility: { can_add: false, reason: 'current_host' }, hostEligibility: { can_assign: false, reason: 'current_host' } }),
      searchResult(3, { status: 'suspended', eligibility: { can_add: false, reason: 'inactive_user' }, hostEligibility: { can_assign: false, reason: 'inactive_user' } }),
    ]
    const waitlisted = onRoster(player(1), results[0])
    const host = onRoster(staffAdded(6), results[3])
    const others = [7, 8, 9, 10].map((number) => player(number))
    const left = departed(player(11), 'on_time', storedTime(Date.now() - 60 * 60 * 1000))
    const entry = waitlistEntry(1, { party_size: 2, authorized_amount_cents: 3000 })
    fakeApi({
      [GAME]: gameAnswer(officialGame({ ...THREE_A_SIDE, host_user_id: host.user_id })),
      [PARTICIPANTS]: [
        host, ...others, left, waiting(waitlisted, entry), waiting(guestOf(waitlisted, 12), entry),
      ],
      [USER_SEARCH]: searchAnswer(...results),
    })
    const user = userEvent.setup()
    await openPage()
    await openTab(user, 'Roster')

    await search(user, hostPanel(), 'Use')

    const reasons = {
      'User 1': 'Spot not confirmed',
      'User 2': 'Hosts an overlapping game',
      'User 3': 'Inactive user',
      'User 6': 'Current host',
    }
    for (const [name, reason] of Object.entries(reasons)) {
      expect(result(hostPanel(), name)).toHaveTextContent(reason)
      expect(result(hostPanel(), name)).toBeDisabled()
    }
    expect(result(hostPanel(), 'User 5')).toBeEnabled()
  })

  // The game's own state decides every result.
  it.each([
    ['full', officialGame(THREE_A_SIDE), 'game_full', 'game_full', 'Game is full'],
    ['started', officialGame({ startsAt: Date.now() - 10 * 60 * 1000 }), 'game_started', 'game_started', 'Game already started'],
    ['cancelled', historicalGame('cancelled'), 'game_not_addable', 'game_not_changeable', 'Game cannot change host'],
  ])('F30-9: on a %s game, no user can become host and the host search says why', async (
    state, game, addReason, hostReason, hostLabel,
  ) => {
    fakeApi({
      [GAME]: gameAnswer(game),
      // Six other players fill the full game; staff cancelling a game cancels them all.
      [PARTICIPANTS]: sixPlayers(11).map((row) => (
        state === 'cancelled' ? departed(row, 'game_cancelled', game.cancelled_at) : row)),
      [USER_SEARCH]: searchAnswer(searchResult(5, {
        eligibility: { can_add: false, reason: addReason },
        hostEligibility: { can_assign: false, reason: hostReason },
      })),
    })
    const user = userEvent.setup()
    await openPage()
    await openTab(user, 'Roster')

    await search(user, hostPanel(), 'Use')

    expect(result(hostPanel(), 'User 5')).toHaveTextContent(hostLabel)
    expect(result(hostPanel(), 'User 5')).toBeDisabled()
  })

  it('F30-16: removing the host needs a reason with text', async () => {
    const host = staffAdded(5)
    fakeApi({
      [GAME]: gameAnswer(officialGame({ host_user_id: host.user_id })),
      [PARTICIPANTS]: [host],
    })
    const user = userEvent.setup()
    const { confirm, reason } = await openHostRemoval(user)

    expect(confirm).toBeDisabled()
    await user.type(reason, '   ')
    expect(confirm).toBeDisabled()
    await user.clear(reason)
    await user.type(reason, 'Host asked to step down')
    expect(confirm).toBeEnabled()
  })

  it('F30-16: the host removal reason stops at 1,000 characters', async () => {
    const host = staffAdded(5)
    fakeApi({
      [GAME]: gameAnswer(officialGame({ host_user_id: host.user_id })),
      [PARTICIPANTS]: [host],
    })
    const user = userEvent.setup()
    const { reason } = await openHostRemoval(user)

    await user.click(reason)
    await user.paste('x'.repeat(1001))
    expect(reason).toHaveValue('x'.repeat(1000))
  })

  it('F30-16: removing the host sends the reason, and the host stays on the roster', async () => {
    const host = staffAdded(5)
    let game = officialGame({ host_user_id: host.user_id })
    fakeApi({
      [GAME]: () => gameAnswer(game),
      [PARTICIPANTS]: [host],
      [REMOVE_HOST]: () => {
        game = { ...game, host_user_id: null, updated_at: storedTime(Date.now()) }
        return gameAnswer(game)
      },
    })
    const user = userEvent.setup()
    const { confirm, reason } = await openHostRemoval(user)

    await user.type(reason, 'Host asked to step down')
    await user.click(confirm)

    expect((await screen.findByRole('status')).textContent).toBe('Host removed.')
    expect(requestsTo(REMOVE_HOST).map((sent) => sent.body)).toEqual([{ reason: 'Host asked to step down' }])
    expect(within(hostPanel()).getByText('No host assigned')).toBeInTheDocument()
    expect(activeNames()).toEqual(['Player 5'])
  })

  it.each([
    ['F30-15: when a host change is rejected because the game started, the page shows the error', ASSIGN_AFTER_START],
    ['F30-13: when the person already hosts an overlapping game, the page shows the reason', HOST_OVERLAP],
  ])('%s', async (_name, message) => {
    // The first game starts just before the host request arrives.
    vi.useFakeTimers({ toFake: ['Date'] })
    const startsNow = message === ASSIGN_AFTER_START
    const startsAt = Date.now() + 60_000
    fakeApi({
      [GAME]: gameAnswer(officialGame(startsNow ? { startsAt } : {})),
      [PARTICIPANTS]: [player(1)],
      [USER_SEARCH]: searchAnswer(searchResult(5)),
      [ASSIGN_HOST]: () => {
        if (startsNow) vi.setSystemTime(startsAt)
        return apiError(409, message)
      },
    })
    const user = userEvent.setup()
    await openPage()
    await openTab(user, 'Roster')

    await search(user, hostPanel(), 'Use')
    await user.click(result(hostPanel(), 'User 5'))
    await user.click(within(hostPanel()).getByRole('button', { name: 'Assign host' }))
    await user.click(within(screen.getByRole('dialog')).getByRole('button', { name: 'Assign host' }))

    expect(await screen.findByText(message)).toBeInTheDocument()
    expect(within(hostPanel()).getByText('No host assigned')).toBeInTheDocument()
  })

  it('F30-17: a suspended host is marked Suspended in the Host panel', async () => {
    const host = staffAdded(5)
    fakeApi({
      // State set by hand: no app workflow reaches it yet
      [GAME]: gameAnswer(officialGame({ host_user_id: host.user_id }), 'suspended'),
      [PARTICIPANTS]: [host],
    })
    const user = userEvent.setup()
    await openPage()

    await openTab(user, 'Roster')

    expect(within(hostPanel()).getByText('Player 5', { selector: 'strong' })).toBeInTheDocument()
    expect(within(hostPanel()).getByText('Suspended')).toBeInTheDocument()
  })
})
