import { act, fireEvent, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { expect, it } from 'vitest'
import { account, at, count, credentialWhenReady, deferred, emit, error, fill, firebaseAuth, firebaseError, firebaseUser, GAME_PATH, go, newEmailUser, openProfile, retained, save, sdkCreate, sdkSignOut, server, settle, unfinished } from './finishProfileTestKit.jsx'

it('F06-8: Firebase creation failure retains details and permits retry', async () => {
  const router = await openProfile(); sdkCreate.mockRejectedValueOnce(firebaseError('auth/network-request-failed'))
  await fill(); await save(); expect(await screen.findByRole('alert')).toHaveTextContent('Network issue.')
  retained(); expect(router.state.location.pathname).toBe('/finish-profile'); expect(count('/users/me', 'PATCH')).toBe(0)
  await save(); await at(router, '/games'); expect(server.account.first_name).toBe('Jordan')
})
it.each(['email', 'google'])('F06-8: a failed app sync retries the same Firebase identity (%s)', async (method) => {
  const router = await openProfile(method); server.syncError = error('Firebase authentication is unavailable.')
  await fill(); await save(); expect(await screen.findByRole('alert')).toHaveTextContent('Something went wrong.')
  const uid = firebaseAuth.currentUser.uid; retained(); expect(router.state.location.pathname).toBe('/finish-profile')
  server.syncError = null; await save(); await at(router, '/games')
  expect(firebaseAuth.currentUser.uid).toBe(uid); expect(sdkCreate).toHaveBeenCalledTimes(method === 'email' ? 1 : 0)
  expect(server.account.first_name).toBe('Jordan')
})
it.each(['email', 'google', 'restored'])('F06-8: a failed profile save retains details and permits retry (%s)', async (method) => {
  const router = await openProfile(method); server.profileError = error('Firebase authentication is unavailable.')
  await fill(); await save(); expect(await screen.findByRole('alert')).toHaveTextContent('Something went wrong.')
  retained(); expect(router.state.location.pathname).toBe('/finish-profile'); expect(server.account.date_of_birth).toBeNull()
  server.profileError = null; await save(); await at(router, '/games'); expect(server.account.date_of_birth).toBe('1990-01-01')
  expect(sdkCreate).toHaveBeenCalledTimes(method === 'email' ? 1 : 0)
})
it('F06-8: cleanup failure retains the account and permits retry', async () => {
  const router = await openProfile('google'); await fill(); server.cleanupError = error('Firebase could not clean up this sign-up. Please try again.', 502)
  const user = userEvent.setup(); await user.click(screen.getByRole('button', { name: 'Back to create account' }))
  expect(await screen.findByRole('alert')).toHaveTextContent('Could not cancel sign-up.')
  retained(); expect(router.state.location.pathname).toBe('/finish-profile'); expect(firebaseAuth.currentUser).not.toBeNull(); expect(sdkSignOut).not.toHaveBeenCalled()
  server.cleanupError = null; await user.click(screen.getByRole('button', { name: 'Back to create account' })); await at(router, '/create-account')
  expect(sdkSignOut).toHaveBeenCalledTimes(1); expect(count('/auth/unfinished-account', 'DELETE')).toBe(2)
})
it.each(['identity', 'sync', 'save', 'cleanup'])('F06-9: pending actions disable profile controls (%s)', async (kind) => {
  const router = await openProfile(kind === 'identity' ? 'email' : kind === 'sync' ? 'google' : 'restored'); await fill(); const request = deferred(); const path = kind === 'sync' ? '/auth/sync-user' : kind === 'cleanup' ? '/auth/unfinished-account' : '/users/me'
  if (kind === 'identity') sdkCreate.mockReturnValueOnce(credentialWhenReady(request)); else server.delays[path] = request
  if (kind !== 'cleanup') await save(); else await userEvent.setup().click(screen.getByRole('button', { name: 'Back to create account' }))
  for (const label of ['First Name', 'Last Name', 'Birth month', 'Birth day', 'Birth year']) expect(screen.getByLabelText(label)).toBeDisabled()
  expect(screen.getByRole('button', { name: 'Saving...' })).toBeDisabled(); expect(screen.getByRole('button', { name: 'Back to create account' })).toBeDisabled()
  await settle(request, kind === 'identity' ? { user: newEmailUser() } : kind === 'sync' ? account() : kind === 'save' ? account() : undefined); await at(router, kind === 'cleanup' ? '/create-account' : '/games')
})
it.each(['identity', 'sync', 'save', 'cleanup'])('F06-9: repeated actions start no overlapping request (%s)', async (kind) => {
  const router = await openProfile(kind === 'identity' ? 'email' : kind === 'sync' ? 'google' : 'restored'); await fill(); const request = deferred(); const path = kind === 'sync' ? '/auth/sync-user' : kind === 'cleanup' ? '/auth/unfinished-account' : '/users/me'; const method = kind === 'sync' ? 'POST' : kind === 'cleanup' ? 'DELETE' : 'PATCH'
  if (kind === 'identity') sdkCreate.mockReturnValueOnce(credentialWhenReady(request)); else server.delays[path] = request
  if (kind !== 'cleanup') { await save(); await act(async () => fireEvent.submit(screen.getByRole('button', { name: 'Saving...' }).closest('form'))) }
  else { const back = screen.getByRole('button', { name: 'Back to create account' }); await userEvent.setup().click(back); await act(async () => { fireEvent.click(back); fireEvent.submit(screen.getByRole('button', { name: 'Saving...' }).closest('form')) }) }
  if (kind === 'identity') expect(sdkCreate).toHaveBeenCalledTimes(1)
  else expect(count(path, method)).toBe(1)
  expect(count(kind === 'cleanup' ? '/users/me' : '/auth/unfinished-account', kind === 'cleanup' ? 'PATCH' : 'DELETE')).toBe(0)
  await settle(request, kind === 'identity' ? { user: newEmailUser() } : kind === 'sync' ? account() : kind === 'save' ? account() : undefined); await at(router, kind === 'cleanup' ? '/create-account' : '/games')
})
it.each(['identity', 'sync', 'save'].flatMap((stage) => ['leave', 'switch'].flatMap((next) => ['success', 'failure'].map((outcome) => [stage, next, outcome]))))('F06-8, F06-10: late completion cannot affect the current page or account (%s, %s, %s)', async (stage, next, outcome) => {
  const router = await openProfile(stage === 'identity' ? 'email' : stage === 'sync' ? 'google' : 'restored')
  const request = deferred()
  if (stage === 'identity') sdkCreate.mockReturnValueOnce(credentialWhenReady(request))
  else server.delays[stage === 'sync' ? '/auth/sync-user' : '/users/me'] = request
  await fill(); await save()
  await waitFor(() => stage === 'identity' ? expect(sdkCreate).toHaveBeenCalledTimes(1) : expect(count(stage === 'sync' ? '/auth/sync-user' : '/users/me', stage === 'sync' ? 'POST' : 'PATCH')).toBe(1))
  if (next === 'switch') {
    server.accounts.set('synthetic-second', account({ id: '00000000-0000-4000-8000-000000000099', email: 'second@example.test', first_name: 'Second', last_name: 'Account', date_of_birth: null }))
    await emit({ ...firebaseUser('synthetic-second'), email: 'second@example.test' })
    await waitFor(() => expect(screen.getByLabelText('Current account')).toHaveTextContent('second@example.test'))
  }
  if (next === 'switch') await fill({ first: 'Second draft', birthday: '1991-02-03' })
  if (next === 'leave') await go(router, '/profile')
  await settle(request, outcome === 'failure' ? error('Firebase authentication is unavailable.') : stage === 'identity' ? { user: newEmailUser() } : account(), outcome === 'failure')
  expect(router.state.location.pathname).toBe(next === 'leave' ? '/profile' : '/finish-profile'); expect(screen.queryByRole('alert')).not.toBeInTheDocument()
  if (next === 'switch') expect(screen.getByLabelText('First Name')).toHaveValue('Second draft')
  if (next === 'switch') { expect(screen.getByLabelText('Current account')).toHaveTextContent('second@example.test'); expect(firebaseAuth.currentUser.uid).toBe('synthetic-second') }
  if (stage === 'identity') expect(count('/auth/sync-user', 'POST')).toBe(0)
})
it.each(['create', 'save', 'cleanup'])('F06-8: operational failures are announced (%s)', async (stage) => {
  const router = await openProfile(stage === 'create' ? 'email' : 'restored'); await fill()
  if (stage === 'create') sdkCreate.mockRejectedValueOnce(firebaseError('auth/network-request-failed'))
  if (stage === 'save') server.profileError = error('Firebase authentication is unavailable.')
  if (stage === 'cleanup') { server.cleanupError = error('Firebase could not clean up this sign-up. Please try again.', 502); await userEvent.setup().click(screen.getByRole('button', { name: 'Back to create account' })) }
  else await save()
  expect(await screen.findByRole('alert')).toBeInTheDocument(); expect(router.state.location.pathname).toBe('/finish-profile')
})
it.each(['request', 'sign-out'].flatMap((stage) => ['leave', 'switch'].flatMap((next) => ['success', 'failure'].map((outcome) => [stage, next, outcome]))))('F06-8: late Back cleanup cannot affect the current page or account (%s, %s, %s)', async (stage, next, outcome) => {
  const router = await openProfile('google', { from: GAME_PATH })
  const request = deferred()
  if (stage === 'request') server.delays['/auth/unfinished-account'] = request
  else {
    sdkSignOut.mockImplementationOnce(async () => {
      // Firebase notifies signed-out observers before its promise finishes.
      await emit(null)
      return request.promise
    })
  }
  await userEvent.setup().click(screen.getByRole('button', { name: 'Back to create account' }))
  if (stage === 'sign-out') await waitFor(() => expect(sdkSignOut).toHaveBeenCalledTimes(1))
  if (next === 'switch') {
    server.accounts.set('synthetic-second', account({ id: '00000000-0000-4000-8000-000000000099', email: 'second@example.test', first_name: 'Second', last_name: 'Account', date_of_birth: null }))
    await emit({ ...firebaseUser('synthetic-second'), email: 'second@example.test' })
    await waitFor(() => expect(screen.getByLabelText('Current account')).toHaveTextContent('second@example.test'))
    await fill({ first: 'Second draft', birthday: '1991-02-03' })
  } else await go(router, '/profile')
  await settle(request, outcome === 'failure' ? error('Firebase could not clean up this sign-up. Please try again.', 502) : undefined, outcome === 'failure')
  if (next === 'switch') {
    expect(screen.getByLabelText('Current account')).toHaveTextContent('second@example.test')
    expect(firebaseAuth.currentUser.uid).toBe('synthetic-second')
  }
  expect(router.state.location.pathname).toBe(next === 'leave' ? '/profile' : '/finish-profile')
  expect(screen.queryByRole('alert')).not.toBeInTheDocument()
  if (next === 'switch') expect(screen.getByLabelText('First Name')).toHaveValue('Second draft')
  if (stage === 'request' && next === 'switch') expect(sdkSignOut).not.toHaveBeenCalled()
})

it.each(['validation', 'save', 'cleanup'])('F06-5, F06-8: switching accounts clears previous feedback (%s)', async (failure) => {
  const router = await openProfile('restored')
  await fill({ first: failure === 'validation' ? '' : 'Jordan' })
  if (failure === 'save') server.profileError = error('Firebase authentication is unavailable.')
  if (failure === 'cleanup') {
    server.cleanupError = error('Firebase could not clean up this sign-up. Please try again.', 502)
    await userEvent.setup().click(screen.getByRole('button', { name: 'Back to create account' }))
  } else await save()
  expect(await screen.findByRole('alert')).toBeInTheDocument()
  await waitFor(() => expect(screen.getByLabelText('First Name')).toBeEnabled())
  server.accounts.set('synthetic-second', unfinished({ email: 'second@example.test', first_name: 'Second' }))
  await emit({ ...firebaseUser('synthetic-second'), email: 'second@example.test' })
  await waitFor(() => expect(screen.getByLabelText('Current account')).toHaveTextContent('second@example.test'))
  expect(router.state.location.pathname).toBe('/finish-profile')
  expect(screen.queryByRole('alert')).not.toBeInTheDocument()
  for (const label of ['First Name', 'Last Name', 'Birth month', 'Birth day', 'Birth year']) {
    expect(screen.getByLabelText(label)).not.toHaveAttribute('aria-invalid', 'true')
  }
  expect(screen.getByLabelText('First Name')).toHaveValue('Second')
})
