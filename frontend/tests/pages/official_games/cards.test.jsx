import { fireEvent, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import {
  UNEXPECTED, activeIssues, cards, chicagoTime, dateHeading, daysFromToday, fakeApi,
  gameCard, headings, id, listPage, renderPage, requests, signIn, timeRange, unexpectedError,
  venuePhotoUrl,
} from './officialGamesTestKit.jsx'

vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
  ...(await importOriginal()), apiRequest: vi.fn(),
}))
vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))

beforeEach(() => signIn())

function price(cents) {
  return new Intl.NumberFormat(undefined, {
    style: 'currency', currency: 'USD', minimumFractionDigits: 0, maximumFractionDigits: 0,
  }).format(cents / 100)
}

// The card's venue photo: decorative, so it has no name of its own.
function photo(card) {
  return within(card).queryByRole('presentation')
}

describe('Official Games cards', () => {
  it('F28-1: opening the page shows active official games grouped by local game date, in the order received', async () => {
    const firstDay = daysFromToday(7)
    const laterDay = daysFromToday(9)
    fakeApi(listPage([
      gameCard(1, { date: firstDay }),
      // 8:30 PM in Chicago is already the next day in UTC.
      gameCard(2, {
        date: firstDay,
        starts_at: chicagoTime(firstDay, '20:30'),
        ends_at: chicagoTime(firstDay, '21:30'),
      }),
      gameCard(3, { date: laterDay }),
    ]))

    renderPage()

    await waitFor(() => expect(cards()).toHaveLength(3))
    expect(requests()).toEqual([{ view: 'active' }])
    expect(screen.getByRole('tab', { name: 'Active' })).toHaveAttribute('aria-selected', 'true')
    expect(headings()).toEqual([
      dateHeading(firstDay), 'Field 1', 'Field 2',
      dateHeading(laterDay), 'Field 3',
    ])
  })

  it('F28-5: an active game without a host shows Missing host', async () => {
    fakeApi(listPage([
      gameCard(1, {
        host_user_id: null,
        primary_venue_image_url: null,
        issues: activeIssues({ hasHost: false, hasPhoto: false }),
      }),
      gameCard(2),
    ]))

    renderPage()

    await waitFor(() => expect(cards()).toHaveLength(2))
    const [withoutHost, withHost] = cards()
    // The label is part of the card's name, so screen readers announce it too.
    expect(withoutHost).toHaveAccessibleName(/Missing host/)
    expect(withHost).not.toHaveTextContent('Missing host')
  })

  // A completed game has already been played, so it started in the past. A
  // staff cancellation cancels every player, so a cancelled game has no booked
  // spots.
  it.each([
    ['completed', { date: daysFromToday(-7) }],
    ['cancelled', { booked_spots: 0 }],
  ])(
    'F28-12: a %s game without a host shows no Missing host label',
    async (view, values) => {
      const user = userEvent.setup()
      fakeApi((query) => (query.view === view
        ? listPage([gameCard(1, { host_user_id: null, primary_venue_image_url: null, ...values })])
        : listPage([gameCard(2)])))
      renderPage()
      await waitFor(() => expect(cards()).toHaveLength(1))

      await user.click(screen.getByRole('tab', { name: view[0].toUpperCase() + view.slice(1) }))

      await waitFor(() => expect(headings()).toContain('Field 1'))
      expect(cards()[0]).not.toHaveTextContent('Missing host')
    },
  )

  it('a card shows the venue photo, title, location, time range, format details, booked out of total spots, and price', async () => {
    const game = gameCard(1, {
      booked_spots: 6,
      total_spots: 14,
      price_per_player_cents: 1000,
      game_player_group: 'coed',
      environment_type: 'outdoor',
    })
    fakeApi(listPage([game]))

    renderPage()

    await waitFor(() => expect(cards()).toHaveLength(1))
    const [card] = cards()
    expect(photo(card)).toHaveAttribute('src', venuePhotoUrl(1))
    expect(within(card).getByRole('heading', { name: 'Field 1' })).toBeInTheDocument()
    expect(card).toHaveTextContent('Chicago, IL')
    expect(card).toHaveTextContent(timeRange(game))
    expect(card).toHaveTextContent('Coed · 7v7 · Outdoor')
    expect(card).toHaveTextContent('6/14 spots')
    expect(card).toHaveTextContent(price(1000))
  })

  it('a card without a venue photo shows the placeholder', async () => {
    fakeApi(listPage([gameCard(1, {
      primary_venue_image_url: null,
      issues: activeIssues({ hasHost: true, hasPhoto: false }),
    })]))

    renderPage()

    await waitFor(() => expect(cards()).toHaveLength(1))
    const [card] = cards()
    // The placeholder is decorative; no photo is shown in its place.
    expect(photo(card)).not.toBeInTheDocument()
    expect(within(card).getByRole('heading', { name: 'Field 1' })).toBeInTheDocument()
  })

  it('F28-11: a venue photo that cannot be loaded is replaced by the placeholder, and the photo is not reported as missing', async () => {
    fakeApi(listPage([gameCard(1)]))
    renderPage()
    await waitFor(() => expect(cards()).toHaveLength(1))
    const [card] = cards()

    fireEvent.error(photo(card))

    expect(photo(card)).not.toBeInTheDocument()
    expect(within(card).getByRole('heading', { name: 'Field 1' })).toBeInTheDocument()
    expect(screen.queryByText(/missing photo/i)).not.toBeInTheDocument()
    expect(card).not.toHaveTextContent(/missing/i)
  })

  it('F28-7: selecting a card opens Official Game Manage for that game', async () => {
    const user = userEvent.setup()
    fakeApi(listPage([gameCard(1), gameCard(2)]))
    renderPage()
    await waitFor(() => expect(cards()).toHaveLength(2))

    await user.click(cards()[1])

    expect(screen.getByRole('heading', { name: `Official Game Manage /admin/official-games/${id(2)}` }))
      .toBeInTheDocument()
  })

  it('F28-13: a failed first load shows an error', async () => {
    fakeApi(unexpectedError())

    renderPage()

    expect(await screen.findByText(UNEXPECTED)).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Retry' })).toBeInTheDocument()
    expect(cards()).toEqual([])
  })

  it('cards offer no create, edit, or cancel controls', async () => {
    fakeApi(listPage([gameCard(1), gameCard(2)]))

    renderPage()

    await waitFor(() => expect(cards()).toHaveLength(2))
    for (const name of [/create/i, /edit/i, /cancel/i, /new game/i]) {
      expect(screen.queryAllByRole('button', { name })).toEqual([])
      expect(screen.queryAllByRole('link', { name })).toEqual([])
    }
    // Each card opens only its game's management page.
    expect(cards().map((card) => card.getAttribute('href'))).toEqual([
      `/admin/official-games/${id(1)}`,
      `/admin/official-games/${id(2)}`,
    ])
  })
})
