import { screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { act } from 'react'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import {
  UNEXPECTED, cards, cursorAfter, deferred, fakeApi, firstBatchPage, gameCard, headings,
  listPage, renderPage, requests, signIn, unexpectedError,
} from './officialGamesTestKit.jsx'

vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
  ...(await importOriginal()), apiRequest: vi.fn(),
}))
vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))

beforeEach(() => signIn())

// 24 active cards, numbered from `first`, all on one date.
function batch(first, count = 24) {
  return Array.from({ length: count }, (_, index) => gameCard(first + index))
}

function cardTitles() {
  return headings().filter((text) => text.startsWith('Field'))
}

describe('Official Games tabs and Load More', () => {
  it('F28-2: choosing a tab reloads the list for that tab from the first batch', async () => {
    const user = userEvent.setup()
    fakeApi((query) => {
      if (query.view === 'full') return listPage([gameCard(90, { booked_spots: 14 })])
      if (query.cursor) return listPage([gameCard(25)])
      return firstBatchPage(batch(1))
    })
    renderPage()
    await waitFor(() => expect(cards()).toHaveLength(24))
    await user.click(screen.getByRole('button', { name: 'Load More' }))
    await waitFor(() => expect(cards()).toHaveLength(25))

    await user.click(screen.getByRole('tab', { name: 'Full' }))

    await waitFor(() => expect(cardTitles()).toEqual(['Field 90']))
    expect(requests().at(-1)).toEqual({ view: 'full' })
    expect(screen.getByRole('tab', { name: 'Full' })).toHaveAttribute('aria-selected', 'true')
    expect(screen.getByRole('tab', { name: 'Active' })).toHaveAttribute('aria-selected', 'false')
  })

  it('F28-14: a late response for the earlier tab does not change the list', async () => {
    const user = userEvent.setup()
    const activeAnswer = deferred()
    fakeApi((query) => (query.view === 'full'
      ? listPage([gameCard(90, { booked_spots: 14 })])
      : activeAnswer.promise))
    renderPage()
    await waitFor(() => expect(requests()).toHaveLength(1))

    await user.click(screen.getByRole('tab', { name: 'Full' }))
    await waitFor(() => expect(cardTitles()).toEqual(['Field 90']))
    await act(async () => activeAnswer.resolve(listPage([gameCard(1), gameCard(2)])))

    expect(cardTitles()).toEqual(['Field 90'])
  })

  it('F28-14: a late Load More response for the earlier tab does not change the list', async () => {
    const user = userEvent.setup()
    const nextActive = deferred()
    fakeApi((query) => {
      if (query.view === 'full') return listPage([gameCard(90, { booked_spots: 14 })])
      if (query.cursor) return nextActive.promise
      return firstBatchPage(batch(1))
    })
    renderPage()
    await waitFor(() => expect(cards()).toHaveLength(24))
    await user.click(screen.getByRole('button', { name: 'Load More' }))
    await waitFor(() => expect(requests()).toHaveLength(2))

    await user.click(screen.getByRole('tab', { name: 'Full' }))
    await waitFor(() => expect(cardTitles()).toEqual(['Field 90']))
    await act(async () => nextActive.resolve(listPage(batch(25, 2))))

    expect(cardTitles()).toEqual(['Field 90'])
  })

  it('F28-6: Load More appends the next games without duplicates', async () => {
    const user = userEvent.setup()
    fakeApi((query) => (query.cursor
      ? listPage(batch(25, 2))
      : firstBatchPage(batch(1))))
    renderPage()
    await waitFor(() => expect(cards()).toHaveLength(24))

    await user.click(screen.getByRole('button', { name: 'Load More' }))

    await waitFor(() => expect(cards()).toHaveLength(26))
    expect(cardTitles()).toEqual(Array.from({ length: 26 }, (_, index) => `Field ${index + 1}`))
    expect(requests()).toEqual([{ view: 'active' }, { view: 'active', cursor: cursorAfter(gameCard(24)) }])
    expect(screen.queryByRole('button', { name: 'Load More' })).not.toBeInTheDocument()
  })

  it('F28-13: a failed Load More shows an error and keeps the loaded cards', async () => {
    const user = userEvent.setup()
    fakeApi((query) => (query.cursor
      ? unexpectedError()
      : firstBatchPage(batch(1))))
    renderPage()
    await waitFor(() => expect(cards()).toHaveLength(24))

    await user.click(screen.getByRole('button', { name: 'Load More' }))

    expect(await screen.findByText(UNEXPECTED)).toBeInTheDocument()
    expect(cardTitles()).toEqual(Array.from({ length: 24 }, (_, index) => `Field ${index + 1}`))
    expect(screen.getByRole('button', { name: 'Load More' })).toBeEnabled()
  })
})
