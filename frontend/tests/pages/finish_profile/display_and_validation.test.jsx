import { screen } from '@testing-library/react'
import { expect, it, vi } from 'vitest'
import { at, count, fill, openProfile, save, sdkCreate, sdkGoogle, server, unfinished } from './finishProfileTestKit.jsx'

it('F06-3: profile fields show the minimum age', async () => {
  await openProfile(); expect(screen.getByLabelText('First Name')).toBeInTheDocument(); expect(screen.getByLabelText('Last Name')).toBeInTheDocument()
  expect(screen.getByRole('group', { name: 'Date of Birth' })).toBeInTheDocument()
  expect(screen.getByText('You must be at least 18 years old to use Pickup Lane.')).toBeInTheDocument()
})
it('F06-3: saved values prefill the profile', async () => {
  await openProfile('restored', { existing: unfinished({ first_name: 'Saved', last_name: 'Player', date_of_birth: '1990-02-03' }), displayName: 'Other Name' })
  expect(screen.getByLabelText('First Name')).toHaveValue('Saved'); expect(screen.getByLabelText('Last Name')).toHaveValue('Player')
  expect(screen.getByLabelText('Birth year')).toHaveValue('1990'); expect(screen.getByLabelText('Birth month')).toHaveValue('02'); expect(screen.getByLabelText('Birth day')).toHaveValue('03')
})
it.each(['Jordan Player', 'Jordan'])('F06-3: Firebase names prefill missing details (%s)', async (displayName) => {
  await openProfile('restored', { displayName }); expect(screen.getByLabelText('First Name')).toHaveValue('Jordan')
  expect(screen.getByLabelText('Last Name')).toHaveValue(displayName.includes(' ') ? 'Player' : '')
})
it('F06-3: missing details remain empty', async () => {
  await openProfile('restored')
  for (const label of ['First Name', 'Last Name', 'Birth month', 'Birth day', 'Birth year']) expect(screen.getByLabelText(label)).toHaveValue('')
})
it.each(['first', 'last'])('F06-5: a missing name prevents completion (%s)', async (field) => {
  const router = await openProfile(); await fill({ [field]: '   ' }); await save()
  expect(await screen.findByRole('alert')).toHaveTextContent(field === 'first' ? 'Enter your first name.' : 'Enter your last name.')
  expect(sdkCreate).not.toHaveBeenCalled(); expect(count('/users/me', 'PATCH')).toBe(0); expect(router.state.location.pathname).toBe('/finish-profile')
})
it.each(['first', 'last'])('F06-5: an overlong name prevents identity creation (%s)', async (field) => {
  const router = await openProfile(); await fill({ [field]: 'x'.repeat(101) }); await save()
  expect(await screen.findByRole('alert')).toHaveTextContent('100')
  expect(sdkCreate).not.toHaveBeenCalled(); expect(count('/users/me', 'PATCH')).toBe(0); expect(router.state.location.pathname).toBe('/finish-profile')
})
it.each(['missing', 'invalid'])('F06-5: an incomplete or invalid birthday prevents completion (%s)', async (kind) => {
  const router = await openProfile(); const user = await fill({ birthday: kind === 'missing' ? '' : '2000-01-31' })
  if (kind === 'invalid') await user.selectOptions(screen.getByLabelText('Birth month'), '02')
  await save(); expect(await screen.findByRole('alert')).toHaveTextContent('Enter your birthday.')
  expect(sdkCreate).not.toHaveBeenCalled(); expect(router.state.location.pathname).toBe('/finish-profile')
})
it('F06-5: a future birthday prevents completion', async () => {
  const router = await openProfile(); await fill({ birthday: '2026-12-01' }); await save()
  expect(await screen.findByRole('alert')).toHaveTextContent('Birthday cannot be in the future.')
  expect(sdkCreate).not.toHaveBeenCalled(); expect(router.state.location.pathname).toBe('/finish-profile')
})
it.each([['2026-06-16T04:59:59Z', '2008-06-16'], ['2026-03-01T05:59:59Z', '2008-02-29']])('F06-5, F06-6: the Chicago underage boundary prevents creation (%s)', async (moment, birthday) => {
  const router = await openProfile(); vi.setSystemTime(new Date(moment)); await fill({ birthday }); await save()
  expect(await screen.findByRole('alert')).toHaveTextContent('at least 18')
  expect(sdkCreate).not.toHaveBeenCalled(); expect(count('/users/me', 'PATCH')).toBe(0); expect(router.state.location.pathname).toBe('/finish-profile')
})
it.each([['2026-06-16T05:00:00Z', '2008-06-16'], ['2026-03-01T06:00:00Z', '2008-02-29']])('F06-6: the Chicago eighteenth birthday permits completion (%s)', async (moment, birthday) => {
  const router = await openProfile(); vi.setSystemTime(new Date(moment)); await fill({ birthday }); await save(); await at(router, '/games')
  expect(server.account.date_of_birth).toBe(birthday)
})
it.each([['first', 'First Name'], ['last', 'Last Name'], ['birthday', 'Birth month']])('F06-5: validation is associated with its field (%s)', async (field, label) => {
  await openProfile(); await fill(field === 'birthday' ? { birthday: '' } : { [field]: '   ' }); await save()
  const alert = await screen.findByRole('alert'); const input = screen.getByLabelText(label)
  expect(input).toHaveAttribute('aria-invalid', 'true'); expect(input).toHaveAccessibleDescription(alert.textContent)
  expect(sdkGoogle).not.toHaveBeenCalled()
})
