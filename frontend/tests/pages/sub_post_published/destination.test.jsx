import { screen, waitFor } from '@testing-library/react'
import { expect, it } from 'vitest'
import {
  DETAIL, PATH, PLAYER, state, post, owner, error,
  fakeApi, renderPublished, deferred, settle, count,
} from './publishedTestKit.jsx'

const published = `${PATH}/published`

it('F23-3: direct publication visits open normal post detail without success', async () => {
  const { router } = renderPublished(published)
  await waitFor(() => expect(router.state.location.pathname).toBe(PATH))
  await screen.findByRole('heading', { name: 'Post Detail' })
  expect(screen.queryByRole('heading', { name: 'Sub post published' })).not.toBeInTheDocument()
})

it.each([
  [401, 'Invalid or expired authentication token.', null],
  [403, 'App verification required.', null],
  [404, 'Need a Sub post not found.', null],
  [404, 'Need a Sub post not found.', 'hidden'],
  [404, 'Need a Sub post not found.', 'cancelled'],
  [404, 'Need a Sub post not found.', 'removed'],
])(
  'F23-6: unavailable publication destination with status %s (%s), context %s claims no success',
  async (status, message, context) => {
    owner()
    fakeApi({ [DETAIL]: error(message, status) })
    const unavailable = post(context === 'hidden'
      ? { public_visibility_status: 'hidden' }
      : { post_status: context, ...(context === 'cancelled' ? { canceled_at: state.post.created_at } : {}),
        ...(context === 'removed' ? { removed_at: state.post.created_at } : {}) })
    renderPublished(context ? { pathname: published, state: { post: unavailable } } : published)
    expect(await screen.findByRole('alert')).toHaveTextContent('This post is no longer available.')
    expect(screen.queryByRole('heading', { name: 'Sub post published' })).not.toBeInTheDocument()
    expect(screen.queryByText('Harrison Park')).not.toBeInTheDocument()
    expect(screen.queryByRole('link', { name: /View Post/ })).not.toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Back to Need a Sub' })).toHaveAttribute('href', '/need-a-sub')
  },
)

it('F23-5: failed publication detail load shows error without success', async () => {
  fakeApi({ [DETAIL]: error('Firebase authentication is unavailable.', 503) })
  renderPublished(published)
  expect(await screen.findByRole('alert')).toHaveTextContent('Firebase authentication is unavailable.')
  expect(screen.queryByRole('heading', { name: 'Sub post published' })).not.toBeInTheDocument()
  expect(screen.queryByText('Harrison Park')).not.toBeInTheDocument()
  expect(screen.queryByRole('link', { name: /View Post/ })).not.toBeInTheDocument()
})

it.each(['owner', 'post'])(
  'F23-6: mismatched %s publication context is not trusted',
  async mismatch => {
    owner()
    const routed = post({
      ...(mismatch === 'owner' ? { owner_user_id: PLAYER } : { id: '00000000-0000-4000-8000-000000000099' }),
      location_name: 'Previous private venue',
    })
    const pending = deferred()
    fakeApi({ [DETAIL]: pending.promise })
    const { router } = renderPublished({ pathname: published, state: { post: routed } })
    await waitFor(() => expect(count(DETAIL)).toBe(1))
    expect(screen.queryByRole('heading', { name: 'Sub post published' })).not.toBeInTheDocument()
    expect(screen.queryByText(/Previous private venue/)).not.toBeInTheDocument()
    await settle(pending, state.post)
    await waitFor(() => expect(router.state.location.pathname).toBe(PATH))
  },
)
