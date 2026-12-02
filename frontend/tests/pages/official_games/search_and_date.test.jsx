import { act, fireEvent, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import {
  cards, daysFromToday, deferred, fakeApi, firstBatchPage, gameCard, headings, listPage, renderPage,
  requests, signIn,
} from './officialGamesTestKit.jsx'

vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
  ...(await importOriginal()), apiRequest: vi.fn(),
}))
vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))

beforeEach(() => signIn())
afterEach(() => vi.useRealTimers())

// Search waits for a short pause (300 ms) after typing.
const PAUSE_MS = 300

function cardTitles() {
  return headings().filter((text) => text.startsWith('Field'))
}

// Field 1 and 2 are in Lincolnwood, so "lincoln" matches them; Field 3 is in
// Chicago.
function lincolnwood(number) {
  return gameCard(number, { city_snapshot: 'Lincolnwood' })
}

function bySearch(query) {
  if (query.search === 'lincoln') return listPage([lincolnwood(1), lincolnwood(2)])
  if (query.search) return listPage([])
  return listPage([lincolnwood(1), lincolnwood(2), gameCard(3)])
}

// Game days within the 30 days Create Official Game allows, counted from today.
const FIRST_DAY = daysFromToday(7)
const SECOND_DAY = daysFromToday(9)
const THIRD_DAY = daysFromToday(10)
const DAY_WITHOUT_GAMES = daysFromToday(20)

// Field 1 is on the first day and Field 2 on the second.
function byDate(query) {
  const firstDayGame = gameCard(1, { date: FIRST_DAY })
  const secondDayGame = gameCard(2, { date: SECOND_DAY })
  if (query.starts_on === SECOND_DAY) return listPage([secondDayGame])
  if (query.starts_on) return listPage([])
  return listPage([firstDayGame, secondDayGame])
}

function searchBox() {
  return screen.getByRole('textbox', { name: 'Search games' })
}

function dateBox() {
  return screen.getByLabelText('Filter by date')
}

// Moves the clock, then lets the page finish what that time started: its
// short wait before loading and its sign-in check before the request.
async function waitMs(ms) {
  await act(async () => { vi.advanceTimersByTime(ms) })
  await act(async () => { vi.advanceTimersByTime(0) })
}

function typingWithFakeTimers() {
  vi.useFakeTimers({ shouldAdvanceTime: true })
  return userEvent.setup({ advanceTimers: vi.advanceTimersByTime })
}

