import { act, fireEvent, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { ApiRequestError } from '../../../src/lib/apiClient.js'
import {
  ATTEMPT, attemptAnswer, attemptStatus, card, CARD_ID, dueFee, fakePageApi, GAME_ID, PUBLISH,
  PUBLISH_FEE, reachReview, renderCreateGame, requestCount, SAVED_CARDS, sentBody, signIn,
  waivedFee,
} from './createGameTestKit.jsx'

const stripe = vi.hoisted(() => ({ handleNextAction: vi.fn() }))

vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
  ...(await importOriginal()),
  apiRequest: vi.fn(),
}))
vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))
vi.mock('../../../src/components/app/AppNav.jsx', () => ({ default: () => null }))
vi.mock('../../../src/components/BrowseAppNav.jsx', () => ({ default: () => null }))
vi.mock('../../../src/lib/stripe.js', () => ({ stripePromise: Promise.resolve(stripe) }))

beforeEach(() => {
  signIn()
  stripe.handleNextAction.mockReset()
})

afterEach(() => {
  vi.useRealTimers()
})

function publishButton() {
  return screen.getByRole('button', { name: /Publish Game/ })
}

function feeCard() {
  return screen.getByRole('region', { name: 'Publish fee' })
}

describe('Create Game publishing', () => {
  it('F14-4: review shows the verified first-game waiver, and success links to the new game', async () => {
    const user = userEvent.setup()
    fakePageApi({ [PUBLISH_FEE]: waivedFee() })
    renderCreateGame()
    await reachReview(user)

    expect(feeCard()).toHaveTextContent('First community game fee waived')
    expect(feeCard()).toHaveTextContent('Free')
    await user.click(publishButton())

    expect(await screen.findByRole('heading', { name: 'Game Published!' })).toBeInTheDocument()
    expect(screen.getByRole('link', { name: /View Game/ })).toHaveAttribute('href', `/games/${GAME_ID}`)
    expect(sentBody(PUBLISH).expected_fee_cents).toBe(0)
  })

  it('F14-4: review shows the verified $4.99 fee, and Publish sends that amount', async () => {
    const user = userEvent.setup()
    fakePageApi({
      [PUBLISH_FEE]: dueFee(),
      [PUBLISH]: attemptAnswer('processing'),
      [ATTEMPT]: attemptStatus('published'),
    })
    renderCreateGame()
    await reachReview(user)

    expect(feeCard()).toHaveTextContent('$4.99')
    expect(screen.getByText('Charged to Visa ending 4242')).toBeInTheDocument()
    await user.click(publishButton())

    expect(await screen.findByRole('heading', { name: 'Game Published!' })).toBeInTheDocument()
    expect(sentBody(PUBLISH)).toMatchObject({ expected_fee_cents: 499, payment_method_id: CARD_ID })
  })

  it('F14-8: a publication refused for an existing game on that date shows the message and keeps the form', async () => {
    const user = userEvent.setup()
    fakePageApi({
      [PUBLISH]: new ApiRequestError('You already have a community game on this date.', { status: 409 }),
    })
    renderCreateGame()
    await reachReview(user)

    await user.click(publishButton())

    expect(await screen.findByRole('alert')).toHaveTextContent('You already have a community game on this date.')
    expect(publishButton()).toBeEnabled()
    expect(screen.queryByRole('heading', { name: 'Game Published!' })).not.toBeInTheDocument()
  })

  it('F14-9: a fee needing authentication opens card authentication and links to the game only after publication succeeds', async () => {
    const user = userEvent.setup()
    stripe.handleNextAction.mockResolvedValue({})
    const attemptStatuses = [attemptStatus('processing'), attemptStatus('published')]
    fakePageApi({
      [PUBLISH_FEE]: dueFee(),
      [PUBLISH]: attemptAnswer('requires_action'),
      [ATTEMPT]: () => attemptStatuses.shift(),
    })
    renderCreateGame()
    await reachReview(user)

    await user.click(publishButton())

    expect(stripe.handleNextAction).toHaveBeenCalledWith({ clientSecret: 'pi_test_secret' })
    expect(await screen.findByRole('heading', { name: 'Game Published!' }, { timeout: 3000 })).toBeInTheDocument()
    expect(requestCount(ATTEMPT)).toBe(2)
  })

  it('F14-9: a fee still pending when the page stops waiting offers Check again and claims no publication', async () => {
    const user = userEvent.setup()
    let feeConfirmed = false
    fakePageApi({
      [PUBLISH_FEE]: dueFee(),
      [PUBLISH]: attemptAnswer('processing'),
      [ATTEMPT]: () => attemptStatus(feeConfirmed ? 'published' : 'processing'),
    })
    renderCreateGame()
    await reachReview(user)
    // The page waits between checks of the fee; let that time pass at once.
    vi.useFakeTimers({ toFake: ['setTimeout'] })

    fireEvent.click(publishButton())
    await act(() => vi.advanceTimersByTimeAsync(20_000))

    expect(screen.getByRole('alert')).toHaveTextContent('Your publish fee is still confirming. Check again in a moment.')
    expect(screen.queryByRole('heading', { name: 'Game Published!' })).not.toBeInTheDocument()
    vi.useRealTimers()
    feeConfirmed = true
    await user.click(screen.getByRole('button', { name: 'Check again' }))

    expect(await screen.findByRole('heading', { name: 'Game Published!' })).toBeInTheDocument()
    expect(requestCount(PUBLISH)).toBe(1)
  })

  it('F14-10: with a fee due and no usable saved card, review explains a card is needed and Publish is unavailable', async () => {
    const user = userEvent.setup()
    fakePageApi({ [PUBLISH_FEE]: dueFee(), [SAVED_CARDS]: [] })
    renderCreateGame()
    await reachReview(user)

    expect(screen.getByText('Add a card in Payment Methods to pay the publish fee.')).toBeInTheDocument()
    const link = screen.getByRole('link', { name: 'Open Payment Methods' })
    expect(link).toHaveAttribute('href', '/profile/payment-methods')
    expect(link).toHaveAttribute('target', '_blank')
    expect(publishButton()).toBeDisabled()
  })

  it('F14-10: after a card is added, Check again shows the card that will be charged and makes Publish available', async () => {
    const user = userEvent.setup()
    // No card at first; the host then adds one in Payment Methods.
    const cardLists = [[], [card()]]
    fakePageApi({ [PUBLISH_FEE]: dueFee(), [SAVED_CARDS]: () => cardLists.shift() })
    renderCreateGame()
    await reachReview(user)
    expect(publishButton()).toBeDisabled()

    await user.click(screen.getByRole('button', { name: 'Check again' }))

    expect(await screen.findByText('Charged to Visa ending 4242')).toBeInTheDocument()
    expect(publishButton()).toBeEnabled()
    expect(screen.getByRole('heading', { name: 'Review your game' })).toBeInTheDocument()
  })

  it('F14-10: a failed card authentication shows the error and keeps the form for retry', async () => {
    const user = userEvent.setup()
    stripe.handleNextAction.mockResolvedValue({ error: { message: 'Your card was declined.' } })
    fakePageApi({
      [PUBLISH_FEE]: dueFee(),
      [PUBLISH]: attemptAnswer('requires_action'),
      // Answered so that skipping the failed authentication would publish.
      [ATTEMPT]: attemptStatus('published'),
    })
    renderCreateGame()
    await reachReview(user)

    await user.click(publishButton())

    expect(await screen.findByRole('alert')).toHaveTextContent('Your card was declined.')
    expect(publishButton()).toBeEnabled()
    expect(screen.queryByRole('heading', { name: 'Game Published!' })).not.toBeInTheDocument()
  })

  it('F14-10: a failed publish request shows the error and keeps the form for retry without a false success', async () => {
    const user = userEvent.setup()
    fakePageApi({
      [PUBLISH_FEE]: dueFee(),
      [PUBLISH]: new ApiRequestError('Stripe could not confirm this saved payment method.', { status: 502 }),
    })
    renderCreateGame()
    await reachReview(user)

    await user.click(publishButton())

    expect(await screen.findByRole('alert')).toHaveTextContent('Stripe could not confirm this saved payment method.')
    expect(publishButton()).toBeEnabled()
    expect(screen.queryByRole('heading', { name: 'Game Published!' })).not.toBeInTheDocument()
  })

  it('F14-11: a failed load of the saved cards shows a load error and does not offer publication', async () => {
    fakePageApi({ [SAVED_CARDS]: new ApiRequestError('Request failed with status 500', { status: 500 }) })
    renderCreateGame()

    expect(await screen.findByRole('alert')).toHaveTextContent('Your saved cards could not be loaded.')
    expect(screen.getByRole('button', { name: 'Retry' })).toBeInTheDocument()
    expect(screen.queryByRole('combobox', { name: 'Format' })).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Publish Game/ })).not.toBeInTheDocument()
  })

  it('F14-12: a double click on Publish sends one request, and Publish stays unavailable while it is pending', async () => {
    const user = userEvent.setup()
    fakePageApi({ [PUBLISH]: () => new Promise(() => {}) })
    renderCreateGame()
    await reachReview(user)

    await user.dblClick(publishButton())

    expect(requestCount(PUBLISH)).toBe(1)
    expect(screen.getByRole('button', { name: /Publishing/ })).toBeDisabled()
  })

  it('F14-14: a failed fee check shows an error and Retry, keeps Publish unavailable, and a retry shows the verified fee', async () => {
    const user = userEvent.setup()
    const feeAnswers = [new ApiRequestError('Request failed with status 503', { status: 503 }), dueFee()]
    fakePageApi({ [PUBLISH_FEE]: () => feeAnswers.shift() })
    renderCreateGame()
    await reachReview(user)

    expect(screen.getByRole('alert')).toHaveTextContent('Your publish fee could not be checked.')
    expect(screen.queryByText('Free')).not.toBeInTheDocument()
    expect(publishButton()).toBeDisabled()
    await user.click(screen.getByRole('button', { name: 'Retry' }))

    expect(await screen.findByText('$4.99')).toBeInTheDocument()
    expect(publishButton()).toBeEnabled()
  })

  it('F14-15: when the server reports a changed fee, review shows the corrected fee and nothing is published', async () => {
    const user = userEvent.setup()
    const feeAnswers = [waivedFee(), dueFee()]
    fakePageApi({
      [PUBLISH_FEE]: () => feeAnswers.shift(),
      [PUBLISH]: new ApiRequestError('Your publish fee is now $4.99. Review it before publishing.', {
        code: 'PUBLISH.FEE_CHANGED',
        status: 409,
        detail: {
          code: 'PUBLISH.FEE_CHANGED',
          message: 'Your publish fee is now $4.99. Review it before publishing.',
          amount_cents: 499,
        },
      }),
    })
    renderCreateGame()
    await reachReview(user)
    expect(feeCard()).toHaveTextContent('Free')

    await user.click(publishButton())

    expect(await screen.findByRole('alert')).toHaveTextContent('Your publish fee is now $4.99.')
    await waitFor(() => expect(feeCard()).toHaveTextContent('$4.99'))
    expect(screen.queryByRole('heading', { name: 'Game Published!' })).not.toBeInTheDocument()
    expect(requestCount(PUBLISH)).toBe(1)
  })
})
