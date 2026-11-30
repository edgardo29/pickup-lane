import { act, screen, waitFor } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { adminAccess, adminChecks, at, deferred, firebaseUser, http, renderAdminSignIn, server, signIn } from './adminSignInTestKit.jsx'

const FALLBACK = '/admin/review-cases'
const OUTCOME_ID = '00000000-0000-4000-8000-000000000262'
const PAYMENT_ID = '00000000-0000-4000-8000-000000000263'

describe('F26 return navigation', () => {
  it('F26-1: staff sign-in checks access and returns to the requested page with its query', async () => {
    const router = renderAdminSignIn({ state: { from: '/admin/users?role=admin' } })

    await signIn()

    await at(router, '/admin/users?role=admin')
    expect(vi.mocked(http)).toHaveBeenCalledWith('/admin/me', { headers: { Authorization: 'Bearer synthetic-synthetic-f26-staff' } })
  })

  it('F26 Section 3.1: a fresh sign-in runs one access check, which decides the result', async () => {
    server.adminAnswer = deferred()
    const router = renderAdminSignIn({ state: { from: '/admin/users' } })

    await signIn()
    // The account has loaded, so a second check would already have started.
    await screen.findByText('staff@example.test')
    await act(async () => {})
    expect(adminChecks()).toBe(1)

    await act(async () => server.adminAnswer.resolve(adminAccess()))
    await at(router, '/admin/users')
  })

  it('F26-2: a user already signed in as staff is redirected to an admin page after the access check', async () => {
    const router = renderAdminSignIn({ initialUser: firebaseUser() })

    await at(router, FALLBACK)
    expect(adminChecks()).toBeGreaterThan(0)
  })

  it('F26-6: a non-admin return destination is ignored for the fallback', async () => {
    const router = renderAdminSignIn({ state: { from: '/games' } })

    await signIn()

    await at(router, FALLBACK)
  })

  it('F26-6: the sign-in page as a return destination is ignored for the fallback', async () => {
    const router = renderAdminSignIn({ state: { from: '/admin/sign-in' } })

    await signIn()

    await at(router, FALLBACK)
  })

  it('F26-6: an admin address that is not a real admin page is ignored for the fallback', async () => {
    const router = renderAdminSignIn({ state: { from: '/admin/users/abc/unknown' } })

    await signIn()

    await at(router, FALLBACK)
  })

  it('F26-8: a direct request for Financial Outcome Detail opens that page after sign-in', async () => {
    const path = `/admin/money/financial-outcomes/${OUTCOME_ID}`
    const router = renderAdminSignIn({ state: { from: path } })

    await signIn()

    await at(router, path)
  })

  it('F26-9: a requested record page opens after sign-in and Admin Sign In loads no record', async () => {
    const path = `/admin/money/payments/${PAYMENT_ID}`
    const router = renderAdminSignIn({ state: { from: path } })

    await signIn()

    await at(router, path)
    await waitFor(() => expect(screen.getByRole('heading', { name: `Admin page ${path}` })).toBeInTheDocument())
    const requested = new Set(vi.mocked(http).mock.calls.map(([requestPath]) => requestPath))
    expect([...requested].sort()).toEqual(['/admin/me', '/auth/me'])
  })
})
