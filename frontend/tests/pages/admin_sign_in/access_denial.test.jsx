import { act, screen, waitFor } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import { account, adminChecks, at, firebaseUser, REFUSED, renderAdminSignIn, server, signIn } from './adminSignInTestKit.jsx'

const STAFF_ERROR = 'This account does not have staff access.'

describe('F26 staff access denial', () => {
  it('F26-3: a signed-in player who opens an admin page arrives with the staff-access error', async () => {
    server.account = account({ role: 'player' })
    server.adminError = REFUSED.player()
    const router = renderAdminSignIn({ path: '/admin/users', initialUser: firebaseUser() })

    await at(router, '/admin/sign-in')
    expect(await screen.findByRole('alert')).toHaveTextContent(STAFF_ERROR)
  })

  it('F26-3: arriving after an access denial shows no protected workspace content', async () => {
    server.account = account({ role: 'player' })
    server.adminError = REFUSED.player()
    renderAdminSignIn({ path: '/admin/users', initialUser: firebaseUser() })

    // Check as soon as the admin page's access check has answered.
    await waitFor(() => expect(adminChecks()).toBeGreaterThan(0))
    await act(async () => {})
    expect(screen.queryByRole('link', { name: 'Review Cases' })).not.toBeInTheDocument()
    expect(screen.queryByRole('heading', { name: /^Admin page/ })).not.toBeInTheDocument()
  })

  it('F26-5: a valid player account is denied with the staff-access error and no admin page opens', async () => {
    server.account = account({ role: 'player' })
    server.adminError = REFUSED.player()
    const router = renderAdminSignIn({ state: { from: '/admin/users' } })

    await signIn()

    expect(await screen.findByRole('alert')).toHaveTextContent(STAFF_ERROR)
    await at(router, '/admin/sign-in')
  })

  it('F26-5: a suspended staff account is denied with the staff-access error and no admin page opens', async () => {
    server.account = account({ account_status: 'suspended' })
    server.adminError = REFUSED.suspended()
    const router = renderAdminSignIn({ state: { from: '/admin/users' } })

    await signIn()

    expect(await screen.findByRole('alert')).toHaveTextContent(STAFF_ERROR)
    await at(router, '/admin/sign-in')
  })

  it('F26-5: a staff account pending deletion is denied with the staff-access error and no admin page opens', async () => {
    // The backend no longer finds an account pending deletion.
    server.account = null
    server.adminError = REFUSED.pendingDeletion()
    const router = renderAdminSignIn({ state: { from: '/admin/users' } })

    await signIn()

    expect(await screen.findByRole('alert')).toHaveTextContent(STAFF_ERROR)
    await at(router, '/admin/sign-in')
  })

  it('F26-5: an unverified staff account is denied with the staff-access error and no admin page opens', async () => {
    server.account = account({ email_verified_at: null })
    server.adminError = REFUSED.unverified()
    const router = renderAdminSignIn({ state: { from: '/admin/users' } })

    await signIn()

    expect(await screen.findByRole('alert')).toHaveTextContent(STAFF_ERROR)
    await at(router, '/admin/sign-in')
  })
})
