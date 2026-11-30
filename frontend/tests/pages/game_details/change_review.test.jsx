import { screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { apiRequest } from '../../../src/lib/apiClient.js'
import {
  BOOKING_ID,
  fakePageApi,
  GAME_ID,
  officialGame,
  renderGame,
  requested,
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

const BOOKED = officialGame({ roster_counts: { occupied_spots: 1, spots_remaining: 13, waitlist_count: 0 } })
const CHANGED = {
  changes: [
    { field: 'skill_level', before: 'intermediate', after: 'advanced', changed_at: '2026-06-02T18:00:00Z' },
    // 7 PM and 8 PM in Chicago, the game's time zone.
    { field: 'starts_at', before: '2030-06-16T00:00:00Z', after: '2030-06-16T01:00:00Z', changed_at: '2026-06-02T18:00:00Z' },
  ],
  active_request: null,
  can_request_removal: true,
}
const REQUEST = {
  id: '00000000-0000-4000-8000-000000000060',
  booking_id: BOOKING_ID,
  relief_choice: 'game_credit',
  request_status: 'pending',
  submitted_at: '2026-06-03T18:00:00Z',
}

function fakeChangedGame(extra = {}) {
  fakePageApi(BOOKED, {
    'GET /games/{game_id}/participants': [rosterRow()],
    'GET /games/{game_id}/change-review': CHANGED,
    'POST /games/{game_id}/change-removal-requests': REQUEST,
    ...extra,
  })
}

async function changeCard() {
  await screen.findByRole('heading', { name: 'Evening Pickup' })
  return screen.findByRole('region', { name: 'Game details changed' })
}

async function requestToLeave(user, choice) {
  const card = await changeCard()
  await user.click(within(card).getByLabelText(choice))
  await user.click(within(card).getByRole('button', { name: 'Request to leave' }))
  return card
}

describe('Game Details: changed official games', () => {
  it('F16-21: a booked player sees the changed details', async () => {
    fakeChangedGame()
    renderGame()

    const card = await changeCard()
    expect(within(card).getByText('intermediate → advanced')).toBeInTheDocument()
    expect(within(card).getByText(/7:00 PM → .*8:00 PM/)).toBeInTheDocument()
  })

  it('F16-21: the player chooses a refund or game credit and submits a removal request', async () => {
    const user = userEvent.setup()
    fakeChangedGame()
    renderGame()

    await requestToLeave(user, 'Game credit')

    expect(apiRequest).toHaveBeenCalledWith(`/games/${GAME_ID}/change-removal-requests`, expect.objectContaining({
      method: 'POST', body: JSON.stringify({ relief_choice: 'game_credit' }),
    }))
  })

  it('F16-21: the booking stays confirmed after the request', async () => {
    const user = userEvent.setup()
    fakeChangedGame()
    renderGame()

    const card = await requestToLeave(user, 'Game credit')

    expect(await within(card).findByRole('status')).toHaveTextContent(
      'Your request to leave is waiting for staff. Your booking stays confirmed until staff process it.',
    )
    expect(screen.getAllByLabelText('Joined status').length).toBeGreaterThan(0)
  })

  it('F16-21: a visitor without a confirmed booking is not checked for changes', async () => {
    fakePageApi(officialGame(), { 'GET /games/{game_id}/participants': [] })
    renderGame()

    await screen.findByRole('heading', { name: 'Evening Pickup' })
    expect(requested(`/games/${GAME_ID}/change-review`)).toBe(false)
    expect(screen.queryAllByRole('region', { name: 'Game details changed' })).toHaveLength(0)
  })
})
