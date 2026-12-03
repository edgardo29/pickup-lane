import { screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import {
  CREATE, SEARCH, VENUE_PHOTOS, VENUE_UNAVAILABLE, chicagoInstant, createdGame, enterNewVenue, fakeApi,
  fillGameStep, nextButton, renderPage, requestsTo, savedVenue, sentGame, signIn,
  venueUnavailableError,
} from './createOfficialGameTestKit.jsx'

vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
  ...(await importOriginal()), apiRequest: vi.fn(),
}))
vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))

beforeEach(() => signIn())

async function continueToReview(user) {
  await user.click(nextButton())
  await user.click(nextButton())
  await screen.findByRole('heading', { name: 'Review your game' })
}

describe('Create Official Game creating', () => {
  it('F29-1: completing all steps with a new venue and no photos creates the game with the entered values and opens Official Games', async () => {
    fakeApi({ [CREATE]: ({ body }) => createdGame(body) })
    const user = userEvent.setup()
    renderPage()

    const game = await fillGameStep(user)
    await user.click(nextButton())
    await enterNewVenue(user)
    await user.type(screen.getByRole('textbox', { name: /^Parking note/ }), 'Park on Ogden Avenue.')
    await user.click(nextButton())
    await user.selectOptions(screen.getByRole('combobox', { name: 'Max guests per booking' }), '1')
    await user.click(screen.getByRole('checkbox', { name: /Waitlist/ }))
    await user.click(nextButton())
    await user.click(screen.getByRole('button', { name: /Create Official Game/ }))

    expect(await screen.findByRole('heading', { name: 'Official Games' })).toBeInTheDocument()
    expect(sentGame()).toEqual({
      starts_at: chicagoInstant(game.date, '19:00'),
      ends_at: chicagoInstant(game.date, '20:30'),
      timezone: 'America/Chicago',
      format_label: '7v7',
      game_player_group: 'coed',
      skill_level: 'intermediate',
      environment_type: 'outdoor',
      total_spots: 16,
      price_per_player_cents: 1500,
      allow_guests: true,
      max_guests_per_booking: 1,
      waitlist_enabled: false,
      is_chat_enabled: true,
      game_notes: null,
      parking_notes: 'Park on Ogden Avenue.',
      venue: {
        name: 'Union Park',
        address_line_1: '1501 W Randolph St',
        city: 'Chicago',
        state: 'IL',
        postal_code: '60607',
        country_code: 'US',
        neighborhood: 'West Loop',
      },
    })
  })

  it('F29-1: the creation sends no title, host, roster, game type, payment type, or policy', async () => {
    fakeApi({ [CREATE]: ({ body }) => createdGame(body) })
    const user = userEvent.setup()
    renderPage()

    await fillGameStep(user)
    await user.click(nextButton())
    await enterNewVenue(user)
    await continueToReview(user)
    await user.click(screen.getByRole('button', { name: /Create Official Game/ }))
    await screen.findByRole('heading', { name: 'Official Games' })

    const sentSettings = Object.keys(sentGame())
    for (const setting of [
      'title', 'host_user_id', 'participants', 'game_type', 'payment_collection_type',
      'policy_mode',
    ]) {
      expect(sentSettings).not.toContain(setting)
    }
  })

  it('F29-6: selecting a saved venue shows its saved location and creates the game with that venue', async () => {
    const venue = savedVenue(1, { name: 'Union Park', neighborhood: 'West Loop' })
    fakeApi({
      [SEARCH]: { venues: [venue] },
      [VENUE_PHOTOS]: [],
      [CREATE]: ({ body }) => createdGame(body, { venue }),
    })
    const user = userEvent.setup()
    renderPage()

    await fillGameStep(user)
    await user.click(nextButton())
    await user.type(screen.getByRole('searchbox', { name: 'Search saved venues' }), 'union')
    const results = await screen.findByRole('list', { name: 'Matching saved venues' })
    await user.click(within(results).getByRole('button', { name: /Union Park/ }))

    const selected = screen.getByRole('group', { name: 'Selected venue' })
    expect(selected).toHaveTextContent('Union Park')
    expect(selected).toHaveTextContent('101 W Randolph St, Chicago, IL 60607')
    expect(selected).toHaveTextContent('West Loop')

    await continueToReview(user)
    await user.click(screen.getByRole('button', { name: /Create Official Game/ }))

    expect(await screen.findByRole('heading', { name: 'Official Games' })).toBeInTheDocument()
    const sent = sentGame()
    expect(sent.venue_id).toBe(venue.id)
    expect(sent).not.toHaveProperty('venue')
  })

  it('F29-18: when the backend rejects a selected venue that is no longer in use, the page shows the error and no game is created', async () => {
    const venue = savedVenue(1, { name: 'Union Park' })
    fakeApi({
      [SEARCH]: { venues: [venue] },
      [VENUE_PHOTOS]: [],
      [CREATE]: venueUnavailableError(),
    })
    const user = userEvent.setup()
    renderPage()

    await fillGameStep(user)
    await user.click(nextButton())
    await user.type(screen.getByRole('searchbox', { name: 'Search saved venues' }), 'union')
    await user.click(await screen.findByRole('button', { name: /Union Park/ }))
    await continueToReview(user)
    await user.click(screen.getByRole('button', { name: /Create Official Game/ }))

    expect(await screen.findByRole('alert')).toHaveTextContent(VENUE_UNAVAILABLE)
    expect(screen.queryByRole('heading', { name: 'Official Games' })).not.toBeInTheDocument()
    expect(screen.getByRole('button', { name: /Create Official Game/ })).toBeEnabled()
    expect(requestsTo(CREATE)).toHaveLength(1)
  })
})
