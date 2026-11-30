import { screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import { adminChecks, at, firebaseError, firebaseUser, ready, REFUSED, renderAdminSignIn, sdkEmail, server, signIn } from './adminSignInTestKit.jsx'

const STAFF_ERROR = 'This account does not have staff access.'

describe('F26 validation and failures', () => {
  it('F26-2: a failed access check for a signed-in user reports the failure, not a denial', async () => {
    server.adminError = REFUSED.firebaseUnavailable()
    const router = renderAdminSignIn({ initialUser: firebaseUser() })

    expect(await screen.findByRole('alert')).toHaveTextContent('Something went wrong. Please try again.')
    expect(screen.getByRole('alert')).not.toHaveTextContent(STAFF_ERROR)
    await at(router, '/admin/sign-in')
  })

  it('F26-4: an invalid email is reported on the email field and does not sign in', async () => {
    renderAdminSignIn()

    await signIn({ email: 'not-an-email' })

    expect(await screen.findByRole('alert')).toHaveTextContent('Enter a valid email.')
    expect(screen.getByLabelText('Email')).toHaveAttribute('aria-invalid', 'true')
    expect(sdkEmail).not.toHaveBeenCalled()
  })

  it('F26-4: an empty password is reported on the password field and does not sign in', async () => {
    renderAdminSignIn()

    await signIn({ password: '' })

    expect(await screen.findByRole('alert')).toHaveTextContent('Enter your password.')
    expect(screen.getByLabelText(/^Password/, { selector: 'input' })).toHaveAttribute('aria-invalid', 'true')
    expect(sdkEmail).not.toHaveBeenCalled()
  })

  it('F26-4: incorrect credentials are reported and the workspace does not open', async () => {
    sdkEmail.mockRejectedValue(firebaseError('auth/invalid-credential'))
    const router = renderAdminSignIn({ state: { from: '/admin/users' } })

    await signIn()

    expect(await screen.findByRole('alert')).toHaveTextContent('Email or password is incorrect.')
    await at(router, '/admin/sign-in')
    expect(adminChecks()).toBe(0)
  })

  it('F26-7: a failed access check after sign-in is reported and the form can be submitted again', async () => {
    server.adminError = REFUSED.firebaseUnavailable()
    const router = renderAdminSignIn({ state: { from: '/admin/users' } })

    await signIn()

    expect(await screen.findByRole('alert')).toHaveTextContent('Something went wrong. Please try again.')
    expect(screen.getByRole('alert')).not.toHaveTextContent(STAFF_ERROR)
    await at(router, '/admin/sign-in')
    await ready()
  })

  it('F26-7: a connection failure after sign-in is reported and the form can be submitted again', async () => {
    server.adminError = new TypeError('Failed to fetch')
    const router = renderAdminSignIn({ state: { from: '/admin/users' } })

    await signIn()

    expect(await screen.findByRole('alert')).toHaveTextContent('Network issue. Check your connection and try again.')
    await at(router, '/admin/sign-in')
    await ready()
  })
})
