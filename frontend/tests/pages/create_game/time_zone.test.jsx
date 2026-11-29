import { fireEvent, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import {
  fakePageApi, PUBLISH, reachReview, renderCreateGame, sentBody, signIn,
} from './createGameTestKit.jsx'

vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
  ...(await importOriginal()),
  apiRequest: vi.fn(),
}))
vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))
vi.mock('../../../src/components/app/AppNav.jsx', () => ({ default: () => null }))
vi.mock('../../../src/components/BrowseAppNav.jsx', () => ({ default: () => null }))
vi.mock('../../../src/lib/stripe.js', () => ({ stripePromise: Promise.resolve(null) }))

const deviceTimeZone = process.env.TZ

beforeEach(() => {
  signIn()
  fakePageApi()
  // The host's device is in Tokyo, 14 hours ahead of Chicago in June.
  process.env.TZ = 'Asia/Tokyo'
  vi.useFakeTimers({ toFake: ['Date'] })
})

afterEach(() => {
  vi.useRealTimers()
  process.env.TZ = deviceTimeZone
})

describe('Create Game time zone', () => {
  it('F14-18: on a device in another time zone, the typed date and times are published as the game local date and times', async () => {
    vi.setSystemTime(new Date('2030-06-15T17:00:00Z'))
    const user = userEvent.setup()
    renderCreateGame()
    fireEvent.change(await screen.findByLabelText('Date'), { target: { value: '2030-06-20' } })
    await user.selectOptions(screen.getByRole('combobox', { name: 'Start time' }), '19:00')
    await user.selectOptions(screen.getByRole('combobox', { name: 'End time' }), '21:00')
    await reachReview(user)

    await user.click(screen.getByRole('button', { name: /Publish Game/ }))
    await screen.findByRole('heading', { name: 'Game Published!' })

    // 7 PM and 9 PM in Chicago (UTC-5 in June), not in Tokyo.
    expect(sentBody(PUBLISH)).toMatchObject({
      starts_at: '2030-06-21T00:00:00.000Z',
      ends_at: '2030-06-21T02:00:00.000Z',
      timezone: 'America/Chicago',
    })
  })

  it("F14-18: on a device whose calendar is already on the next day, the date picker's today follows the game calendar", async () => {
    // 11:30 PM on June 15 in Chicago, already 1:30 PM on June 16 in Tokyo.
    vi.setSystemTime(new Date('2030-06-16T04:30:00Z'))
    renderCreateGame()

    const date = await screen.findByLabelText('Date')

    expect(date).toHaveAttribute('min', '2030-06-15')
    expect(date).toHaveAttribute('max', '2030-07-06')
  })
})
