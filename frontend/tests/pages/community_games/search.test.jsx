import { act, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import {
  cards, deferred, fakeApi, firstBatchPage, gameCard, headings, listPage, renderPage, requests,
  roster, signIn,
} from './communityGamesTestKit.jsx'

vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
  ...(await importOriginal()), apiRequest: vi.fn(),
}))
vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))

beforeEach(() => signIn())
afterEach(() => vi.useRealTimers())

// Search waits for a short pause (300 ms) after typing.
const PAUSE_MS = 300

function cardTitles() {
  return headings().filter((text) => text.includes(' 7v7'))
}

// Games 1 and 2 are at Harrison Park venues, so "Harrison" matches them; game
// 3 is at Park 3. Every game is in Chicago, Illinois, hosted by "Host <n>
// Player", none of which contains "harrison".
function harrison(number, values = {}) {
  return gameCard(number, {
    title: `Harrison Park ${number} 7v7`,
    venue_name: `Harrison Park ${number}`,
    ...values,
  })
}

function bySearch(query) {
  if (query.query === 'Harrison') return listPage([harrison(1), harrison(2)])
  if (query.query) return listPage([])
  return listPage([harrison(1), harrison(2), gameCard(3)])
}

function searchBox() {
  return screen.getByRole('textbox', {
    name: 'Search by title, venue, host name or email, city, or state',
  })
}

// Moves the clock, then lets the page finish what that time started: its
// sign-in check before the request.
async function waitMs(ms) {
  await act(async () => { vi.advanceTimersByTime(ms) })
  await act(async () => { vi.advanceTimersByTime(0) })
}

function typingWithFakeTimers() {
  vi.useFakeTimers({ shouldAdvanceTime: true })
  return userEvent.setup({ advanceTimers: vi.advanceTimersByTime })
}

describe('Community Games search', () => {
  it('F32-4: three or more characters, after a short pause, search the current tab', async () => {
    const user = typingWithFakeTimers()
    // Full games have every spot taken.
    const full = (card) => ({ ...card, participant_summary: roster({ confirmed: 14, guests: 3 }) })
    fakeApi((query) => {
      if (query.view === 'full' && query.query === 'Harrison') return listPage([full(harrison(7))])
      if (query.view === 'full') return listPage([full(harrison(7)), full(gameCard(8))])
      return listPage([gameCard(1), gameCard(2)])
    })
    renderPage()
    await waitFor(() => expect(cards()).toHaveLength(2))
    await user.click(screen.getByRole('tab', { name: 'Full' }))
    await waitFor(() => expect(cards()).toHaveLength(2))

    await user.type(searchBox(), 'Harrison')
    await waitMs(PAUSE_MS - 50)
    expect(requests()).toHaveLength(2)
    await waitMs(50)

    await waitFor(() => expect(cardTitles()).toEqual(['Harrison Park 7 7v7']))
    expect(requests().at(-1)).toEqual({ view: 'full', query: 'Harrison' })
  })

  it('F32-5: Clear search returns to the unsearched list for the tab', async () => {
    const user = typingWithFakeTimers()
    fakeApi(bySearch)
    renderPage()
    await waitFor(() => expect(cards()).toHaveLength(3))
    await user.type(searchBox(), 'Harrison')
    await waitMs(PAUSE_MS)
    await waitFor(() => expect(cards()).toHaveLength(2))

    await user.click(screen.getByRole('button', { name: 'Clear search' }))
    await waitMs(PAUSE_MS)

    await waitFor(() => expect(cardTitles()).toEqual([
      'Harrison Park 1 7v7', 'Harrison Park 2 7v7', 'Park 3 7v7',
    ]))
    expect(searchBox()).toHaveValue('')
    expect(requests().at(-1)).toEqual({ view: 'active' })
  })

  it('F32-9: fewer than three characters leave the list unsearched', async () => {
    const user = typingWithFakeTimers()
    fakeApi(bySearch)
    renderPage()
    await waitFor(() => expect(cards()).toHaveLength(3))

    await user.type(searchBox(), 'Ha')
    await waitMs(PAUSE_MS * 3)

    expect(requests()).toEqual([{ view: 'active' }])
    expect(cardTitles()).toEqual(['Harrison Park 1 7v7', 'Harrison Park 2 7v7', 'Park 3 7v7'])
  })

  it('F32-10: a search with no matches shows "No community games found" with no Load More control', async () => {
    const user = typingWithFakeTimers()
    const firstBatch = Array.from({ length: 24 }, (_, index) => gameCard(index + 1))
    fakeApi((query) => (query.query ? listPage([]) : firstBatchPage(firstBatch)))
    renderPage()
    await waitFor(() => expect(cards()).toHaveLength(24))
    expect(screen.getByRole('button', { name: 'Load More' })).toBeInTheDocument()

    await user.type(searchBox(), 'Zanzibar')
    await waitMs(PAUSE_MS)

    expect(await screen.findByText('No community games found')).toBeInTheDocument()
    expect(cards()).toEqual([])
    expect(screen.queryByRole('button', { name: 'Load More' })).not.toBeInTheDocument()
  })

  it('F32-13: a late response for the earlier search does not change the list', async () => {
    const user = typingWithFakeTimers()
    const unsearched = deferred()
    fakeApi((query) => (query.query === 'Harrison'
      ? listPage([harrison(1), harrison(2)])
      : unsearched.promise))
    renderPage()
    await waitFor(() => expect(requests()).toHaveLength(1))

    await user.type(searchBox(), 'Harrison')
    await waitMs(PAUSE_MS)
    await waitFor(() => expect(cardTitles()).toEqual(['Harrison Park 1 7v7', 'Harrison Park 2 7v7']))
    // The unsearched list holds the games the search found, and one more.
    await act(async () => unsearched.resolve(listPage([harrison(1), harrison(2), gameCard(3)])))

    expect(cardTitles()).toEqual(['Harrison Park 1 7v7', 'Harrison Park 2 7v7'])
  })

  it('F32-13: a late Load More response for the earlier search does not change the list', async () => {
    const user = typingWithFakeTimers()
    const nextUnsearched = deferred()
    // Games 1 and 2 are at Harrison Park venues; the rest are at other parks.
    const firstBatch = [
      harrison(1), harrison(2),
      ...Array.from({ length: 22 }, (_, index) => gameCard(index + 3)),
    ]
    fakeApi((query) => {
      if (query.cursor) return nextUnsearched.promise
      if (query.query === 'Harrison') return listPage([harrison(1), harrison(2)])
      return firstBatchPage(firstBatch, { total: 30 })
    })
    renderPage()
    await waitFor(() => expect(cards()).toHaveLength(24))
    await user.click(screen.getByRole('button', { name: 'Load More' }))
    await waitFor(() => expect(requests()).toHaveLength(2))

    await user.type(searchBox(), 'Harrison')
    await waitMs(PAUSE_MS)
    await waitFor(() => expect(cardTitles()).toEqual(['Harrison Park 1 7v7', 'Harrison Park 2 7v7']))
    // The rest of the 30 unsearched games, with the same total.
    const rest = Array.from({ length: 6 }, (_, index) => gameCard(index + 25))
    await act(async () => nextUnsearched.resolve(listPage(rest, { total_count: 30 })))

    expect(cardTitles()).toEqual(['Harrison Park 1 7v7', 'Harrison Park 2 7v7'])
    expect(screen.queryByRole('button', { name: 'Load More' })).not.toBeInTheDocument()
  })
})
