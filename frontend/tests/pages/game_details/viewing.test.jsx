import { screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import {
  communityDetails,
  communityGame,
  fakePageApi,
  GAME_ID,
  gameImage,
  hostRow,
  officialGame,
  renderGame,
  requested,
  rosterRow,
  serverError,
  signedInAs,
  signedOut,
  UNEXPECTED_ERROR,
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

const PAYMENT_NOTICE = /Payment happens outside Pickup Lane, directly with the organizer/

describe('Game Details: reading a game', () => {
  it('F16-1: a visible official game shows its facts, gallery, venue, price, terms, and join action without sign-in', async () => {
    fakePageApi(officialGame(), { 'GET /game-images': [gameImage()] })
    renderGame()

    expect(await screen.findByRole('heading', { name: 'Evening Pickup' })).toBeInTheDocument()
    expect(screen.getByText('Official Game')).toBeInTheDocument()
    const photos = screen.getByRole('region', { name: 'Game photos' })
    expect(photos.querySelector('img')).toHaveAttribute('src', gameImage().image_url)
    expect(within(screen.getAllByRole('region', { name: 'Game facts' })[0]).getByText('7v7')).toBeInTheDocument()
    expect(screen.getAllByText('$10').length).toBeGreaterThan(0)
    expect(screen.getByRole('heading', { name: 'Central Field', level: 3 })).toBeInTheDocument()
    expect(screen.getByRole('heading', { name: 'Game Terms' })).toBeInTheDocument()
    expect(screen.getAllByRole('button', { name: 'Join Game' })[0]).toBeEnabled()
  })

  it('F16-1: a visible community game shows its facts, fallback image, venue, price, terms, and join action without sign-in', async () => {
    fakePageApi(communityGame())
    renderGame()

    expect(await screen.findByRole('heading', { name: 'Central Field 7v7' })).toBeInTheDocument()
    expect(screen.getByText('Community Game')).toBeInTheDocument()
    const photos = screen.getByRole('region', { name: 'Game photos' })
    expect(photos.querySelector('img')?.getAttribute('src')).toMatch(/default-venue-wide/)
    expect(within(screen.getAllByRole('region', { name: 'Game facts' })[0]).getByText('7v7')).toBeInTheDocument()
    expect(screen.getAllByText('$10').length).toBeGreaterThan(0)
    expect(screen.getByRole('heading', { name: 'Central Field', level: 3 })).toBeInTheDocument()
    expect(screen.getByRole('heading', { name: 'Game Terms' })).toBeInTheDocument()
    expect(screen.getAllByRole('button', { name: 'Join Game' })[0]).toBeEnabled()
  })

  it('F16-1: a signed-out visitor is prompted to create an account or sign in for the player list and chat', async () => {
    fakePageApi(communityGame())
    renderGame()

    const prompt = (await screen.findByText(/to view the player list and use game chat/)).closest('p')
    expect(within(prompt).getByRole('link', { name: 'Create an Account' })).toHaveAttribute('href', '/create-account')
    expect(within(prompt).getByRole('link', { name: 'Sign In' })).toHaveAttribute('href', '/sign-in')
  })

  it('F16-2: description, host rules, and parking note appear in their sections', async () => {
    fakePageApi(communityGame({
      description: 'Bring a light and a dark shirt.',
      custom_rules_text: 'No slide tackles.',
      parking_notes: 'Park in Lot B behind the field.',
    }))
    renderGame()

    const about = (await screen.findByRole('heading', { name: 'About This Game' })).closest('article')
    expect(within(about).getByText('Bring a light and a dark shirt.')).toBeInTheDocument()
    const rules = screen.getByRole('heading', { name: 'Host Rules' }).closest('article')
    expect(within(rules).getByText('No slide tackles.')).toBeInTheDocument()
    expect(screen.getByText('Park in Lot B behind the field.')).toBeInTheDocument()
  })

  it('F16-2: allowed community host payment methods appear', async () => {
    fakePageApi(communityGame())
    renderGame()

    const payment = (await screen.findByRole('heading', { name: 'Host Payment' })).closest('article')
    expect(within(payment).getByText('Venmo')).toBeInTheDocument()
    expect(within(payment).getByText('@test-host')).toBeInTheDocument()
  })

  it('F16-2: payment methods staff have hidden do not appear', async () => {
    fakePageApi(communityGame(), {
      // The server sends no methods once staff hide them.
      'GET /community-game-details': [communityDetails({
        payment_methods_snapshot: [], payment_text_moderation_status: 'hidden',
      })],
    })
    renderGame()

    await screen.findByRole('heading', { name: 'Central Field 7v7' })
    expect(screen.queryAllByRole('heading', { name: 'Host Payment' })).toHaveLength(0)
    expect(screen.queryByText('@test-host')).not.toBeInTheDocument()
  })

  it('F16-2: absent optional content leaves no empty sections', async () => {
    fakePageApi(communityGame({ price_per_player_cents: 0 }))
    renderGame()

    await screen.findByRole('heading', { name: 'Central Field 7v7' })
    expect(screen.queryAllByRole('heading', { name: 'About This Game' })).toHaveLength(0)
    expect(screen.queryAllByRole('heading', { name: 'Host Rules' })).toHaveLength(0)
    expect(screen.queryAllByRole('heading', { name: 'Host Payment' })).toHaveLength(0)
    expect(screen.queryByText('Parking')).not.toBeInTheDocument()
  })

  it('F16-3: a signed-in viewer opens the player list', async () => {
    const user = userEvent.setup()
    signedInAs()
    fakePageApi(communityGame(), {
      'GET /games/{game_id}/participants': [hostRow(), rosterRow({
        id: '00000000-0000-4000-8000-000000000040', user_id: '00000000-0000-4000-8000-000000000041',
        display_name_snapshot: 'Other Player',
      })],
      'GET /games/{game_id}': communityGame({
        roster_counts: { occupied_spots: 2, spots_remaining: 12, waitlist_count: 0 },
      }),
    })
    renderGame()

    await screen.findByRole('heading', { name: 'Central Field 7v7' })
    await user.click(screen.getByRole('button', { name: 'View player list' }))

    const list = screen.getByRole('dialog', { name: 'Players' })
    expect(within(list).getByText('Host Player')).toBeInTheDocument()
    expect(within(list).getByText('Other Player')).toBeInTheDocument()
  })

  it('F16-3: a signed-out visitor cannot open the player list or chat', async () => {
    fakePageApi(communityGame())
    renderGame()

    await screen.findByRole('heading', { name: 'Central Field 7v7' })
    expect(screen.getByRole('button', { name: 'View player list' })).toBeDisabled()
    expect(screen.getByRole('button', { name: 'Open chat' })).toBeDisabled()
    expect(requested(`/games/${GAME_ID}/participants`)).toBe(false)
  })

  it('F16-12: a missing or inaccessible game shows Game Not Found with a link to Browse Games', async () => {
    fakePageApi(serverError(404, 'Game not found.'))
    renderGame()

    expect(await screen.findByRole('heading', { name: 'Game Not Found' })).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Back to games' })).toHaveAttribute('href', '/games/browse')
  })

  it('F16-13: a hidden game the viewer may see opens with its details', async () => {
    signedInAs()
    fakePageApi(communityGame({ public_visibility_status: 'hidden' }), {
      'GET /games/{game_id}/participants': [hostRow(), rosterRow()],
    })
    renderGame()

    expect(await screen.findByRole('heading', { name: 'Central Field 7v7' })).toBeInTheDocument()
    expect(screen.getAllByLabelText('Joined status').length).toBeGreaterThan(0)
  })

  it('F16-16: a cancelled game shows Cancelled without joining or chat', async () => {
    signedInAs()
    fakePageApi(officialGame({ game_status: 'cancelled', cancelled_at: '2026-06-02T18:00:00Z' }), {
      'GET /games/{game_id}/participants': [rosterRow({
        participant_status: 'cancelled', cancellation_type: 'admin_cancelled',
        cancelled_at: '2026-06-02T18:00:00Z',
      })],
    })
    renderGame()

    await screen.findByRole('heading', { name: 'Evening Pickup' })
    expect(screen.getAllByLabelText('Cancelled status').length).toBeGreaterThan(0)
    expect(screen.queryAllByRole('button', { name: 'Join Game' })).toHaveLength(0)
    expect(screen.getByRole('button', { name: 'Open chat' })).toBeDisabled()
  })

  it('F16-17: a technical load failure shows a load error rather than Game Not Found', async () => {
    fakePageApi(UNEXPECTED_ERROR())
    renderGame()

    expect(await screen.findByRole('heading', { name: 'Could not load game' })).toBeInTheDocument()
    expect(screen.getByText('An unexpected error occurred.')).toBeInTheDocument()
    expect(screen.queryAllByRole('heading', { name: 'Game Not Found' })).toHaveLength(0)
  })

  it('F16-19: a signed-in user with an unverified email can read the game', async () => {
    signedInAs({}, { emailVerified: false })
    fakePageApi(communityGame())
    renderGame()

    expect(await screen.findByRole('heading', { name: 'Central Field 7v7' })).toBeInTheDocument()
    expect(screen.getByRole('heading', { name: 'Game Terms' })).toBeInTheDocument()
  })

  it("F16-23: a community game's organizer terms appear in its cancellation summary", async () => {
    fakePageApi(communityGame({ custom_cancellation_text: 'Tell the host 12 hours ahead for a refund.' }))
    renderGame()

    const rule = (await screen.findByRole('heading', { name: 'Canceling Your Spot' })).closest('article')
    expect(within(rule).getByText('Tell the host 12 hours ahead for a refund.')).toBeInTheDocument()
  })

  it('F16-23: without organizer terms, the summary points to the host payment note and promises no refund', async () => {
    fakePageApi(communityGame({ custom_cancellation_text: null }))
    renderGame()

    const rule = (await screen.findByRole('heading', { name: 'Canceling Your Spot' })).closest('article')
    expect(within(rule).getByText(/Review the host payment note before canceling/)).toBeInTheDocument()
    expect(within(rule).getByText(/Pickup Lane does not refund off-app payments/)).toBeInTheDocument()
    expect(screen.queryByText(/refund or game credit/)).not.toBeInTheDocument()
  })

  it('F16-27: a free community game states the payment responsibility before the join action', async () => {
    fakePageApi(communityGame({ price_per_player_cents: 0 }))
    renderGame()

    const notice = await screen.findByText(PAYMENT_NOTICE)
    expect(notice).toHaveTextContent(/remain between you and the original organizer; Pickup Lane does not process or guarantee refunds/)
    const join = screen.getAllByRole('button', { name: 'Join Game' })[0]
    expect(notice.compareDocumentPosition(join) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy()
  })

  it('F16-27: a paid community game states the payment responsibility before the join action', async () => {
    fakePageApi(communityGame({ price_per_player_cents: 1500 }))
    renderGame()

    const notice = await screen.findByText(PAYMENT_NOTICE)
    expect(notice).toHaveTextContent(/remain between you and the original organizer; Pickup Lane does not process or guarantee refunds/)
    const join = screen.getAllByRole('button', { name: 'Join Game' })[0]
    expect(notice.compareDocumentPosition(join) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy()
  })

  it('F16-28: a cancelled community game stays visible to a registered player without joining or chat', async () => {
    signedInAs()
    fakePageApi(communityGame({ game_status: 'cancelled', cancelled_at: '2026-06-02T18:00:00Z' }), {
      'GET /games/{game_id}/participants': [
        hostRow({ participant_status: 'cancelled', cancellation_type: 'admin_cancelled', cancelled_at: '2026-06-02T18:00:00Z' }),
        rosterRow({ participant_status: 'cancelled', cancellation_type: 'admin_cancelled', cancelled_at: '2026-06-02T18:00:00Z' }),
      ],
    })
    renderGame()

    expect(await screen.findByRole('heading', { name: 'Central Field 7v7' })).toBeInTheDocument()
    expect(screen.getAllByLabelText('Cancelled status').length).toBeGreaterThan(0)
    expect(screen.queryAllByRole('button', { name: 'Join Game' })).toHaveLength(0)
    expect(screen.getByRole('button', { name: 'Open chat' })).toBeDisabled()
  })
})
