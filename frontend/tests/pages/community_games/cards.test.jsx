import { screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import {
  cards, chicagoTime, dateHeading, daysFromToday, fakeApi, firstBatchPage, flagged,
  gameCard, headings, hidden, host, id, issueLabels, listPage, paidGameCard, paused,
  paymentTextHidden, renderPage, requests, roster, signIn, timeRange,
} from './communityGamesTestKit.jsx'

vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
  ...(await importOriginal()), apiRequest: vi.fn(),
}))
vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))

beforeEach(() => signIn())

// The overall count and each date's game count, in page order.
function gameCounts() {
  return screen.queryAllByText(/^(Showing \d+ of )?\d+ games?$/).map((count) => count.textContent)
}

describe('Community Games cards', () => {
  it('F32-1: opening the page shows Active games grouped by game date, with each date\'s game count, in the order received', async () => {
    const firstDay = daysFromToday(7)
    const laterDay = daysFromToday(9)
    fakeApi(listPage([
      // 10 AM in Chicago is the same day in UTC.
      gameCard(1, {
        date: firstDay,
        starts_at: chicagoTime(firstDay, '10:00'),
        ends_at: chicagoTime(firstDay, '12:00'),
      }),
      // 8:30 PM in Chicago is already the next day in UTC.
      gameCard(2, {
        date: firstDay,
        starts_at: chicagoTime(firstDay, '20:30'),
        ends_at: chicagoTime(firstDay, '22:30'),
      }),
      gameCard(3, { date: laterDay }),
    ]))

    renderPage()

    await waitFor(() => expect(cards()).toHaveLength(3))
    expect(requests()).toEqual([{ view: 'active' }])
    expect(screen.getByRole('tab', { name: 'Active' })).toHaveAttribute('aria-selected', 'true')
    expect(headings()).toEqual([
      dateHeading(firstDay), 'Park 1 7v7', 'Park 2 7v7',
      dateHeading(laterDay), 'Park 3 7v7',
    ])
    expect(gameCounts()).toEqual(['3 games', '2 games', '1 game'])
  })

  it('a card shows the title, venue name, city and state, time range, host name, confirmed out of total spots, and price', async () => {
    const card = paidGameCard(1, {
      title: 'Harrison Park 7v7',
      venue_name: 'Harrison Park',
      city: 'Evanston',
      state: 'IL',
      host: host(1, { display_name: 'Marisol Quintero' }),
      // Six confirmed spots; one player joined and left.
      participant_summary: roster({ confirmed: 6, guests: 2, left: 1 }),
      price_per_player_cents: 1250,
    })
    fakeApi(listPage([card]))

    renderPage()

    const [link] = await waitFor(() => {
      expect(cards()).toHaveLength(1)
      return cards()
    })
    expect(within(link).getByRole('heading', { name: 'Harrison Park 7v7' })).toBeInTheDocument()
    expect(within(link).getByText('Harrison Park')).toBeInTheDocument()
    expect(within(link).getByText('Evanston, IL')).toBeInTheDocument()
    expect(within(link).getByText(timeRange(card))).toBeInTheDocument()
    expect(within(link).getByText('Host: Marisol Quintero')).toBeInTheDocument()
    // Exactly six: "16/14 spots" must not pass.
    expect(link).toHaveTextContent(/(?<!\d)6\/14 spots/)
    expect(within(link).getByText('$12.50')).toBeInTheDocument()
  })

  it('F32-6: a hidden game with an open review flag shows Hidden and Review required', async () => {
    fakeApi(listPage([flagged(hidden(gameCard(1)))]))

    renderPage()

    await waitFor(() => expect(cards()).toHaveLength(1))
    expect(issueLabels(cards()[0])).toEqual(['Hidden', 'Review required'])
  })

  it('a paused game whose payment text is hidden shows Joining paused and Payment text hidden', async () => {
    fakeApi(listPage([paymentTextHidden(paused(paidGameCard(1)))]))

    renderPage()

    await waitFor(() => expect(cards()).toHaveLength(1))
    expect(issueLabels(cards()[0])).toEqual(['Joining paused', 'Payment text hidden'])
  })

  it('a card shows no more than two issue labels', async () => {
    fakeApi(listPage([paymentTextHidden(flagged(paused(hidden(paidGameCard(1)))))]))

    renderPage()

    await waitFor(() => expect(cards()).toHaveLength(1))
    expect(issueLabels(cards()[0])).toEqual(['Hidden', 'Joining paused'])
  })

  it('a game in a normal state, including one whose review flag was resolved, shows no issue labels', async () => {
    fakeApi(listPage([paidGameCard(1), flagged(gameCard(2), 'resolved')]))

    renderPage()

    await waitFor(() => expect(cards()).toHaveLength(2))
    expect(issueLabels(cards()[0])).toEqual([])
    expect(issueLabels(cards()[1])).toEqual([])
    expect(screen.queryByText(/Review required|Hidden|Joining paused|Payment text hidden|Eligible|Published/))
      .not.toBeInTheDocument()
  })

  it('the overall count reads "Showing 24 of 60 games"', async () => {
    fakeApi(firstBatchPage(
      Array.from({ length: 24 }, (_, index) => gameCard(index + 1)),
      { total: 60 },
    ))

    renderPage()

    await waitFor(() => expect(cards()).toHaveLength(24))
    expect(screen.getByText('Showing 24 of 60 games')).toBeInTheDocument()
  })

  it('F32-8: selecting a card opens Community Game Detail for that game', async () => {
    const user = userEvent.setup()
    fakeApi(listPage([gameCard(1), gameCard(2)]))
    const { router } = renderPage()
    await waitFor(() => expect(cards()).toHaveLength(2))

    await user.click(screen.getByRole('link', { name: 'Open Park 2 7v7' }))

    expect(await screen.findByRole('heading', {
      level: 1, name: `Community Game Detail /admin/community-games/${id(2)}`,
    })).toBeInTheDocument()
    expect(router.state.location.pathname).toBe(`/admin/community-games/${id(2)}`)
  })
})
