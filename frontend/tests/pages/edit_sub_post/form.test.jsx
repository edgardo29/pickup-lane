import { screen, within } from '@testing-library/react'
import { expect, it, vi } from 'vitest'
import { fakePageApi, goTo, goToReview, post, renderEditSubPost, requests, sentBody, signIn, user, replace, SAVE_POST, deferred, settle, state } from './editSubPostTestKit.jsx'
it.each(['active', 'suspended'])('F24-1, F24-13: the %s owner sees saved details in all five steps', async status => {
  signIn({
    account_status: status
  })
  fakePageApi(post({
    notes: 'Saved notes',
    neighborhood: 'Pilsen',
    price_due_at_venue_cents: 800
  }))
  renderEditSubPost()
  const u = user()
  expect(await screen.findByLabelText('Format')).toHaveValue('7v7')
  expect(screen.getByLabelText('Indoor/Outdoor')).toHaveValue('outdoor')
  expect(screen.getByLabelText('Skill level')).toHaveValue('intermediate')
  await goTo(u, 'Subs')
  expect(screen.getByRole('combobox', {
    name: 'Spots'
  })).toHaveValue('2')
  await goTo(u, 'Location')
  expect(screen.getByLabelText('Venue name')).toHaveValue('Harrison Park')
  expect(screen.getByLabelText('Street address')).toHaveValue('1824 S Wood St')
  await goTo(u, 'Notes')
  expect(screen.getByLabelText(/Notes \(optional\)/)).toHaveValue('Saved notes')
  await goToReview(u)
  expect(screen.getByRole('region', {
    name: 'Sub post review'
  })).toHaveTextContent('Saved notes')
})

it('F24-1, F24-8: the saved game date is locked', async () => {
  renderEditSubPost()
  expect(await screen.findByLabelText('Date')).toBeDisabled()
})

it('F24-2: Review shows revised eligible game facts', async () => {
  renderEditSubPost()
  const u = user()
  await screen.findByLabelText('Format')
  await u.selectOptions(screen.getByLabelText('Format'), '9v9')
  await goTo(u, 'Location')
  await replace(u, 'Venue name', 'Revised Park')
  await goToReview(u)
  expect(screen.getByRole('region', {
    name: 'Sub post review'
  })).toHaveTextContent('9v9')
  expect(screen.getByRole('region', {
    name: 'Sub post review'
  })).toHaveTextContent('Revised Park')
})

it.each(['add', 'change'])('F24-3: %s an unrequested need shows and submits its new total', async mode => {
  renderEditSubPost()
  const u = user()
  await goTo(u, 'Subs')
  if (mode === 'add') {
    await u.click(screen.getByRole('button', {
      name: 'Add sub requirement'
    }))
  } else {
    await u.selectOptions(screen.getByRole('combobox', {
      name: 'Spots'
    }), '3')
  }
  if (mode === 'add') {
    await u.selectOptions(screen.getAllByRole('combobox', {
      name: 'Player group'
    })[1], 'open')
  }
  await goToReview(u)
  const review = screen.getByRole('region', {
    name: 'Sub post review'
  })
  expect(review).toHaveTextContent('3 subs')
  await u.click(screen.getByRole('button', {
    name: /^Save Changes/
  }))
  await screen.findByRole('heading', {
    name: 'Post Detail'
  })
  expect(sentBody().subs_needed).toBe(3)
  expect(sentBody().positions).toHaveLength(mode === 'add' ? 2 : 1)
})

it.each(['pending', 'confirmed', 'sub_waitlist'])('F24-9: %s needs cannot be removed or repurposed', async status => {
  const p = post()
  p.positions[0][`${status === 'sub_waitlist' ? 'sub_waitlist' : status}_count`] = 1
  p.positions.push({
    ...p.positions[0],
    id: '00000000-0000-4000-8000-0000000000d4',
    position_label: 'goalkeeper',
    pending_count: 0,
    confirmed_count: 0,
    sub_waitlist_count: 0
  })
  p.subs_needed = 4
  fakePageApi(p)
  renderEditSubPost()
  const u = user()
  await goTo(u, 'Subs')
  expect(screen.getAllByRole('combobox', {
    name: 'Position'
  })[0]).toBeDisabled()
  expect(screen.getAllByRole('combobox', {
    name: 'Player group'
  })[0]).toBeDisabled()
  expect(screen.getByRole('button', {
    name: 'Remove sub requirement 1'
  })).toBeDisabled()
})

