import { screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import {
  fakePageApi, renderCreateGame, signIn, signOut, UID,
} from './createGameTestKit.jsx'

vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
  ...(await importOriginal()),
  apiRequest: vi.fn(),
}))
vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))
vi.mock('../../../src/components/app/AppNav.jsx', () => ({ default: () => null }))
vi.mock('../../../src/components/BrowseAppNav.jsx', () => ({ default: () => null }))
vi.mock('../../../src/lib/stripe.js', () => ({ stripePromise: Promise.resolve(null) }))

beforeEach(() => {
  window.localStorage.clear()
  fakePageApi()
})

describe('Create Game access', () => {
  it('F14-6: a signed-out visitor is sent to Sign In', async () => {
    signOut()
    const router = renderCreateGame()

    expect(await screen.findByRole('heading', { name: 'Sign In' })).toBeInTheDocument()
    expect(router.state.location.pathname).toBe('/sign-in')
  })

  it('F14-6: an unverified host sees the verification path instead of the form', async () => {
    signIn({ email_verified_at: null })
    renderCreateGame()

    expect(await screen.findByRole('heading', { name: 'Verify your email to continue.' })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Send verification email' })).toBeInTheDocument()
    expect(screen.queryByRole('combobox', { name: 'Format' })).not.toBeInTheDocument()
  })

  it('F14-6: a host whose hosting is restricted sees why and is not offered the form', async () => {
    signIn({ hosting_status: 'restricted' })
    renderCreateGame()

    expect(await screen.findByRole('heading', { name: 'Hosting is restricted' })).toBeInTheDocument()
    expect(screen.getByText(/can't publish a new community game/)).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Go to My Games' })).toHaveAttribute('href', '/my-games')
    expect(screen.queryByRole('combobox', { name: 'Format' })).not.toBeInTheDocument()
  })

  it('F14-6: a suspended host is sent to Account Suspended', async () => {
    signIn({ account_status: 'suspended' })
    const router = renderCreateGame()

    expect(await screen.findByRole('heading', { name: 'Account Suspended' })).toBeInTheDocument()
    expect(router.state.location.pathname).toBe('/account-suspended')
  })

  it('F14-16: an unverified host can request another verification email that returns to Create Game', async () => {
    const user = userEvent.setup()
    const auth = signIn({ email_verified_at: null })
    renderCreateGame()

    await user.click(await screen.findByRole('button', { name: 'Send verification email' }))

    expect(auth.sendCurrentUserVerificationEmail).toHaveBeenCalledTimes(1)
    expect(auth.sendCurrentUserVerificationEmail.mock.calls[0]).toContain('/create-game')
    expect(await screen.findByRole('heading', { name: 'Check your email to continue.' })).toBeInTheDocument()
  })

  it('F14-16: a verified return restores the entered form without another sign-in', async () => {
    // The form the host had entered when they asked for the verification email.
    window.localStorage.setItem(
      `pickup-lane:verification-form:${UID}:/create-game`,
      JSON.stringify({
        userId: UID,
        destination: '/create-game',
        form: {
          date: '2030-06-20', startTime: '20:00', endTime: '22:00', format: '9v9',
          gamePlayerGroup: 'women', skillLevel: 'advanced', environment: 'indoor',
          totalSpots: 18, price: 0, venueName: '', street: '', city: '', state: '', zip: '',
          neighborhood: '', parkingNote: '', gameNotes: '', hostRules: '',
          paymentMethods: [{ type: 'none', value: '' }],
        },
      }),
    )
    signIn()
    const router = renderCreateGame('/create-game?verification=return')

    expect(await screen.findByRole('combobox', { name: 'Format' })).toHaveValue('9v9')
    expect(screen.getByRole('combobox', { name: 'Start time' })).toHaveValue('20:00')
    expect(screen.getByRole('combobox', { name: 'Player group' })).toHaveValue('women')
    expect(screen.getByRole('combobox', { name: 'Total spots' })).toHaveValue('18')
    expect(router.state.location.pathname).toBe('/create-game')
  })
})
