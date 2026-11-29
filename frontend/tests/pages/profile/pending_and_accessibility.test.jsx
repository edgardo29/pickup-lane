import { act, fireEvent, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { expect, it, vi } from 'vitest'
import { account, addSecondAccount, confirmIdentity, count, deferred, emit, error, fillEdit,
  fillPassword, firebaseAuth, go, openDelete, openEdit, openNotifications, openPassword, ready, renderProfile,
  sdkLink, sdkReauth, sdkSignOut, server, settings, settle, submitDelete, submitEdit } from './profileTestKit.jsx'

it('F12-11: switching accounts discards an old load', async () => {
  const gate=deferred()
  server.overrides['GET /users/me']=({uid})=>uid==='f12-owner'?gate.promise:server.accounts.get(uid)
  renderProfile(); await waitFor(()=>expect(count('/users/me')).toBe(1))
  await emit(addSecondAccount()); await screen.findAllByRole('heading',{name:'Second Player'})
  await settle(gate,account({first_name:'Obsolete'}))
  expect(screen.queryByRole('heading',{name:'Obsolete Player'})).not.toBeInTheDocument()
  expect(screen.getByRole('heading',{name:'Second Player'})).toBeInTheDocument()
})

async function startPending(kind,gate) {
  if(kind==='profile') { server.overrides['PATCH /users/me']=()=>gate.promise; await openEdit(); await fillEdit(); fireEvent.submit(screen.getByRole('button',{name:'Save changes'}).closest('form')) }
  else if(kind==='preference') { server.overrides['PATCH /user-settings/me']=()=>gate.promise; await openNotifications(); fireEvent.submit(screen.getByRole('button',{name:'Save',exact:true}).closest('form')) }
  else if(kind==='password') { vi.mocked(sdkLink).mockImplementation(()=>gate.promise); await openPassword(); await fillPassword(); await userEvent.setup().click(screen.getByRole('button',{name:'Add password',exact:true})); await confirmIdentity() }
  else { server.recent=true; server.overrides['DELETE /auth/account']=()=>gate.promise; await openDelete(); await submitDelete() }
}
function pendingForm(kind) { return screen.getByRole('dialog',{name:({profile:'Edit profile',preference:'Notifications',password:'Add password',deletion:'Delete account'})[kind]}).querySelector('form') }
it.each(['profile','preference','password','deletion'])('F12-11: pending actions cannot start a duplicate operation (%s)', async (kind) => {
  const gate=deferred(); renderProfile(); await startPending(kind,gate)
  const route=({profile:'/users/me',preference:'/user-settings/me',deletion:'/auth/account'})[kind]
  if(route) await waitFor(()=>expect(count(route,kind==='deletion'?'DELETE':'PATCH')).toBe(1)); else await waitFor(()=>expect(sdkLink).toHaveBeenCalledTimes(1))
  fireEvent.submit(pendingForm(kind)); fireEvent.submit(pendingForm(kind)); await act(async()=>{})
  if(route) expect(count(route,kind==='deletion'?'DELETE':'PATCH')).toBe(1)
  else { expect(sdkLink).toHaveBeenCalledTimes(1); expect(screen.queryByRole('dialog',{name:'Confirm identity'})).not.toBeInTheDocument() }
  await settle(gate,error('Pending request failed.'),true)
})

it.each(['profile','preference'].flatMap(kind=>['leave','switch'].flatMap(next=>[false,true].map(failed=>[kind,next,failed]))))('F12-11: a late save cannot change the current page or account (%s, %s, failure=%s)', async (kind,next,failed) => {
  const gate=deferred(); const path=kind==='profile'?'/profile/edit':'/profile'
  const router=renderProfile({path}); await ready()
  const route=kind==='profile'?'/users/me':'/user-settings/me'; server.overrides[`PATCH ${route}`]=()=>gate.promise
  if(kind==='profile') { await screen.findByRole('dialog',{name:'Edit profile'}); await fillEdit(); await submitEdit() }
  else { await openNotifications(); await userEvent.setup().click(screen.getByRole('button',{name:'Save',exact:true})) }
  await waitFor(()=>expect(count(route,'PATCH')).toBe(1))
  if(next==='leave') await go(router,'/elsewhere')
  else { await emit(addSecondAccount()); await screen.findAllByRole('heading',{name:'Second Player'}); if(kind==='profile') await fillEdit({'First name':'Second draft'}) }
  await settle(gate,failed?error('Obsolete save failed.'):kind==='profile'?account({first_name:'Obsolete'}):settings({email_notifications_enabled:true}),failed)
  expect(router.state.location.pathname).toBe(next==='leave'?'/elsewhere':path)
  expect(screen.queryByText('Obsolete save failed.')).not.toBeInTheDocument()
  if(next==='switch') { expect(screen.getByLabelText('Current account')).toHaveTextContent('second@example.test'); if(kind==='profile') expect(screen.getByLabelText('First name')).toHaveValue('Second draft') }
})
it.each(['confirmation','link'].flatMap(stage=>['leave','switch'].map(next=>[stage,next])))('F12-13: late password work cannot affect the current account (%s, %s)', async (stage,next) => {
  const gate=deferred(); if(stage==='confirmation') vi.mocked(sdkReauth).mockImplementation(()=>gate.promise); else vi.mocked(sdkLink).mockImplementation(()=>gate.promise)
  const router=renderProfile(); await openPassword(); await fillPassword(); await userEvent.setup().click(screen.getByRole('button',{name:'Add password',exact:true})); await confirmIdentity()
  if(stage==='link') await waitFor(()=>expect(sdkLink).toHaveBeenCalledTimes(1))
  if(next==='leave') await go(router,'/elsewhere'); else { await emit(addSecondAccount()); await ready() }
  await settle(gate,{user:firebaseAuth.currentUser})
  expect(router.state.location.pathname).toBe(next==='leave'?'/elsewhere':'/profile')
  expect(screen.queryByText('Password added.')).not.toBeInTheDocument()
  if(stage==='confirmation') expect(sdkLink).not.toHaveBeenCalled()
  if(next==='switch') expect(screen.getByLabelText('Current account')).toHaveTextContent('second@example.test')
})
it.each(['request','sign-out'].flatMap(stage=>['leave','switch'].map(next=>[stage,next])))('F12-14: late deletion cannot sign out a newer account or navigate another page (%s, %s)', async (stage,next) => {
  const gate=deferred(); server.recent=true
  if(stage==='request') server.overrides['DELETE /auth/account']=()=>gate.promise; else vi.mocked(sdkSignOut).mockImplementation(()=>gate.promise)
  const router=renderProfile(); await openDelete(); vi.useFakeTimers({toFake:['setTimeout','clearTimeout']})
  await act(async()=>fireEvent.click(screen.getByRole('button',{name:'Delete account',exact:true})))
  await act(async()=>vi.advanceTimersByTimeAsync(1200)); vi.useRealTimers()
  if(stage==='sign-out') expect(sdkSignOut).toHaveBeenCalledTimes(1)
  if(next==='leave') await go(router,'/elsewhere'); else { await emit(addSecondAccount()); await ready() }
  await settle(gate,stage==='request'?account({account_status:'deleted',hosting_status:'not_eligible'}):undefined)
  expect(router.state.location.pathname).toBe(next==='leave'?'/elsewhere':'/profile')
  if(stage==='request') expect(sdkSignOut).not.toHaveBeenCalled()
  if(next==='switch') expect(screen.getByLabelText('Current account')).toHaveTextContent('second@example.test')
})
it('F12-7: late Log Out cannot clear a newer sign-in', async () => {
  const gate=deferred(); vi.mocked(sdkSignOut).mockImplementation(()=>gate.promise)
  const router=renderProfile(); await ready(); await userEvent.setup().click(screen.getByRole('button',{name:/Log Out/}))
  await emit(addSecondAccount()); await ready(); await settle(gate)
  expect(router.state.location.pathname).toBe('/profile')
  expect(screen.getByLabelText('Current account')).toHaveTextContent('second@example.test')
})
it.each(['edit','notification','password','delete'])('F12-2, F12-4, F12-6, F12-7: dialogs keep focus and restore the opener (%s)', async (kind) => {
  renderProfile(); await ready(); const user=userEvent.setup()
  const opener=screen.getByRole('button',{name:({edit:'Edit profile',notification:/^Notifications/,password:/^Add Password/,delete:/^Delete Account/})[kind]})
  await user.click(opener); const dialog=screen.getByRole('dialog'); expect(dialog).toContainElement(document.activeElement)
  within(dialog).getAllByRole('button').filter(x=>!x.disabled).at(-1).focus(); await user.tab(); expect(dialog).toContainElement(document.activeElement)
  await user.keyboard('{Escape}'); expect(screen.queryByRole('dialog')).not.toBeInTheDocument(); expect(opener).toHaveFocus()
})
it.each(['First name','Last name','password'])('F12-12: field errors identify and describe the invalid control (%s)', async (field) => {
  renderProfile()
  if(field==='password') { await openPassword(); await fillPassword('short'); await userEvent.setup().click(screen.getByRole('button',{name:'Add password',exact:true})) }
  else { await openEdit(); await fillEdit({[field]:'   '}); await submitEdit() }
  const input=screen.getByLabelText(field==='password'?'New password':field); expect(input).toHaveAttribute('aria-invalid','true')
  const message=document.getElementById(input.getAttribute('aria-describedby')); expect(message).toBeInTheDocument(); expect(message).toHaveTextContent(/name|Password/)
})
it.each(['profile','preference','password','deletion'])('F12-11: operation failures are announced without success (%s)', async (kind) => {
  renderProfile()
  if(kind==='profile') { server.overrides['PATCH /users/me']=error('Profile failed.'); await openEdit(); await submitEdit() }
  if(kind==='preference') { server.overrides['PATCH /user-settings/me']=error('Preference failed.'); await openNotifications(); await userEvent.setup().click(screen.getByRole('button',{name:'Save',exact:true})) }
  if(kind==='password') { vi.mocked(sdkLink).mockRejectedValue(Object.assign(new Error('Link failed.'),{code:'auth/network-request-failed'})); await openPassword(); await fillPassword(); await userEvent.setup().click(screen.getByRole('button',{name:'Add password',exact:true})); await confirmIdentity() }
  if(kind==='deletion') { server.recent=true; server.overrides['DELETE /auth/account']=error('Deletion failed.'); await openDelete(); await submitDelete() }
  expect(await screen.findByRole('alert')).toHaveTextContent(/failed|Network issue/i)
  expect(screen.queryByText('Password added.')).not.toBeInTheDocument(); expect(screen.queryByText('Account deleted successfully!')).not.toBeInTheDocument()
})
it.each(['profile','preference','password'])('F12-3, F12-4, F12-6: successful changes are announced (%s)', async (kind) => {
  renderProfile()
  if(kind==='profile') { await openEdit(); await fillEdit(); await submitEdit() }
  if(kind==='preference') { await openNotifications(); await userEvent.setup().click(screen.getByRole('button',{name:'Save',exact:true})) }
  if(kind==='password') { await openPassword(); await fillPassword(); await userEvent.setup().click(screen.getByRole('button',{name:'Add password',exact:true})); await confirmIdentity() }
  expect(await screen.findByRole('status',{name:kind==='password'?'Password update':'Profile updates'})).toHaveTextContent(/saved|updated|added/i)
})

it('F12-11: switching accounts discards saved profile and preference overrides', async () => {
  renderProfile(); await openEdit(); await fillEdit(); await submitEdit()
  await screen.findByRole('heading', { name: 'Updated Player' })
  await openNotifications(); await userEvent.setup().click(screen.getByRole('checkbox'))
  await userEvent.setup().click(screen.getByRole('button', { name: 'Save', exact: true }))
  await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument())
  expect(screen.getByRole('button', { name: /^Notifications/ })).toHaveTextContent('Email notifications on')
  await emit(addSecondAccount()); await screen.findByRole('heading', { name: 'Second Player' })
  expect(screen.queryByRole('heading', { name: 'Updated Player' })).not.toBeInTheDocument()
  expect(screen.getByRole('button', { name: /^Notifications/ })).toHaveTextContent('Email notifications off')
  expect(screen.getByLabelText('Current account')).toHaveTextContent('second@example.test')
})