it('F24-10: spots cannot be selected below pending plus confirmed', async () => {
  const p = post()
  p.positions[0] = {
    ...p.positions[0],
    spots_needed: 4,
    pending_count: 1,
    confirmed_count: 2
  }
  p.subs_needed = 4
  fakePageApi(p)
  renderEditSubPost()
  const u = user()
  await goTo(u, 'Subs')
  const input = screen.getByRole('combobox', {
    name: 'Spots'
  })
  expect(within(input).queryByRole('option', {
    name: '1',
    exact: true
  })).not.toBeInTheDocument()
  expect(within(input).queryByRole('option', {
    name: '2',
    exact: true
  })).not.toBeInTheDocument()
  expect(within(input).getByRole('option', {
    name: '3',
    exact: true
  })).toBeInTheDocument()
})

it.each(['time', 'location', 'price'])('F24-12: invalid %s identifies the affected step without submitting', async kind => {
  renderEditSubPost()
  const u = user()
  await screen.findByLabelText('Date')
  if (kind === 'time') {
    await u.selectOptions(screen.getByRole('combobox', {
      name: 'End time'
    }), '18:00')
  }
  if (kind === 'location') {
    await goTo(u, 'Location')
    await replace(u, 'Venue name', '')
  }
  if (kind === 'price') {
    await goTo(u, 'Notes')
    await replace(u, 'Price due at venue (optional)', '-5')
  }
  await u.click(screen.getByRole('button', {
    name: /^Next:/
  }))
  expect(await screen.findByRole('alert')).toHaveTextContent(kind === 'time' ? 'End time must be after start time.' : kind === 'location' ? 'Add venue name.' : 'Enter a valid venue price or leave it blank.')
  expect(sentBody()).toBeNull()
})

it('F24-14: the form explains the 14-day limit', async () => {
  renderEditSubPost()
  expect(await screen.findByText('Up to 14 days ahead')).toBeInTheDocument()
})

it('F24-14: a locked date beyond the limit cannot proceed or save', async () => {
  fakePageApi(post({
    starts_at: '2026-07-01T00:00:00Z',
    ends_at: '2026-07-01T02:00:00Z'
  }))
  renderEditSubPost()
  const u = user()
  await screen.findByLabelText('Date')
  await u.click(screen.getByRole('button', {
    name: /^Next:/
  }))
  expect(await screen.findByRole('alert')).toHaveTextContent('Choose a date no more than 14 days ahead.')
  expect(sentBody()).toBeNull()
})

it.each(['America/Chicago', 'America/New_York'])('F24-14: a valid last-day start in %s can be reviewed and saved', async timezone => {
  if (timezone === 'America/New_York') {
    vi.setSystemTime(new Date('2026-06-16T04:30:00Z'))
  }
  const starts_at = timezone === 'America/Chicago' ? '2026-06-30T00:00:00Z' : '2026-06-30T23:00:00Z'
  const ends_at = timezone === 'America/Chicago' ? '2026-06-30T02:00:00Z' : '2026-07-01T01:00:00Z'
  fakePageApi(post({
    timezone,
    starts_at,
    ends_at
  }))
  renderEditSubPost()
  const u = user()
  await goToReview(u)
  await u.click(screen.getByRole('button', {
    name: /^Save Changes/
  }))
  await screen.findByRole('heading', {
    name: 'Post Detail'
  })
  expect(new Date(sentBody().starts_at)).toEqual(new Date(starts_at))
})

it('F24-12: pending saving prevents repeated saves', async () => {
  const pending = deferred()
  fakePageApi(post(), {
    [SAVE_POST]: pending.promise
  })
  renderEditSubPost()
  const u = user()
  await goToReview(u)
  await u.dblClick(screen.getByRole('button', {
    name: /^Save Changes/
  }))
  expect(screen.getByRole('button', {
    name: /^Saving/
  })).toBeDisabled()
  expect(requests().filter(([, method]) => method === 'PATCH')).toHaveLength(1)
  await settle(pending, state.post)
  await screen.findByRole('heading', {
    name: 'Post Detail'
  })
})
