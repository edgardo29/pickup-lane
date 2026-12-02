import { screen } from '@testing-library/react'
import { expect, it, vi } from 'vitest'
import { fakePageApi, goToReview, post, renderEditSubPost, sentBody, user } from './editSubPostTestKit.jsx'
// Date.parse keeps milliseconds; include the remaining microseconds from the API.
function instantMicroseconds(value) {
  const fraction = (value.match(/\.(\d+)/)?.[1] || '').padEnd(6, '0')
  return BigInt(Date.parse(value)) * 1000n + BigInt(fraction.slice(3, 6))
}

function deviceZone() {
  const Format = Intl.DateTimeFormat
  vi.spyOn(Intl, 'DateTimeFormat').mockImplementation(function (locale, options = {}) {
    return new Format(locale, {
      timeZone: 'Asia/Tokyo',
      ...options
    })
  })
}
it.each(['America/Chicago', 'America/New_York'])('F24-15: the local date loads in the saved %s zone on a Tokyo device', async timezone => {
  deviceZone()
  fakePageApi(post({
    timezone,
    starts_at: '2026-06-19T04:30:00Z',
    ends_at: '2026-06-19T06:30:00Z'
  }))
  renderEditSubPost()
  expect(await screen.findByLabelText('Date')).toHaveValue(timezone === 'America/Chicago' ? '2026-06-18' : '2026-06-19')
})

it.each([
  ['America/Chicago', '2026-06-19T00:00:00Z', '2026-06-19T02:00:00Z', '19:00', '21:00'],
  ['America/New_York', '2026-06-19T00:00:00Z', '2026-06-19T02:00:00Z', '20:00', '22:00'],
  ['America/Chicago', '2026-06-19T06:00:00Z', '2026-06-19T08:00:00Z', '01:00', '03:00'],
  ['America/New_York', '2026-06-19T06:00:00Z', '2026-06-19T08:00:00Z', '02:00', '04:00'],
  ['America/Chicago', '2026-06-19T00:02:00Z', '2026-06-19T08:03:00Z', '19:02', '03:03'],
  ['America/New_York', '2026-06-19T00:02:00Z', '2026-06-19T08:03:00Z', '20:02', '04:03'],
])('F24-15: the local times load in the saved %s zone on a Tokyo device (%s to %s)', async (timezone, starts_at, ends_at, startTime, endTime) => {
  deviceZone()
  fakePageApi(post({
    timezone, starts_at, ends_at
  }))
  renderEditSubPost()
  await screen.findByLabelText('Date')
  expect(screen.getByRole('combobox', {
    name: 'Start time'
  })).toHaveValue(startTime)
  expect(screen.getByRole('combobox', {
    name: 'End time'
  })).toHaveValue(endTime)
})

it.each([
  ['America/Chicago', 'ordinary'],
  ['America/New_York', 'ordinary'],
  ['America/Chicago', 'overnight'],
  ['America/Chicago', 'seconds'],
  ['America/New_York', 'seconds'],
  ['America/Chicago', 'fall-back'],
  ['America/Chicago', 'near-start'],
])('F24-15: unchanged saving preserves instants and the saved %s zone for %s on a Tokyo device', async (timezone, schedule) => {
  deviceZone()
  let starts_at = '2026-06-19T00:00:00Z'
  let ends_at = schedule === 'overnight' ? '2026-06-19T08:00:00Z' : '2026-06-19T02:00:00Z'
  if (schedule === 'seconds') {
    starts_at = '2026-06-19T00:00:30.123456Z'
    ends_at = '2026-06-19T02:00:45.654321Z'
  } else if (schedule === 'fall-back') {
    vi.setSystemTime(new Date('2026-10-31T17:00:00Z'))
    // The second 1:30 AM in Chicago, after clocks turn back.
    starts_at = '2026-11-01T07:30:00Z'
    ends_at = '2026-11-01T08:30:00Z'
  } else if (schedule === 'near-start') {
    vi.setSystemTime(new Date('2026-06-19T00:00:15Z'))
    starts_at = '2026-06-19T00:00:30Z'
    ends_at = '2026-06-19T02:00:45Z'
  }
  fakePageApi(post({ timezone, starts_at, ends_at }))
  renderEditSubPost()
  const u = user()
  await goToReview(u)
  await u.click(screen.getByRole('button', { name: /^Save Changes/ }))
  await screen.findByRole('heading', { name: 'Post Detail' })
  expect(sentBody().timezone).toBe(timezone)
  expect(instantMicroseconds(sentBody().starts_at)).toBe(instantMicroseconds(starts_at))
  expect(instantMicroseconds(sentBody().ends_at)).toBe(instantMicroseconds(ends_at))
})

it.each(['Start time', 'End time'])('F24-2, F24-15: changing %s saves the selected time and preserves the other instant', async field => {
  const starts_at = '2026-06-19T00:00:30.123456Z'
  const ends_at = '2026-06-19T02:00:45.654321Z'
  fakePageApi(post({ starts_at, ends_at }))
  renderEditSubPost()
  const u = user()
  await screen.findByLabelText('Date')
  await u.selectOptions(screen.getByRole('combobox', { name: field }), field === 'Start time' ? '20:00' : '22:00')
  await goToReview(u)
  await u.click(screen.getByRole('button', { name: /^Save Changes/ }))
  await screen.findByRole('heading', { name: 'Post Detail' })
  expect(sentBody()).toMatchObject({
    timezone: 'America/Chicago',
    starts_at: field === 'Start time' ? '2026-06-19T01:00:00.000Z' : starts_at,
    ends_at: field === 'End time' ? '2026-06-19T03:00:00.000Z' : ends_at,
  })
})
