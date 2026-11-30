import { screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'
import { at, ready, renderAdminSignIn } from './adminSignInTestKit.jsx'

describe('F26 form controls', () => {
  it('F26 Section 3.1: the password visibility control shows and hides the password', async () => {
    const user = userEvent.setup()
    renderAdminSignIn()
    await ready()
    const password = screen.getByLabelText(/^Password/, { selector: 'input' })

    await user.click(screen.getByRole('button', { name: 'Show password' }))
    expect(password).toHaveAttribute('type', 'text')

    await user.click(screen.getByRole('button', { name: 'Hide password' }))
    expect(password).toHaveAttribute('type', 'password')
  })

  it('F26 Section 3.1: Forgot? opens the shared Forgot Password page', async () => {
    const user = userEvent.setup()
    const router = renderAdminSignIn()
    await ready()

    await user.click(screen.getByRole('link', { name: 'Forgot?' }))

    await at(router, '/forgot-password')
    expect(await screen.findByRole('heading', { name: 'Forgot Password?' })).toBeInTheDocument()
  })

  it('F26 Section 4.1: the page offers no Google sign-in and no account creation', async () => {
    renderAdminSignIn()
    await ready()

    expect(screen.queryByRole('button', { name: /google/i })).not.toBeInTheDocument()
    expect(screen.queryByRole('link', { name: /create account|sign up/i })).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /create account|sign up/i })).not.toBeInTheDocument()
  })
})
