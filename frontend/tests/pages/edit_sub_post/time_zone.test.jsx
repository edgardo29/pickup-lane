import { screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import {
  SAVE_POST, fakePageApi, goToReview, post, renderEditSubPost, sentBody, signIn,
} from './editSubPostTestKit.jsx'

vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
  ...(await importOriginal()),
  apiRequest: vi.fn(),
}))
vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))
vi.mock('../../../src/components/app/AppNav.jsx', () => ({ default: () => null }))

const deviceTimeZone = process.env.TZ

beforeEach(() => {
  signIn()
  // The owner's device is in Tokyo, 14 hours ahead of Chicago in June.
  process.env.TZ = 'Asia/Tokyo'
  vi.useFakeTimers({ toFake: ['Date'] })
  // Noon on June 15 in Chicago.
  vi.setSystemTime(new Date('2026-06-15T17:00:00Z'))
})

afterEach(() => {
  vi.useRealTimers()
  process.env.TZ = deviceTimeZone
})

describe('Edit Sub Post time zone', () => {
  it("F24-15: on a device in another time zone, the form shows the post's local date and times, and an unchanged save keeps them", async () => {
    const user = userEvent.setup()
    // 7 PM to 9 PM on June 18 in Chicago.
    fakePageApi(post({ starts_at: '2026-06-19T00:00:00Z', ends_at: '2026-06-19T02:00:00Z' }))
    renderEditSubPost()

    expect(await screen.findByLabelText('Date')).toHaveValue('2026-06-18')
    expect(screen.getByRole('combobox', { name: 'Start time' })).toHaveValue('19:00')
    expect(screen.getByRole('combobox', { name: 'End time' })).toHaveValue('21:00')
    await goToReview(user)
    await user.click(screen.getByRole('button', { name: /^Save Changes/ }))
    await screen.findByRole('heading', { name: 'Post Detail' })

    expect(sentBody(SAVE_POST)).toMatchObject({
      starts_at: '2026-06-19T00:00:00.000Z',
      ends_at: '2026-06-19T02:00:00.000Z',
    })
  })
})
