import { screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { expect, it } from 'vitest'
import { getLegalPolicy } from '../../../src/features/legal/legalPolicies.js'
import { account, at, firebaseUser, http, openEdit, ready, renderProfile, server } from './profileTestKit.jsx'

it('F12-1: the overview shows the signed-in name, location, and member date', async () => {
  renderProfile(); await ready()
  expect(screen.getByRole('heading', { name: 'Jordan Player' })).toBeInTheDocument()
  expect(screen.getByText('Chicago, IL')).toBeInTheDocument()
  expect(screen.getByText('Member since January 2025')).toBeInTheDocument()
})
it('F12-1: the overview shows the account credit balance', async () => {
  renderProfile(); await ready()
  expect(screen.getByLabelText('Available game credits')).toHaveTextContent('$17.50')
})
it('F12-1: the overview shows the account activity stats', async () => {
  renderProfile(); await ready()
  const stats = screen.getByRole('region', { name: 'Player stats' })
  for (const [label, value] of [['Games Played','12'],['Hosted Completed','3'],['No-Shows','1'],['Late Cancels','2']]) {
    expect(within(stats).getByRole('heading', { name: label }).closest('article')).toHaveTextContent(value)
  }
})
it('F12-1: Manage actions appear and Help stays informational', async () => {
  const router = renderProfile(); await ready()
  const manage = screen.getByRole('region', { name: 'Manage' })
  for (const name of [/Notifications/, /Help & Support/, /Terms & Conditions/, /Privacy Policy/, /Log Out/]) expect(within(manage).getByRole('button', { name })).toBeInTheDocument()
  expect(within(manage).getByRole('link', { name: /Payment Methods/ })).toBeInTheDocument()
  await userEvent.setup().click(screen.getByRole('button', { name: /Help & Support/ }))
  expect(router.state.location.pathname).toBe('/profile')
  expect(screen.queryByRole('dialog')).not.toBeInTheDocument()
})
it('F12-1: Delete Account appears separately from Manage', async () => {
  renderProfile(); await ready()
  const action = screen.getByRole('button', { name: /^Delete Account/ })
  expect(screen.getByRole('region', { name: 'Danger zone' })).toContainElement(action)
  expect(screen.getByRole('region', { name: 'Manage' })).not.toContainElement(action)
})
it.each(['/profile','/profile/edit'])('F12-2: both entries open the same edit modal (%s)', async (path) => {
  renderProfile({ path }); if (path === '/profile') await openEdit()
  const dialog = await screen.findByRole('dialog', { name: 'Edit profile' })
  for (const label of ['First name','Last name','Phone','Home city','Home state']) expect(within(dialog).getByLabelText(label)).toBeInTheDocument()
})
it('F12-2: closing the direct edit view returns to Profile', async () => {
  const router = renderProfile({ path: '/profile/edit' })
  await userEvent.setup().click(await screen.findByRole('button', { name: 'Close edit profile' }))
  await at(router, '/profile'); expect(screen.queryByRole('dialog')).not.toBeInTheDocument()
})
it('F12-5: Payment Methods opens its own page', async () => {
  const router = renderProfile(); await ready()
  await userEvent.setup().click(screen.getByRole('link', { name: /Payment Methods/ }))
  await at(router, '/profile/payment-methods')
})
it.each([['Terms & Conditions','terms'],['Privacy Policy','privacy']])('F12-5: Profile opens the shared legal content (%s)', async (name,id) => {
  renderProfile(); await ready(); await userEvent.setup().click(screen.getByRole('button', { name: new RegExp(name) }))
  const policy = getLegalPolicy(id)
  const dialog = screen.getByRole('dialog', { name: policy.title })
  for (const section of policy.sections) { expect(dialog).toHaveTextContent(section.title); expect(dialog).toHaveTextContent(section.body) }
})
it.each([
  [['google.com'], true], [['google.com','password'], false], [['password'], false], [[], false],
])('F12-6, F12-13: Add Password is limited to a Google-only account (%j)', async (methods,visible) => {
  renderProfile({ user: firebaseUser('f12-owner', methods) }); await ready()
  expect(Boolean(screen.queryByRole('button', { name: /^Add Password/ }))).toBe(visible)
})
it('F12-9: the settings alias opens Profile', async () => { const router=renderProfile({ path:'/settings' }); await at(router,'/profile'); await ready() })
it.each(['/profile','/profile/edit','/settings'])('F12-9: signed-out access requires Sign In (%s)', async (path) => {
  const router=renderProfile({ path, user:null }); await at(router,'/sign-in')
  expect(screen.queryByRole('button',{name:'Edit profile'})).not.toBeInTheDocument()
})
it('F12-10: absent settings show the default preference', async () => {
  server.absent.add('settings'); renderProfile(); await ready(); expect(screen.getByRole('button',{name:/Notifications/})).toHaveTextContent('Email notifications off')
})
it('F12-10: absent stats show zero values', async () => {
  server.absent.add('stats'); renderProfile(); await ready()
  const region=screen.getByRole('region',{name:'Player stats'})
  for (const label of ['Games Played','Hosted Completed','No-Shows','Late Cancels']) expect(within(region).getByRole('heading',{name:label}).closest('article')).toHaveTextContent('0')
})
it('F12-10: absent credit shows a zero balance', async () => {
  server.absent.add('credits'); renderProfile(); await ready(); expect(screen.getByLabelText('Available game credits')).toHaveTextContent('$0')
})
it('F12-10: absent cards show the empty summary', async () => {
  server.absent.add('cards'); renderProfile(); await ready(); expect(screen.getByRole('link',{name:/Payment Methods/})).toHaveTextContent('No card on file')
})
it('F12-11: main profile failure shows a page error', async () => {
  const { error } = await import('./profileTestKit.jsx')
  server.overrides['GET /users/me']=error('Profile unavailable.')
  renderProfile(); expect(await screen.findByRole('heading',{name:'Could not load profile'})).toBeInTheDocument()
  expect(screen.getByText('Profile unavailable.')).toBeInTheDocument()
  expect(screen.queryByRole('button',{name:'Edit profile'})).not.toBeInTheDocument()
})
it('F12-17: the profile editor has no birthday input', async () => {
  renderProfile(); await openEdit()
  expect(screen.queryByLabelText(/birth/i)).not.toBeInTheDocument()
  expect(screen.getAllByRole('textbox')).toHaveLength(5)
  expect(server.accounts.get('f12-owner')).toEqual(account())
  expect(http.mock.calls.filter(([,options])=>options?.method==='PATCH')).toHaveLength(0)
})
