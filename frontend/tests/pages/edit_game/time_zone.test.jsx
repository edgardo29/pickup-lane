import { screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import {
  fakePageApi, game, goToReview, renderEditGame, SAVE_GAME, sentBody, signIn,
} from './editGameTestKit.jsx'

vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
  ...(await importOriginal()),
  apiRequest: vi.fn(),
}))
vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))
vi.mock('../../../src/components/app/AppNav.jsx', () => ({ default: () => null }))
vi.mock('../../../src/lib/stripe.js', () => ({
  areStripePaymentsEnabled: () => true,
  hasStripeCheckoutSupport: () => true,
  hasStripePublishableKey: () => true,
  stripePromise: null,
}))

const deviceTimeZone = process.env.TZ

beforeEach(() => {
  signIn()
  // The owner's device is in Tokyo, 14 hours ahead of Chicago in June.
  process.env.TZ = 'Asia/Tokyo'
  vi.useFakeTimers({ toFake: ['Date'] })
  vi.setSystemTime(new Date('2030-06-15T17:00:00Z'))
})

afterEach(() => {
  vi.useRealTimers()
  process.env.TZ = deviceTimeZone
})

describe('Edit Game time zone', () => {
  it('F18-22: on a device in another time zone, the form shows the game local times and an unchanged save keeps them', async () => {
    const user = userEvent.setup()
    // 7 PM to 9 PM on June 20 in Chicago.
    fakePageApi(game({
      starts_at: '2030-06-21T00:00:00Z',
      ends_at: '2030-06-21T02:00:00Z',
      starts_on_local: '2030-06-20',
    }))
    renderEditGame()

    expect(await screen.findByLabelText('Date')).toHaveValue('2030-06-20')
    expect(screen.getByRole('combobox', { name: 'Start time' })).toHaveValue('19:00')
    expect(screen.getByRole('combobox', { name: 'End time' })).toHaveValue('21:00')
    await goToReview(user)
    await user.click(screen.getByRole('button', { name: /Save Changes/ }))
    await screen.findByRole('heading', { name: 'Game Details' })

    expect(sentBody(SAVE_GAME)).toMatchObject({
      starts_at: '2030-06-21T00:00:00.000Z',
      ends_at: '2030-06-21T02:00:00.000Z',
    })
  })
})
