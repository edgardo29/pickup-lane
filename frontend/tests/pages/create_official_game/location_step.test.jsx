import { act, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import {
  SEARCH, enterNewVenue, fakeApi, fillGameStep, nextButton, renderPage, requestsTo,
  savedVenue, signIn,
} from './createOfficialGameTestKit.jsx'

vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
  ...(await importOriginal()), apiRequest: vi.fn(),
}))
vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))

beforeEach(() => signIn())

async function openLocationStep(user) {
  renderPage()
  await fillGameStep(user)
  await user.click(nextButton())
  await screen.findByRole('heading', { name: 'Where will you play?' })
}

describe('Create Official Game location step', () => {
  it('F29-5: typing part of a venue name shows the matching saved venues with their name and address', async () => {
    fakeApi({
      [SEARCH]: {
        venues: [
          savedVenue(1, { name: 'Union Park' }),
          savedVenue(2, { name: 'Union Park Annex', address_line_1: '1525 W Randolph St' }),
        ],
      },
    })
    const user = userEvent.setup()
    await openLocationStep(user)

    await user.type(screen.getByRole('searchbox', { name: 'Search saved venues' }), 'union')

    const results = await screen.findByRole('list', { name: 'Matching saved venues' })
    expect(within(results).getAllByRole('button').map((result) => result.textContent)).toEqual([
      'Union Park101 W Randolph St, Chicago, IL 60607',
      'Union Park Annex1525 W Randolph St, Chicago, IL 60607',
    ])
    expect(requestsTo(SEARCH).map((request) => request.query)).toEqual([{ search: 'union' }])
  })

  it('F29-5: a late answer for an earlier search does not replace the results for the current search', async () => {
    let answerEarlierSearch
    fakeApi({
      [SEARCH]: ({ query }) => (query.search === 'uni'
        ? new Promise((resolve) => { answerEarlierSearch = resolve })
        : { venues: [savedVenue(2, { name: 'Union Park Annex' })] }),
    })
    const user = userEvent.setup()
    await openLocationStep(user)
    const search = screen.getByRole('searchbox', { name: 'Search saved venues' })

    await user.type(search, 'uni')
    await waitFor(() => expect(requestsTo(SEARCH)).toHaveLength(1))
    await user.type(search, 'on')
    await screen.findByRole('list', { name: 'Matching saved venues' })
    await act(async () => {
      answerEarlierSearch({ venues: [savedVenue(1, { name: 'Unity Field' })] })
    })

    const results = screen.getByRole('list', { name: 'Matching saved venues' })
    expect(within(results).getAllByRole('button').map((result) => result.textContent)).toEqual([
      'Union Park Annex102 W Randolph St, Chicago, IL 60607',
    ])
  })

  it('F29, Section 3.2: Create new venue shows the location fields to enter', async () => {
    fakeApi({})
    const user = userEvent.setup()
    await openLocationStep(user)

    await user.click(screen.getByRole('button', { name: 'Create new venue' }))

    for (const field of ['Venue name', 'Street address', 'City', 'State', 'ZIP code',
      'Neighborhood (optional)']) {
      expect(screen.getByLabelText(field)).toBeInTheDocument()
    }
    expect(screen.queryByRole('searchbox', { name: 'Search saved venues' })).not.toBeInTheDocument()
  })

  it.each([
    ['without a selected venue', async () => {}, 'Choose a saved venue or create a new venue.'],
    [
      'with the new venue fields missing',
      (user) => enterNewVenue(user, { name: '', street: '', city: '', state: '', zip: '' }),
      'Add venue name, street address, city, state, and ZIP code.',
    ],
  ])('F29-7: continuing from the location step %s names what is missing and does not advance', async (_, prepare, message) => {
    fakeApi({})
    const user = userEvent.setup()
    await openLocationStep(user)
    await prepare(user)

    await user.click(nextButton())

    expect(screen.getByRole('alert')).toHaveTextContent(message)
    expect(screen.getByRole('heading', { name: 'Where will you play?' })).toBeInTheDocument()
    expect(screen.queryByRole('heading', { name: 'Game details' })).not.toBeInTheDocument()
  })

  it('F29-19: the parking note stops at 160 characters', async () => {
    fakeApi({})
    const user = userEvent.setup()
    await openLocationStep(user)

    const parkingNote = screen.getByRole('textbox', { name: /^Parking note/ })
    await user.type(parkingNote, 'P'.repeat(165))

    expect(parkingNote).toHaveValue('P'.repeat(160))
  })
})
