import { act, fireEvent, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { expect, it, vi } from 'vitest'
import { at, confirmIdentity, count, error, fillPassword, openDelete, openPassword, ready, renderProfile,
  sdkLink, sdkReauth, sdkSignOut, server, submitDelete } from './profileTestKit.jsx'

it('F12-6: confirmed matching passwords link to the current Google account', async () => {
  renderProfile(); await openPassword(); await fillPassword()
  await userEvent.setup().click(screen.getByRole('button',{name:'Add password',exact:true}))
  expect(sdkLink).not.toHaveBeenCalled()
  await confirmIdentity()
  expect(await screen.findByText('Password added.')).toBeInTheDocument()
  expect(sdkLink).toHaveBeenCalledTimes(1)
  expect(sdkLink.mock.calls[0][0].uid).toBe('f12-owner')
  expect(sdkLink.mock.calls[0][0].providerData.map(x=>x.providerId)).toContain('password')
})
it.each([['short','short'],['abcdefgh','abcdefgh'],['Password!12','Different!12']])('F12-12: an invalid password pair blocks linking (%s)', async (password,confirm) => {
  renderProfile(); await openPassword(); await fillPassword(password,confirm)
  await userEvent.setup().click(screen.getByRole('button',{name:'Add password',exact:true}))
  expect(screen.getByRole('alert')).toHaveTextContent(password===confirm?/Password must/:/Passwords do not match/)
  expect(sdkLink).not.toHaveBeenCalled(); expect(sdkReauth).not.toHaveBeenCalled()
})
it.each(['cancel','failure'])('F12-13: declined or failed confirmation cannot add a password (%s)', async (outcome) => {
  if(outcome==='failure') vi.mocked(sdkReauth).mockRejectedValue(Object.assign(new Error('Confirmation failed.'),{code:'auth/wrong-password'}))
  renderProfile(); await openPassword(); await fillPassword(); const user=userEvent.setup()
  await user.click(screen.getByRole('button',{name:'Add password',exact:true}))
  if(outcome==='cancel') await user.click(await screen.findByRole('button',{name:'Cancel',exact:true}))
  else await confirmIdentity()
  expect(sdkLink).not.toHaveBeenCalled(); expect(screen.queryByText('Password added.')).not.toBeInTheDocument()
})
it('F12-11: failed password linking remains recoverable', async () => {
  vi.mocked(sdkLink).mockRejectedValueOnce(Object.assign(new Error('Link failed.'),{code:'auth/network-request-failed'}))
  renderProfile(); await openPassword(); await fillPassword(); const user=userEvent.setup()
  await user.click(screen.getByRole('button',{name:'Add password',exact:true})); await confirmIdentity()
  expect(await screen.findByText('Network issue. Check your connection and try again.')).toBeInTheDocument(); expect(screen.queryByText('Password added.')).not.toBeInTheDocument()
  await user.click(screen.getByRole('button',{name:'Add password',exact:true})); await confirmIdentity()
  expect(await screen.findByText('Password added.')).toBeInTheDocument()
})
it('F12-7: Log Out returns to Landing after sign-out', async () => {
  const router=renderProfile(); await ready(); await userEvent.setup().click(screen.getByRole('button',{name:/Log Out/}))
  await at(router,'/'); expect(sdkSignOut).toHaveBeenCalledTimes(1)
  expect(screen.getByLabelText('Current account')).toHaveTextContent('Signed out')
})
it('F12-7: successful deletion signs out and opens Landing', async () => {
  server.recent=true
  const router=renderProfile(); await openDelete()
  vi.useFakeTimers({toFake:['setTimeout','clearTimeout']})
  await act(async()=>fireEvent.click(screen.getByRole('button',{name:'Delete account',exact:true})))
  await act(async()=>vi.advanceTimersByTimeAsync(1200)); vi.useRealTimers()
  await at(router,'/'); expect(sdkSignOut).toHaveBeenCalledTimes(1)
  expect(screen.getByLabelText('Current account')).toHaveTextContent('Signed out')
})
it('F12-14: deletion needs its typed confirmation', async () => {
  renderProfile(); await openDelete('wrong'); expect(screen.getByRole('button',{name:'Delete account',exact:true})).toBeDisabled()
  expect(count('/auth/account','DELETE')).toBe(0)
})
it('F12-14: cancelling deletion leaves the account intact', async () => {
  renderProfile(); await openDelete(); await userEvent.setup().click(screen.getByRole('button',{name:'Back',exact:true}))
  expect(screen.queryByRole('dialog')).not.toBeInTheDocument(); expect(count('/auth/account','DELETE')).toBe(0)
  expect(server.accounts.get('f12-owner').account_status).toBe('active'); expect(sdkSignOut).not.toHaveBeenCalled()
})
it.each(['cancel','failure'])('F12-14: declined or failed confirmation preserves the account (%s)', async (outcome) => {
  if(outcome==='failure') vi.mocked(sdkReauth).mockRejectedValue(Object.assign(new Error('Confirmation failed.'),{code:'auth/wrong-password'}))
  renderProfile(); await openDelete(); await submitDelete()
  if(outcome==='cancel') await userEvent.setup().click(await screen.findByRole('button',{name:'Cancel',exact:true})); else await confirmIdentity()
  expect(count('/auth/account','DELETE')).toBe(1)
  expect(server.accounts.get('f12-owner').account_status).toBe('active'); expect(sdkSignOut).not.toHaveBeenCalled()
})
it('F12-11, F12-14: failed deletion does not sign out or claim success', async () => {
  server.recent=true; server.overrides['DELETE /auth/account']=error('Deletion failed.')
  const router=renderProfile(); await openDelete(); await submitDelete()
  expect(await screen.findByText('Deletion failed.')).toBeInTheDocument()
  expect(screen.queryByText('Account deleted successfully!')).not.toBeInTheDocument()
  expect(sdkSignOut).not.toHaveBeenCalled(); expect(router.state.location.pathname).toBe('/profile')
})
it('F12-15: last-admin refusal keeps the account signed in', async () => {
  server.recent=true; server.overrides['DELETE /auth/account']=error('The last active admin cannot be deleted.',409)
  renderProfile(); await openDelete(); await submitDelete()
  expect(await screen.findByText('The last active admin cannot be deleted.')).toBeInTheDocument()
  expect(screen.getByLabelText('Current account')).toHaveTextContent('jordan@example.test'); expect(sdkSignOut).not.toHaveBeenCalled()
})
it('F12-11: failed Log Out shows an error without leaving Profile', async () => {
  vi.mocked(sdkSignOut).mockRejectedValue(new Error('Sign-out failed.'))
  const router=renderProfile(); await ready(); await userEvent.setup().click(screen.getByRole('button',{name:/Log Out/}))
  expect(await screen.findByRole('alert')).toHaveTextContent('Sign-out failed.')
  expect(router.state.location.pathname).toBe('/profile'); expect(screen.getByLabelText('Current account')).toHaveTextContent('jordan@example.test')
})

it('F12-7, F26-5: denied staff sign-in clears the account authenticated by that attempt', async () => {
  server.overrides['GET /admin/me'] = error('Admin access required.', 403)
  const router = renderProfile({ path: '/admin/sign-in', user: null })
  const user = userEvent.setup()
  await user.type(screen.getByLabelText('Email'), 'jordan@example.test')
  await user.type(screen.getByLabelText(/^Password/), 'Password!12')
  await user.click(screen.getByRole('button', { name: 'Sign In', exact: true }))
  expect(await screen.findByRole('alert')).toHaveTextContent('This account does not have staff access.')
  expect(sdkSignOut).toHaveBeenCalledTimes(1)
  expect(screen.getByLabelText('Current account')).toHaveTextContent('Signed out')
  expect(router.state.location.pathname).toBe('/admin/sign-in')
})


it('F12-7, F12-11: sign-out failure after deletion retries only sign-out', async () => {
  server.recent = true
  vi.mocked(sdkSignOut).mockRejectedValueOnce(new Error('Sign-out failed.'))
  const router = renderProfile(); await openDelete(); await submitDelete()
  expect(await screen.findByRole('alert')).toHaveTextContent(/account was deleted.*sign-out failed/i)
  expect(screen.getByText('Account deleted successfully!')).toHaveAttribute('role', 'status')
  expect(screen.queryByRole('button', { name: 'Delete account', exact: true })).not.toBeInTheDocument()
  expect(count('/auth/account', 'DELETE')).toBe(1)
  await userEvent.setup().click(screen.getByRole('button', { name: 'Retry sign-out' }))
  await at(router, '/')
  expect(sdkSignOut).toHaveBeenCalledTimes(2)
  expect(count('/auth/account', 'DELETE')).toBe(1)
  expect(screen.getByLabelText('Current account')).toHaveTextContent('Signed out')
})
