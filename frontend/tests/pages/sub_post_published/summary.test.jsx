import { screen } from '@testing-library/react'
import { expect, it, vi } from 'vitest'
import { PATH, state, post, owner, renderPublished } from './publishedTestKit.jsx'

const published = `${PATH}/published`

it.each([
  ['active', true], ['active', false], ['suspended', true], ['suspended', false],
])('F23-1: matching %s owner with verified email %s sees publication success', async (status, verified) => {
  owner({ account_status: status, email_verified_at: verified ? state.post.created_at : null })
  renderPublished({ pathname: published, state: { post: state.post } })
  expect(await screen.findByRole('heading', { name: 'Sub post published' })).toBeInTheDocument()
})

// Change the simulated device's default without changing an explicitly requested zone.
function deviceTimeZone(zone) {
  const DateTimeFormat = Intl.DateTimeFormat
  vi.spyOn(Intl, 'DateTimeFormat').mockImplementation(function (locale, options = {}) {
    return new DateTimeFormat(locale, { timeZone: zone, ...options })
  })
}

it.each(['America/Chicago', 'Asia/Tokyo'])(
  'F23-1, F23-7: the game date stays in Chicago on a %s device', async zone => {
    deviceTimeZone(zone)
    owner()
    const created = post({ starts_at: '2026-06-18T01:00:00Z', ends_at: '2026-06-18T03:00:00Z', expires_at: '2026-06-18T01:00:00Z' })
    renderPublished({ pathname: published, state: { post: created } })
    expect(await screen.findByText('Wed, Jun 17, 2026')).toBeInTheDocument()
    expect(screen.queryByText('Thu, Jun 18, 2026')).not.toBeInTheDocument()
  },
)

it.each(['America/Chicago', 'Asia/Tokyo'])(
  'F23-1, F23-7: the game times stay in Chicago on a %s device', async zone => {
    deviceTimeZone(zone)
    owner()
    renderPublished({ pathname: published, state: { post: state.post } })
    expect(await screen.findByText('6:00 PM-8:00 PM')).toBeInTheDocument()
  },
)

it('F23-1: the success summary shows the created location', async () => {
  owner()
  renderPublished({ pathname: published, state: { post: state.post } })
  expect(await screen.findByText('1824 S Wood St · Harrison Park · Chicago, IL')).toBeInTheDocument()
})

it('F23-1: the success summary shows the created filled and needed count', async () => {
  owner()
  renderPublished({ pathname: published, state: { post: state.post } })
  expect(await screen.findByText('0/2 spots filled')).toBeInTheDocument()
})

it.each(['completed', 'expired', 'started', 'at-start'])(
  'F23-6: readable %s context opens detail without a publication claim', async kind => {
    owner()
    const old = post({
      post_status: ['started', 'at-start'].includes(kind) ? 'active' : kind,
      starts_at: kind === 'at-start' ? '2026-06-15T17:00:00Z' : '2026-06-15T16:00:00Z',
      ends_at: '2026-06-15T18:00:00Z',
      expires_at: kind === 'at-start' ? '2026-06-15T17:00:00Z' : '2026-06-15T16:00:00Z',
      ...(kind === 'completed' ? { filled_at: '2026-06-15T15:00:00Z', confirmed_count: 2,
        positions: state.post.positions.map(p => ({ ...p, confirmed_count: 1 })) } : {}),
    })
    state.post = { ...old, post_status: ['started', 'at-start'].includes(kind) ? 'expired' : kind }
    const { router } = renderPublished({ pathname: published, state: { post: old } })
    expect(screen.queryByRole('heading', { name: 'Sub post published' })).not.toBeInTheDocument()
    await screen.findByRole('heading', { name: 'Post Detail' })
    expect(router.state.location.pathname).toBe(PATH)
  },
)
