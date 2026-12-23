import { screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import {
  ACTIVITY,
  GAME,
  GAME_ID,
  VENUE_IMAGES,
  activityAction,
  activityPage,
  fakeApi,
  gameAnswer,
  historicalGame,
  inTurn,
  openPage,
  openTab,
  requestsTo,
  signIn,
  venueImage,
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

function activityCards() {
  return within(screen.getByRole('region', { name: 'Official game activity' })).queryAllByRole('article')
}


describe('Photos tab', () => {
  it.each(['cancelled', 'completed', 'expired', 'removed'])(
    'F30-50: the %s game Photos tab shows saved venue photos', async (status) => {
      const primary = venueImage(1, { isPrimary: true })
      const gallery = venueImage(2)
      // Completed, expired, removed: State set by hand: no app workflow reaches it yet
      fakeApi({
        [GAME]: gameAnswer(historicalGame(status)),
        [VENUE_IMAGES]: [primary, gallery],
      })
      const user = userEvent.setup()
      await openPage()

      await openTab(user, 'Photos')

      const region = screen.getByRole('region', { name: 'Official game photos' })
      const [primaryCard, galleryCard] = within(region).getAllByRole('article')
      expect(within(primaryCard).getByRole('heading', { name: 'Primary' })).toBeInTheDocument()
      expect([...primaryCard.querySelectorAll('img')].map((image) => image.getAttribute('src')))
        .toEqual([primary.image_url])
      expect([...galleryCard.querySelectorAll('img')].map((image) => image.getAttribute('src')))
        .toEqual([gallery.image_url])
      expect(requestsTo(VENUE_IMAGES)).toHaveLength(1)
    },
  )

  it('F30-38: the Photos tab shows the primary photo and the gallery photos', async () => {
    const primary = venueImage(1, { isPrimary: true })
    const gallery = [venueImage(2), venueImage(3)]
    fakeApi({ [VENUE_IMAGES]: [primary, ...gallery] })
    const user = userEvent.setup()
    await openPage()

    await openTab(user, 'Photos')

    const region = screen.getByRole('region', { name: 'Official game photos' })
    const [primaryCard, galleryCard] = within(region).getAllByRole('article')
    expect(within(primaryCard).getByRole('heading', { name: 'Primary' })).toBeInTheDocument()
    expect([...primaryCard.querySelectorAll('img')].map((image) => image.getAttribute('src')))
      .toEqual([primary.image_url])
    expect([...galleryCard.querySelectorAll('img')].map((image) => image.getAttribute('src')))
      .toEqual(gallery.map((image) => image.image_url))
  })
})

describe('Activity tab', () => {
  it.each(['cancelled', 'completed', 'expired', 'removed'])(
    'F30-50: the %s game Activity tab shows saved actions', async (status) => {
      const action = activityAction(1, { action_label: 'Player added by admin', target_label: 'Player 1' })
      // Completed, expired, removed: State set by hand: no app workflow reaches it yet
      const game = historicalGame(status)
      const cancellation = activityAction(2, {
        action_label: 'Official game cancelled', created_at: game.cancelled_at,
      })
      fakeApi({
        [GAME]: gameAnswer(game),
        [ACTIVITY]: activityPage(status === 'cancelled' ? [cancellation, action] : [action]),
      })
      const user = userEvent.setup()
      await openPage()

      await openTab(user, 'Activity')

      expect(activityCards().map((shown) => shown.querySelector('strong').textContent)).toEqual([
        ...(status === 'cancelled' ? ['Official game cancelled'] : []),
        'Player added by admin',
      ])
      const card = activityCards().at(-1)
      expect(factValue(card, 'Target')).toBe('Player 1')
      expect(factValue(card, 'Changed by')).toBe('Staff Admin')
      expect(factValue(card, 'When')).toBe(when(action.created_at))
      expect(requestsTo(ACTIVITY)[0].query).toEqual({ target_game_id: GAME_ID })
    },
  )

  it('F30-39: the Activity tab shows each action with its target, admin, and time', async () => {
    const actions = [
      activityAction(2, { action_label: 'Player removed by admin', target_label: 'Player 4' }),
      activityAction(1),
    ]
    fakeApi({ [ACTIVITY]: activityPage(actions) })
    const user = userEvent.setup()
    await openPage()

    await openTab(user, 'Activity')

    expect(activityCards()).toHaveLength(2)
    const [first] = activityCards()
    expect(first).toHaveTextContent('Player removed by admin')
    expect(factValue(first, 'Target')).toBe('Player 4')
    expect(factValue(first, 'Changed by')).toBe('Staff Admin')
    expect(factValue(first, 'When')).toBe(when(actions[0].created_at))
    expect(requestsTo(ACTIVITY)[0].query).toEqual({ target_game_id: GAME_ID })
  })

  it('F30-39: older actions in the Activity tab can be loaded', async () => {
    // Staff created the game, then edited it 50 times.
    const edits = Array.from({ length: 50 }, (_, index) => (
      activityAction(51 - index, { action_label: 'Official game updated' })
    ))
    const created = activityAction(1, { action_label: 'Official game created' })
    fakeApi({
      [ACTIVITY]: inTurn(activityPage(edits, 'cursor-page-2'), activityPage([created])),
    })
    const user = userEvent.setup()
    await openPage()
    await openTab(user, 'Activity')
    expect(activityCards()).toHaveLength(50)
    expect(screen.queryByRole('button', { name: 'Load older activity' })).toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: 'Load older activity' }))

    await screen.findByText('Official game created')
    expect(activityCards().map((card) => [card.querySelector('strong').textContent, factValue(card, 'When')]))
      .toEqual([...edits, created].map((action) => [action.action_label, when(action.created_at)]))
    expect(requestsTo(ACTIVITY)[1].query).toEqual({ target_game_id: GAME_ID, cursor: 'cursor-page-2' })
    expect(screen.queryByRole('button', { name: 'Load older activity' })).not.toBeInTheDocument()
  })
})
