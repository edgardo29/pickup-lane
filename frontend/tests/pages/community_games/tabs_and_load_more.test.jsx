import { act, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import {
  UNEXPECTED, cards, cursorAfter, dateHeading, daysFromToday, deferred, endedGameCard, fakeApi,
  firstBatchPage, gameCard, headings, listPage, renderPage, requests, roster, signIn,
  unexpectedError,
} from './communityGamesTestKit.jsx'

vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
  ...(await importOriginal()), apiRequest: vi.fn(),
}))
vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))

beforeEach(() => signIn())

// `count` active cards, numbered from `first`, on `date`, each at 6 PM.
function batch(first, count = 24, date = daysFromToday(7)) {
  return Array.from({ length: count }, (_, index) => gameCard(first + index, { date }))
}

// The overall count and each date's game count, in page order.
function gameCounts() {
  return screen.queryAllByText(/^(Showing \d+ of )?\d+ games?$/).map((count) => count.textContent)
}

function cardTitles() {
  return headings().filter((text) => text.includes(' 7v7'))
}

// A full game: every spot taken.
function full(card) {
  return { ...card, participant_summary: roster({ confirmed: 14, guests: 3 }) }
}

describe('Community Games tabs and Load More', () => {
  it.each([
    ['Full', 'full', () => full(gameCard(90))],
    ['Completed', 'completed', () => endedGameCard(90, 'completed')],
    ['Cancelled', 'cancelled', () => endedGameCard(90, 'cancelled')],
    ['Expired', 'expired', () => endedGameCard(90, 'expired')],
    ['Removed', 'removed', () => endedGameCard(90, 'removed')],
  ])('F32-2, F32-3: choosing the %s tab reloads the list for that tab from the first batch', async (tabName, view, tabGame) => {
    const user = userEvent.setup()
    fakeApi((query) => {
      if (query.view === view) return listPage([tabGame()])
      if (query.cursor) return listPage([gameCard(25)], { total_count: 25 })
      return firstBatchPage(batch(1), { total: 25 })
    })
    renderPage()
    await waitFor(() => expect(cards()).toHaveLength(24))
    await user.click(screen.getByRole('button', { name: 'Load More' }))
    await waitFor(() => expect(cards()).toHaveLength(25))

    await user.click(screen.getByRole('tab', { name: tabName }))

    await waitFor(() => expect(cardTitles()).toEqual(['Park 90 7v7']))
    expect(requests().at(-1)).toEqual({ view })
    expect(screen.getByRole('tab', { name: tabName })).toHaveAttribute('aria-selected', 'true')
    expect(screen.getByRole('tab', { name: 'Active' })).toHaveAttribute('aria-selected', 'false')
  })

  it('F32-7: Load More appends the next games under the correct dates without duplicates, and the overall count updates', async () => {
    const user = userEvent.setup()
    const firstDay = daysFromToday(7)
    const secondDay = daysFromToday(8)
    const thirdDay = daysFromToday(9)
    const first = [...batch(1, 20, firstDay), ...batch(21, 4, secondDay)]
    const next = [...batch(25, 2, secondDay), ...batch(27, 1, thirdDay)]
    fakeApi((query) => (query.cursor
      ? listPage(next, { total_count: 27 })
      : firstBatchPage(first, { total: 27 })))
    renderPage()
    await waitFor(() => expect(cards()).toHaveLength(24))
    expect(screen.getByText('Showing 24 of 27 games')).toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: 'Load More' }))

    await waitFor(() => expect(cards()).toHaveLength(27))
    expect(requests().at(-1)).toEqual({ view: 'active', cursor: cursorAfter(first.at(-1)) })
    expect(headings()).toEqual([
      dateHeading(firstDay), ...first.slice(0, 20).map((card) => card.title),
      dateHeading(secondDay), ...first.slice(20).map((card) => card.title),
      ...next.slice(0, 2).map((card) => card.title),
      dateHeading(thirdDay), next[2].title,
    ])
    // The overall count, then each date's count, in page order.
    expect(gameCounts()).toEqual(['27 games', '20 games', '6 games', '1 game'])
    expect(screen.queryByRole('button', { name: 'Load More' })).not.toBeInTheDocument()
  })

  it('F32-12: a failed first load shows an error and no longer says the games are loading', async () => {
    fakeApi(unexpectedError())

    renderPage()

    expect(await screen.findByRole('alert')).toHaveTextContent(UNEXPECTED)
    expect(cards()).toEqual([])
    expect(screen.queryByText('Loading games')).not.toBeInTheDocument()
  })

  it('F32-12: a failed Load More shows an error and keeps the loaded cards', async () => {
    const user = userEvent.setup()
    const first = batch(1)
    fakeApi((query) => (query.cursor ? unexpectedError() : firstBatchPage(first)))
    renderPage()
    await waitFor(() => expect(cards()).toHaveLength(24))

    await user.click(screen.getByRole('button', { name: 'Load More' }))

    expect(await screen.findByRole('alert')).toHaveTextContent(UNEXPECTED)
    expect(cardTitles()).toEqual(first.map((card) => card.title))
  })

  it('F32-13: a late response for the earlier tab does not change the list', async () => {
    const user = userEvent.setup()
    const activeAnswer = deferred()
    fakeApi((query) => (query.view === 'full'
      ? listPage([full(gameCard(90))])
      : activeAnswer.promise))
    renderPage()
    await waitFor(() => expect(requests()).toHaveLength(1))

    await user.click(screen.getByRole('tab', { name: 'Full' }))
    await waitFor(() => expect(cardTitles()).toEqual(['Park 90 7v7']))
    await act(async () => activeAnswer.resolve(listPage([gameCard(1), gameCard(2)])))

    expect(cardTitles()).toEqual(['Park 90 7v7'])
  })

  it('F32-13: a late Load More response for the earlier tab does not change the list', async () => {
    const user = userEvent.setup()
    const nextActive = deferred()
    fakeApi((query) => {
      if (query.view === 'full') return listPage([full(gameCard(90))])
      if (query.cursor) return nextActive.promise
      return firstBatchPage(batch(1), { total: 30 })
    })
    renderPage()
    await waitFor(() => expect(cards()).toHaveLength(24))
    await user.click(screen.getByRole('button', { name: 'Load More' }))
    await waitFor(() => expect(requests()).toHaveLength(2))

    await user.click(screen.getByRole('tab', { name: 'Full' }))
    await waitFor(() => expect(cardTitles()).toEqual(['Park 90 7v7']))
    // The rest of the 30 active games, with the same total.
    await act(async () => nextActive.resolve(listPage(batch(25, 6), { total_count: 30 })))

    expect(cardTitles()).toEqual(['Park 90 7v7'])
  })
})
