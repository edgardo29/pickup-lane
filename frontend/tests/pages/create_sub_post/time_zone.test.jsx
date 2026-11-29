import { screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import {
  CREATE_POST, fakePageApi, openCreatePanel, reachReview, sentBody, signIn,
} from './createSubPostTestKit.jsx'

vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
  ...(await importOriginal()),
  apiRequest: vi.fn(),
}))
vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))
vi.mock('../../../src/components/app/AppNav.jsx', () => ({ default: () => null }))

const deviceTimeZone = process.env.TZ

beforeEach(() => {
  signIn()
  fakePageApi()
  // The owner's device is in Tokyo, 14 hours ahead of Chicago in June.
  process.env.TZ = 'Asia/Tokyo'
  vi.useFakeTimers({ toFake: ['Date'] })
})

afterEach(() => {
  vi.useRealTimers()
  process.env.TZ = deviceTimeZone
})

describe('Create Sub Post time zone', () => {
  it('F21-13: on a device in another time zone, the typed date and times are published as the market local date and times', async () => {
    // Noon on June 15 in Chicago.
    vi.setSystemTime(new Date('2026-06-15T17:00:00Z'))
    const user = userEvent.setup()
    await openCreatePanel(user)
    expect(screen.getByLabelText('Date')).toHaveValue('2026-06-18')
    await reachReview(user)

    await user.click(screen.getByRole('button', { name: /^Publish Post/ }))
    await screen.findByRole('heading', { name: 'Sub Post Published' })

    // 7 PM and 9 PM on June 18 in Chicago (UTC-5 in June), not in Tokyo.
    expect(sentBody(CREATE_POST)).toMatchObject({
      starts_at: '2026-06-19T00:00:00.000Z',
      ends_at: '2026-06-19T02:00:00.000Z',
      timezone: 'America/Chicago',
    })
  })

  it("F21-13: on a device whose calendar is already on the next day, the date control's today and limit follow the market calendar", async () => {
    // 11:30 PM on June 15 in Chicago, already 1:30 PM on June 16 in Tokyo.
    vi.setSystemTime(new Date('2026-06-16T04:30:00Z'))
    const user = userEvent.setup()

    await openCreatePanel(user)

    const date = screen.getByLabelText('Date')
    expect(date).toHaveAttribute('min', '2026-06-15')
    expect(date).toHaveAttribute('max', '2026-06-29')
  })
})
