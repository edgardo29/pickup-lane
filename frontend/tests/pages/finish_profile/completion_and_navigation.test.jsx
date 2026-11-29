import { screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { expect, it } from 'vitest'
import { at, count, deferred, error, fill, firebaseAuth, GAME_PATH, http, openProfile, POST_PATH, renderSignup, save, sdkCreate, sdkGoogle, sdkSignOut, server, settle, unfinished } from './finishProfileTestKit.jsx'

it('F06-1: email identity and account are created once after valid details', async () => {
  const router = await openProfile(); expect(sdkCreate).not.toHaveBeenCalled(); expect(count('/auth/sync-user', 'POST')).toBe(0)
  await fill(); await save()
  expect([...server.accounts.values()].filter(Boolean)).toHaveLength(1)
  expect(sdkCreate).toHaveBeenCalledTimes(1); expect(server.identities.size).toBe(1)
  expect(server.accounts.size).toBe(1); expect(server.accounts.get(firebaseAuth.currentUser.uid)?.email).toBe('signup@example.test')
  expect(firebaseAuth.currentUser.emailVerified).toBe(false)
  expect(server.account).toMatchObject({ email_verified_at: null, hosting_status: 'not_eligible' })
  await at(router, '/games')
})
it.each([['Jordan', 'Player'], ['x'.repeat(100), 'y'.repeat(100)], ['😀'.repeat(100), '🎉'.repeat(100)]])('F06-1: email signup saves the entered profile (%s, %s)', async (first, last) => {
  const router = await openProfile(); await fill({ first, last }); await save(); await at(router, '/games')
  expect(server.account).toMatchObject({ first_name: first, last_name: last, date_of_birth: '1990-01-01' })
  expect(screen.getByLabelText('Current account')).toHaveTextContent('signup@example.test')
})
it.each([undefined, GAME_PATH])('F06-1: email completion uses its destination (%s)', async (from) => {
  const router = await openProfile('email', { from }); await fill(); await save(); await at(router, from || '/games')
})
it('F06-2: Google gains an app account without another Firebase identity', async () => {
  const router = await openProfile('google'); const uid = firebaseAuth.currentUser.uid
  expect(server.accounts.get(uid)).toBeNull()
  await fill(); await save()
  expect([...server.accounts.values()].filter(Boolean)).toHaveLength(1)
  expect(sdkGoogle).toHaveBeenCalledTimes(1); expect(sdkCreate).not.toHaveBeenCalled()
  expect(firebaseAuth.currentUser.uid).toBe(uid); expect(server.identities.size).toBe(1)
  expect(server.accounts.size).toBe(1); expect(server.accounts.get(uid)?.email).toBe('signup@example.test')
  await at(router, '/games')
})
it('F06-2: Google signup saves the entered profile', async () => {
  const router = await openProfile('google'); await fill(); await save(); await at(router, '/games')
  expect(server.account).toMatchObject({ first_name: 'Jordan', last_name: 'Player', date_of_birth: '1990-01-01' })
})
it.each([undefined, GAME_PATH])('F06-2: Google completion uses its destination (%s)', async (from) => {
  const router = await openProfile('google', { from }); await fill(); await save(); await at(router, from || '/games')
})
it('F06-10: an existing partial account saves without creating another identity', async () => {
  const router = await openProfile('restored', { existing: unfinished({ first_name: 'Saved' }) }); const id = server.account.id
  await fill(); await save(); await at(router, '/games')
  expect(server.account.id).toBe(id); expect(server.account.first_name).toBe('Jordan'); expect(sdkCreate).not.toHaveBeenCalled(); expect(count('/auth/sync-user', 'POST')).toBe(0)
})
it('F06-4: email Back returns without creating an identity', async () => {
  const router = await openProfile('email', { from: GAME_PATH }); await fill(); await userEvent.setup().click(screen.getByRole('button', { name: 'Back to create account' })); await at(router, '/create-account')
  expect(router.state.location.state.from).toBe(GAME_PATH); expect(sdkCreate).not.toHaveBeenCalled(); expect(server.account).toBeNull()
})
it('F06-4: Google Back waits for cleanup before returning', async () => {
  const router = await openProfile('google', { from: GAME_PATH }); const request = deferred(); server.delays['/auth/unfinished-account'] = request
  await userEvent.setup().click(screen.getByRole('button', { name: 'Back to create account' }))
  expect(router.state.location.pathname).toBe('/finish-profile'); expect(sdkSignOut).not.toHaveBeenCalled()
  await settle(request, undefined); await at(router, '/create-account')
  expect(router.state.location.state.from).toBe(GAME_PATH); expect(sdkSignOut).toHaveBeenCalledTimes(1)
})
it('F06-7: no signup context returns to Create Account', async () => {
  const router = renderSignup({ path: '/finish-profile', from: GAME_PATH }); await at(router, '/create-account'); expect(router.state.location.state.from).toBe(GAME_PATH)
  expect(sdkCreate).not.toHaveBeenCalled(); expect(count('/users/me', 'PATCH')).toBe(0)
})
it.each([GAME_PATH, POST_PATH])('F06-10: the sign-in destination waits for profile completion (%s)', async (from) => {
  server.account = unfinished(); const router = renderSignup({ path: '/sign-in', from }); const user = userEvent.setup()
  await user.click(await screen.findByRole('button', { name: 'Continue with Google' })); await at(router, '/finish-profile')
  expect(router.state.location.state.from).toBe(from)
  const request = deferred(); server.delays['/users/me'] = request
  await fill(); await save(); expect(router.state.location.pathname).toBe('/finish-profile')
  const saved = { ...server.account, first_name: 'Jordan', last_name: 'Player', date_of_birth: '1990-01-01' }
  await settle(request, saved); await at(router, from)
})
it.each([GAME_PATH, POST_PATH])('F06-1, F06-2, F06-10: an unavailable destination falls back (%s)', async (from) => {
  const router = await openProfile('restored', { from }); server.returnError = error('Not found.', 404); await fill(); await save(); await at(router, '/games')
})
it.each(['https://example.test/private', '//example.test/private', '/unknown'])('F06-1, F06-2: an unsupported destination falls back (%s)', async (from) => {
  const router = await openProfile('restored', { from }); await fill(); await save(); await at(router, '/games')
  expect(http.mock.calls.some(([path]) => path.includes('example.test'))).toBe(false)
})