it('F12-9, F12-11: failed Log Out does not keep a redirect for a later session end', async () => {
  vi.mocked(sdkSignOut).mockRejectedValue(new Error('Sign-out failed.'))
  const router = renderProfile(); await ready()
  await userEvent.setup().click(screen.getByRole('button', { name: /Log Out/ }))
  expect(await screen.findByRole('alert')).toHaveTextContent('Sign-out failed.')
  expect(router.state.location.pathname).toBe('/profile')
  await emit(null)
  await waitFor(() => expect(router.state.location.pathname).toBe('/sign-in'))
})


it.each(['google', 'password'])('F12-6, F12-14: identity confirmation contains focus and dismisses with Escape (%s)', async (method) => {
  const { firebaseUser } = await import('./profileTestKit.jsx')
  renderProfile({ user: firebaseUser('f12-owner', [method === 'google' ? 'google.com' : 'password']) })
  if (method === 'google') {
    await openPassword(); await fillPassword()
    await userEvent.setup().click(screen.getByRole('button', { name: 'Add password', exact: true }))
  } else { await openDelete(); await submitDelete() }
  const dialog = await screen.findByRole('dialog', { name: 'Confirm identity' })
  expect(dialog).toContainElement(document.activeElement)
  const last = within(dialog).getAllByRole('button').at(-1)
  last.focus(); await userEvent.setup().tab()
  expect(dialog).toContainElement(document.activeElement)
  await userEvent.setup().keyboard('{Escape}')
  await waitFor(() => expect(screen.queryByRole('dialog', { name: 'Confirm identity' })).not.toBeInTheDocument())
  const parent = screen.getByRole('dialog', { name: method === 'google' ? 'Add password' : 'Delete account' })
  expect(parent).toContainElement(document.activeElement)
  expect(sdkLink).not.toHaveBeenCalled(); expect(sdkSignOut).not.toHaveBeenCalled()
})
it.each(['google', 'password'])('F12-13, F12-14: identity confirmation announces authentication errors (%s)', async (method) => {
  const { firebaseUser } = await import('./profileTestKit.jsx')
  const { reauthenticateWithCredential } = await import('firebase/auth')
  const reauth = method === 'google' ? sdkReauth : reauthenticateWithCredential
  vi.mocked(reauth).mockRejectedValueOnce(Object.assign(new Error('Confirmation failed.'), { code: 'auth/network-request-failed' }))
  renderProfile({ user: firebaseUser('f12-owner', [method === 'google' ? 'google.com' : 'password']) })
  if (method === 'google') {
    await openPassword(); await fillPassword()
    await userEvent.setup().click(screen.getByRole('button', { name: 'Add password', exact: true }))
    await confirmIdentity()
  } else {
    await openDelete(); await submitDelete()
    const dialog = await screen.findByRole('dialog', { name: 'Confirm identity' })
    await userEvent.setup().type(within(dialog).getByLabelText('Password'), 'Password!12')
    await userEvent.setup().click(within(dialog).getByRole('button', { name: 'Confirm', exact: true }))
  }
  const dialog = screen.getByRole('dialog', { name: 'Confirm identity' })
  expect(await within(dialog).findByRole('alert')).toHaveTextContent('Network issue. Check your connection and try again.')
  expect(sdkLink).not.toHaveBeenCalled(); expect(sdkSignOut).not.toHaveBeenCalled()
})