describe('Official Games search and date', () => {
  it('F28-3: three or more characters, after a short pause, search the current tab', async () => {
    const user = typingWithFakeTimers()
    // Full games have every spot booked. Field 7 is in Lincolnwood, Illinois.
    // Field 8 is in Madison, Wisconsin: the server also matches "lin" inside
    // "Illinois", so the game that does not match is outside Illinois.
    const full = (number, values = {}) => gameCard(number, { booked_spots: 14, ...values })
    const lincolnwoodGame = full(7, { city_snapshot: 'Lincolnwood' })
    const madisonGame = full(8, { city_snapshot: 'Madison', state_snapshot: 'WI' })
    fakeApi((query) => {
      if (query.view === 'full' && query.search === 'lin') return listPage([lincolnwoodGame])
      if (query.view === 'full') return listPage([lincolnwoodGame, madisonGame])
      return listPage([gameCard(1), gameCard(2)])
    })
    renderPage()
    await waitFor(() => expect(cards()).toHaveLength(2))
    await user.click(screen.getByRole('tab', { name: 'Full' }))
    await waitFor(() => expect(requests()).toHaveLength(2))

    await user.type(searchBox(), 'lin')
    await waitMs(PAUSE_MS - 50)
    expect(requests()).toHaveLength(2)
    await waitMs(50)

    await waitFor(() => expect(cardTitles()).toEqual(['Field 7']))
    expect(requests().at(-1)).toEqual({ view: 'full', search: 'lin' })
  })

  it('Clear search returns to the unsearched list', async () => {
    const user = typingWithFakeTimers()
    fakeApi(bySearch)
    renderPage()
    await waitFor(() => expect(cards()).toHaveLength(3))
    await user.type(searchBox(), 'lincoln')
    act(() => vi.advanceTimersByTime(PAUSE_MS))
    await waitFor(() => expect(cards()).toHaveLength(2))

    await user.click(screen.getByRole('button', { name: 'Clear search' }))
    act(() => vi.advanceTimersByTime(PAUSE_MS))

    await waitFor(() => expect(cardTitles()).toEqual(['Field 1', 'Field 2', 'Field 3']))
    expect(searchBox()).toHaveValue('')
    expect(requests().at(-1)).toEqual({ view: 'active' })
  })

  it('F28-4: choosing a date shows only games on that date', async () => {
    fakeApi(byDate)
    renderPage()
    await waitFor(() => expect(cards()).toHaveLength(2))

    fireEvent.change(dateBox(), { target: { value: SECOND_DAY } })

    await waitFor(() => expect(cardTitles()).toEqual(['Field 2']))
    expect(requests().at(-1)).toEqual({ view: 'active', starts_on: SECOND_DAY })
  })

  it('F28-4: clearing the date restores all dates', async () => {
    fakeApi(byDate)
    renderPage()
    await waitFor(() => expect(cards()).toHaveLength(2))
    fireEvent.change(dateBox(), { target: { value: SECOND_DAY } })
    await waitFor(() => expect(cards()).toHaveLength(1))

    fireEvent.change(dateBox(), { target: { value: '' } })

    await waitFor(() => expect(cardTitles()).toEqual(['Field 1', 'Field 2']))
    expect(requests().at(-1)).toEqual({ view: 'active' })
  })

  it('F28-8: fewer than three characters leave the list unsearched', async () => {
    const user = typingWithFakeTimers()
    fakeApi(bySearch)
    renderPage()
    await waitFor(() => expect(cards()).toHaveLength(3))

    await user.type(searchBox(), 'li')
    await waitMs(PAUSE_MS * 3)

    expect(requests()).toEqual([{ view: 'active' }])
    expect(cardTitles()).toEqual(['Field 1', 'Field 2', 'Field 3'])
  })

  it.each([
    ['search', (user) => user.type(searchBox(), 'zzz')],
    ['date', () => fireEvent.change(dateBox(), { target: { value: DAY_WITHOUT_GAMES } })],
  ])('F28-9: a %s with no matches shows "No official games found" with no Load More control', async (_, apply) => {
    const user = typingWithFakeTimers()
    const firstBatch = Array.from({ length: 24 }, (_, index) => gameCard(index + 1))
    fakeApi((query) => (query.search || query.starts_on
      ? listPage([])
      : firstBatchPage(firstBatch)))
    renderPage()
    await waitFor(() => expect(cards()).toHaveLength(24))
    expect(screen.getByRole('button', { name: 'Load More' })).toBeInTheDocument()

    await apply(user)
    act(() => vi.advanceTimersByTime(PAUSE_MS))

    expect(await screen.findByText('No official games found')).toBeInTheDocument()
    expect(cards()).toEqual([])
    expect(screen.queryByRole('button', { name: 'Load More' })).not.toBeInTheDocument()
  })

  it('F28-14: a late response for the earlier search does not change the list', async () => {
    const user = typingWithFakeTimers()
    const unsearched = deferred()
    fakeApi((query) => (query.search === 'lincoln'
      ? listPage([lincolnwood(1), lincolnwood(2)])
      : unsearched.promise))
    renderPage()
    await waitFor(() => expect(requests()).toHaveLength(1))

    await user.type(searchBox(), 'lincoln')
    act(() => vi.advanceTimersByTime(PAUSE_MS))
    await waitFor(() => expect(cardTitles()).toEqual(['Field 1', 'Field 2']))
    await act(async () => unsearched.resolve(listPage([gameCard(3)])))

    expect(cardTitles()).toEqual(['Field 1', 'Field 2'])
  })

  it('F28-14: a late Load More response for the earlier search does not change the list', async () => {
    const user = typingWithFakeTimers()
    const nextUnsearched = deferred()
    // Fields 1 and 2 are in Lincolnwood; the rest are in Chicago.
    const firstBatch = [
      lincolnwood(1), lincolnwood(2),
      ...Array.from({ length: 22 }, (_, index) => gameCard(index + 3)),
    ]
    fakeApi((query) => {
      if (query.cursor) return nextUnsearched.promise
      if (query.search === 'lincoln') return listPage([lincolnwood(1), lincolnwood(2)])
      return firstBatchPage(firstBatch)
    })
    renderPage()
    await waitFor(() => expect(cards()).toHaveLength(24))
    await user.click(screen.getByRole('button', { name: 'Load More' }))
    await waitFor(() => expect(requests()).toHaveLength(2))

    await user.type(searchBox(), 'lincoln')
    await waitMs(PAUSE_MS)
    await waitFor(() => expect(cardTitles()).toEqual(['Field 1', 'Field 2']))
    await act(async () => nextUnsearched.resolve(listPage([gameCard(25), gameCard(26)])))

    expect(cardTitles()).toEqual(['Field 1', 'Field 2'])
  })

  it('F28-14: a late Load More response for the earlier date does not change the list', async () => {
    const user = userEvent.setup()
    const nextAllDates = deferred()
    // Fields 1 to 23 are on the first day, Field 24 on the second, and the
    // next batch on the third.
    const firstBatch = [
      ...Array.from({ length: 23 }, (_, index) => gameCard(index + 1)),
      gameCard(24, { date: SECOND_DAY }),
    ]
    fakeApi((query) => {
      if (query.cursor) return nextAllDates.promise
      if (query.starts_on === SECOND_DAY) return listPage([gameCard(24, { date: SECOND_DAY })])
      return firstBatchPage(firstBatch)
    })
    renderPage()
    await waitFor(() => expect(cards()).toHaveLength(24))
    await user.click(screen.getByRole('button', { name: 'Load More' }))
    await waitFor(() => expect(requests()).toHaveLength(2))

    fireEvent.change(dateBox(), { target: { value: SECOND_DAY } })
    await waitFor(() => expect(cardTitles()).toEqual(['Field 24']))
    await act(async () => nextAllDates.resolve(listPage([
      gameCard(25, { date: THIRD_DAY }),
      gameCard(26, { date: THIRD_DAY }),
    ])))

    expect(cardTitles()).toEqual(['Field 24'])
  })

  it('F28-14: a late response for the earlier date does not change the list', async () => {
    const allDates = deferred()
    fakeApi((query) => (query.starts_on === SECOND_DAY
      ? listPage([gameCard(2, { date: SECOND_DAY })])
      : allDates.promise))
    renderPage()
    await waitFor(() => expect(requests()).toHaveLength(1))

    fireEvent.change(dateBox(), { target: { value: SECOND_DAY } })
    await waitFor(() => expect(cardTitles()).toEqual(['Field 2']))
    await act(async () => allDates.resolve(listPage([gameCard(1, { date: FIRST_DAY })])))

    expect(cardTitles()).toEqual(['Field 2'])
  })
})
