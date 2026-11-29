import { screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { ApiRequestError } from '../../../src/lib/apiClient.js'
import {
  CARDS, CREATE_POST, NOW, cardPage, fakePageApi, fillGameStep, myCard, openCreatePanel,
  reachReview, requestCount, sentBody, signIn,
} from './createSubPostTestKit.jsx'

vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
  ...(await importOriginal()),
  apiRequest: vi.fn(),
}))
vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))
vi.mock('../../../src/components/app/AppNav.jsx', () => ({ default: () => null }))

beforeEach(() => {
  vi.useFakeTimers({ toFake: ['Date'] })
  vi.setSystemTime(new Date(NOW))
  signIn()
})

afterEach(() => {
  vi.useRealTimers()
})

function publishButton() {
  return screen.getByRole('button', { name: /^Publish Post/ })
}

// My Posts for the chosen date answers `mine`; the browse list is empty.
function cardsWithMine(mine) {
  return (path) => {
    const params = new URL(path, 'http://test.local').searchParams
    return params.get('view') === 'mine' ? mine : cardPage()
  }
}

describe('Create Sub Post publishing', () => {
  it('F21-3: publishing sends the post with its sub needs and opens its success page', async () => {
    const user = userEvent.setup()
    fakePageApi()
    await openCreatePanel(user)
    await reachReview(user)

    await user.click(publishButton())

    expect(await screen.findByRole('heading', { name: 'Sub Post Published' })).toBeInTheDocument()
    expect(sentBody(CREATE_POST)).toMatchObject({
      format_label: '7v7',
      game_player_group: 'coed',
      location_name: 'Harrison Park',
      address_line_1: '1824 S Wood St',
      subs_needed: 2,
      positions: [{ position_label: 'field_player', player_group: 'open', spots_needed: 2, sort_order: 0 }],
    })
  })

  it('F21-3: a double click on Publish sends one request', async () => {
    const user = userEvent.setup()
    fakePageApi({ [CREATE_POST]: () => new Promise(() => {}) })
    await openCreatePanel(user)
    await reachReview(user)

    await user.dblClick(publishButton())

    expect(requestCount(CREATE_POST)).toBe(1)
    expect(screen.getByRole('button', { name: /^Publishing/ })).toBeDisabled()
  })

  it('F21-9: the date check finds an existing post on that date and keeps the owner on the Game step', async () => {
    const user = userEvent.setup()
    fakePageApi({ [CARDS]: cardsWithMine(cardPage([myCard()])) })
    await openCreatePanel(user)

    await fillGameStep(user)

    expect(await screen.findByRole('alert')).toHaveTextContent('You already have an active Need a Sub post for this date.')
    expect(screen.getByRole('heading', { name: "Let's start with the game" })).toBeInTheDocument()
  })

  it('F21-9: a publication refused for the same date shows the message and keeps the form', async () => {
    const user = userEvent.setup()
    fakePageApi({
      [CREATE_POST]: new ApiRequestError('You already have an active Need a Sub post for this date.', { status: 409 }),
    })
    await openCreatePanel(user)
    await reachReview(user)

    await user.click(publishButton())

    expect(await screen.findByRole('alert')).toHaveTextContent('You already have an active Need a Sub post for this date.')
    expect(publishButton()).toBeEnabled()
    expect(screen.getByRole('region', { name: 'Sub post review' })).toHaveTextContent('Harrison Park')
  })

  it('F21-10: a failed date check shows a clear error, keeps the values, and stays on the Game step', async () => {
    const user = userEvent.setup()
    fakePageApi({
      [CARDS]: cardsWithMine(new ApiRequestError('Request failed with status 503', { status: 503 })),
    })
    await openCreatePanel(user)

    await fillGameStep(user)

    expect(await screen.findByRole('alert')).toHaveTextContent('Your posts for this date could not be checked. Try again.')
    expect(screen.getByRole('heading', { name: "Let's start with the game" })).toBeInTheDocument()
    expect(screen.getByRole('combobox', { name: 'Format' })).toHaveValue('7v7')
  })

  it('F21-10: a failed publication shows the error, keeps the values, and claims no publication', async () => {
    const user = userEvent.setup()
    // The server's answer to an unexpected failure.
    fakePageApi({
      [CREATE_POST]: new ApiRequestError('An unexpected error occurred.', {
        code: 'API.UNEXPECTED', detail: 'An unexpected error occurred.', status: 500,
      }),
    })
    await openCreatePanel(user)
    await reachReview(user)

    await user.click(publishButton())

    expect(await screen.findByRole('alert')).toHaveTextContent('An unexpected error occurred.')
    expect(screen.queryByRole('heading', { name: 'Sub Post Published' })).not.toBeInTheDocument()
    expect(screen.getByRole('region', { name: 'Sub post review' })).toHaveTextContent('Harrison Park')
    expect(publishButton()).toBeEnabled()
  })
})
