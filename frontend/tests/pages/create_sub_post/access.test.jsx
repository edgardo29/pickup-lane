import { screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import {
  CREATE_POST, NOW, UID, fakePageApi, renderNeedASub, sentBody, signIn, signOut,
} from './createSubPostTestKit.jsx'

vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
  ...(await importOriginal()),
  apiRequest: vi.fn(),
}))
vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))
vi.mock('../../../src/components/app/AppNav.jsx', () => ({ default: () => null }))

const CREATE_PANEL = '/need-a-sub?panel=create'

beforeEach(() => {
  vi.useFakeTimers({ toFake: ['Date'] })
  vi.setSystemTime(new Date(NOW))
  window.localStorage.clear()
  fakePageApi()
})

afterEach(() => {
  vi.useRealTimers()
})

describe('Create Sub Post access', () => {
  it('F21-5: a signed-out visitor is asked to sign in, and Sign In returns to the create panel', async () => {
    const user = userEvent.setup()
    signOut()
    renderNeedASub(CREATE_PANEL)

    expect(screen.getByRole('heading', { name: 'Sign in to create a post' })).toBeInTheDocument()
    expect(screen.queryByRole('combobox', { name: 'Format' })).not.toBeInTheDocument()
    await user.click(screen.getByRole('link', { name: 'Sign In' }))

    expect(screen.getByRole('heading', { name: `Sign In, then ${CREATE_PANEL}` })).toBeInTheDocument()
  })

  it('F21-5: an unverified owner sees the verification requirement and Verify Email action instead of the form', async () => {
    signIn({ email_verified_at: null })
    renderNeedASub(CREATE_PANEL)

    expect(await screen.findByRole('heading', { name: 'Verify your email to continue.' })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Send verification email' })).toBeInTheDocument()
    expect(screen.queryByRole('combobox', { name: 'Format' })).not.toBeInTheDocument()
  })

  it('F21-12: after verifying, the entered post details are restored and the post publishes without another verification', async () => {
    const user = userEvent.setup()
    // The post the owner had entered when they asked for the verification email.
    window.localStorage.setItem(
      `pickup-lane:verification-form:${UID}:${CREATE_PANEL}`,
      JSON.stringify({
        userId: UID,
        destination: CREATE_PANEL,
        form: {
          date: '2026-06-18', startTime: '20:00', endTime: '22:00', formatLabel: '9v9',
          environment: 'indoor', skillLevel: 'advanced', gamePlayerGroup: 'women',
          locationName: 'Harrison Park', addressLine1: '1824 S Wood St', city: 'Chicago',
          state: 'IL', postalCode: '60608', neighborhood: '', priceDue: '', notes: '',
          positions: [{ position_label: 'goalkeeper', player_group: 'women', spots_needed: 1, sort_order: 0 }],
        },
      }),
    )
    signIn()
    renderNeedASub(`${CREATE_PANEL}&verification=return`)

    expect(await screen.findByRole('combobox', { name: 'Format' })).toHaveValue('9v9')
    expect(screen.getByRole('combobox', { name: 'Start time' })).toHaveValue('20:00')
    expect(screen.getByRole('combobox', { name: 'Player group' })).toHaveValue('women')
    await user.click(screen.getByRole('button', { name: /^Next: Subs/ }))
    await user.click(await screen.findByRole('button', { name: /^Next: Location/ }))
    await user.click(await screen.findByRole('button', { name: /^Next: Notes/ }))
    await user.click(await screen.findByRole('button', { name: /^Next: Review/ }))
    await user.click(await screen.findByRole('button', { name: /^Publish Post/ }))

    expect(await screen.findByRole('heading', { name: 'Sub Post Published' })).toBeInTheDocument()
    expect(sentBody(CREATE_POST)).toMatchObject({ format_label: '9v9', location_name: 'Harrison Park' })
  })

  it('F21-11: a suspended owner sees why they cannot post instead of the form', async () => {
    signIn({ account_status: 'suspended' })
    renderNeedASub(CREATE_PANEL)

    expect(screen.getByRole('heading', { name: "You can't create new posts" })).toBeInTheDocument()
    expect(screen.getByText(/Your existing posts stay as they are/)).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'View account status' })).toHaveAttribute('href', '/account-suspended')
    expect(screen.queryByRole('combobox', { name: 'Format' })).not.toBeInTheDocument()
  })
})
