import { screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import {
  enterNewVenue, fakeApi, fillGameStep, nextButton, renderPage, SEARCH, savedVenue, signIn,
  VENUE_PHOTOS,
} from './createOfficialGameTestKit.jsx'

vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
  ...(await importOriginal()), apiRequest: vi.fn(),
}))
vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))

beforeEach(() => signIn())

// A date as the preview and review write it.
function shownDate(date) {
  return new Intl.DateTimeFormat('en-US', {
    weekday: 'short', month: 'short', day: 'numeric', year: 'numeric',
  }).format(new Date(`${date}T12:00:00`))
}

async function enterGame(user) {
  renderPage()
  const game = await fillGameStep(user, { price: '18' })
  await user.click(nextButton())
  await enterNewVenue(user)
  await user.type(screen.getByRole('textbox', { name: /^Parking note/ }), 'Lot B on Ogden.')
  await user.click(nextButton())
  await user.selectOptions(screen.getByRole('combobox', { name: 'Max guests per booking' }), '1')
  await user.click(screen.getByRole('checkbox', { name: /Waitlist/ }))
  return game
}

describe('Create Official Game preview', () => {
  it('F29-4: the live preview reflects the entered schedule, location, price, and settings', async () => {
    fakeApi({})
    const user = userEvent.setup()
    const game = await enterGame(user)

    const preview = screen.getByRole('complementary', { name: 'Official game preview' })
    for (const shown of [
      'Union Park 7v7', shownDate(game.date), '7:00 PM - 8:30 PM', '7v7', 'Coed',
      'Intermediate', 'Outdoor', '16 spots', 'Union Park',
      '1501 W Randolph St, Chicago, IL 60607', '$18.00', 'Guests up to 1 · No waitlist · Chat',
      'Lot B on Ogden.',
    ]) {
      expect(preview).toHaveTextContent(shown)
    }
  })

  it('F29-4: the review step reflects the entered schedule, location, price, and settings', async () => {
    fakeApi({})
    const user = userEvent.setup()
    const game = await enterGame(user)

    await user.click(nextButton())

    const section = (title) => screen.getByRole('region', { name: title })
    expect(section('Game Setup')).toHaveTextContent(
      'Player groupCoedFormat7v7Skill levelIntermediateEnvironmentOutdoorTotal spots16 players',
    )
    expect(section('When')).toHaveTextContent(`Date${shownDate(game.date)}Time7:00 PM - 8:30 PM`)
    expect(section('Where')).toHaveTextContent(
      'VenueUnion ParkAddress1501 W Randolph St, Chicago, IL 60607NeighborhoodWest LoopParking noteLot B on Ogden.',
    )
    expect(section('Payment')).toHaveTextContent('Player price$18.00')
    expect(section('Booking Controls')).toHaveTextContent(
      'Guests1 guests maxWaitlistDisabledGame chatEnabledPhotosNone selected',
    )
  })

  it('F29-22: a saved venue name too long for the title is shortened in the preview so the format still fits', async () => {
    // The longest saved venue name leaves no room in the 150-character title
    // for the format.
    const longName = `Union Park ${'North Field Complex '.repeat(7)}`.slice(0, 150)
    fakeApi({ [SEARCH]: { venues: [savedVenue(1, { name: longName })] }, [VENUE_PHOTOS]: [] })
    const user = userEvent.setup()
    renderPage()
    await fillGameStep(user, { format: '11v11', totalSpots: '22' })
    await user.click(nextButton())

    await user.type(screen.getByRole('searchbox', { name: 'Search saved venues' }), 'union')
    await user.click(await screen.findByRole('button', { name: /Union Park/ }))

    const preview = screen.getByRole('complementary', { name: 'Official game preview' })
    expect(within(preview).getByText(`${longName.slice(0, 144).trimEnd()} 11v11`)).toBeInTheDocument()
  })
})
