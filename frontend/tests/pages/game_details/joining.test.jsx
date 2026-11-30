import { screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import {
  communityGame,
  fakePageApi,
  GAME_ID,
  officialGame,
  renderGame,
  signedInAs,
  signedOut,
  startedAgo,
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
  signedOut()
})

const FULL = { occupied_spots: 14, spots_remaining: 0, waitlist_count: 0 }

describe('Game Details: joining', () => {
  it('F16-4: Join sends a signed-out visitor to account creation with the game return path', async () => {
    const user = userEvent.setup()
    fakePageApi(officialGame())
    const router = renderGame()

    await screen.findByRole('heading', { name: 'Evening Pickup' })
    await user.click(screen.getAllByRole('button', { name: 'Join Game' })[0])

    expect(await screen.findByRole('heading', { name: 'Create Account' })).toBeInTheDocument()
    expect(router.state.location.state).toEqual({ from: `/games/${GAME_ID}` })
  })

  it('F16-4: Join sends an incomplete account to Finish Profile', async () => {
    const user = userEvent.setup()
    signedInAs({ date_of_birth: null })
    fakePageApi(officialGame())
    const router = renderGame()

    await screen.findByRole('heading', { name: 'Evening Pickup' })
    await user.click(screen.getAllByRole('button', { name: 'Join Game' })[0])

    expect(await screen.findByRole('heading', { name: 'Finish Profile' })).toBeInTheDocument()
    expect(router.state.location.state).toEqual({ from: `/games/${GAME_ID}` })
  })

  it('F16-4: Join opens checkout for a complete account', async () => {
    const user = userEvent.setup()
    signedInAs()
    fakePageApi(officialGame())
    const router = renderGame()

    await screen.findByRole('heading', { name: 'Evening Pickup' })
    await user.click(screen.getAllByRole('button', { name: 'Join Game' })[0])

    expect(await screen.findByRole('heading', { name: 'Game Checkout' })).toBeInTheDocument()
    expect(router.state.location.pathname).toBe(`/games/${GAME_ID}/checkout`)
  })

  it('F16-5: a full game with the waitlist enabled offers Join Waitlist', async () => {
    fakePageApi(officialGame({ waitlist_enabled: true, roster_counts: FULL }))
    renderGame()

    await screen.findByRole('heading', { name: 'Evening Pickup' })
    expect(screen.getAllByRole('button', { name: 'Join Waitlist' })[0]).toBeEnabled()
  })

  it('F16-5: a full game with the waitlist disabled offers no new party', async () => {
    fakePageApi(officialGame({ waitlist_enabled: false, roster_counts: FULL }))
    renderGame()

    await screen.findByRole('heading', { name: 'Evening Pickup' })
    expect(screen.queryAllByRole('button', { name: /^Join/ })).toHaveLength(0)
    expect(screen.getAllByRole('button', { name: 'Game Full' })[0]).toBeDisabled()
  })

  it('F16-14: after the five-minute cutoff, a nonparticipant sees Join Closed', async () => {
    fakePageApi(officialGame({ startsAt: startedAgo(5) }))
    renderGame()

    await screen.findByRole('heading', { name: 'Evening Pickup' })
    expect(screen.getAllByRole('button', { name: 'Join Closed' })[0]).toBeDisabled()
    expect(screen.queryAllByRole('button', { name: 'Join Game' })).toHaveLength(0)
  })

  it('F16-20: a suspended nonparticipant cannot start a join', async () => {
    signedInAs({ account_status: 'suspended' })
    fakePageApi(communityGame())
    renderGame()

    await screen.findByRole('heading', { name: 'Central Field 7v7' })
    expect(screen.getAllByRole('button', { name: 'Joining Unavailable' })[0]).toBeDisabled()
    expect(screen.queryAllByRole('button', { name: 'Join Game' })).toHaveLength(0)
  })

  it('F16-24: a paused community game shows Joining Temporarily Paused', async () => {
    fakePageApi(communityGame({ join_enforcement_status: 'paused' }))
    renderGame()

    expect(await screen.findByRole('status')).toHaveTextContent(
      'Joining Temporarily Paused. Existing participants can view their booking and leave.',
    )
  })

  it('F16-24: Join is unavailable while paused', async () => {
    fakePageApi(communityGame({ join_enforcement_status: 'paused' }))
    renderGame()

    await screen.findByRole('heading', { name: 'Central Field 7v7' })
    expect(screen.queryAllByRole('button', { name: 'Join Game' })).toHaveLength(0)
    expect(screen.getAllByLabelText('Joining Temporarily Paused status').length).toBeGreaterThan(0)
  })

  it('F16-25: Join returns after the pause is lifted', async () => {
    fakePageApi(communityGame({ join_enforcement_status: 'open' }))
    renderGame()

    await screen.findByRole('heading', { name: 'Central Field 7v7' })
    expect(screen.getAllByRole('button', { name: 'Join Game' })[0]).toBeEnabled()
    expect(screen.queryByText(/Joining Temporarily Paused/)).not.toBeInTheDocument()
  })
})
