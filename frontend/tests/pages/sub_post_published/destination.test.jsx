import { act, screen, waitFor } from '@testing-library/react'
import { expect, it } from 'vitest'
import {
  DETAIL, PATH, OWNER, PLAYER, state, post, owner, signIn, error,
  fakeApi, renderPublished, deferred, settle, count,
} from './publishedTestKit.jsx'

const published = `${PATH}/published`

it('F23-3: direct publication visits open normal post detail without success', async () => {
  const { router } = renderPublished(published)
  await waitFor(() => expect(router.state.location.pathname).toBe(PATH))
  await screen.findByRole('heading', { name: 'Post Detail' })
  expect(screen.queryByRole('heading', { name: 'Sub post published' })).not.toBeInTheDocument()
})

it(
  'F23-6: unavailable publication destination claims no success',
  async () => {
    fakeApi({ [DETAIL]: error('Need a Sub post not found.', 404) })
    renderPublished(published)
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

it('F23-1: owner publication context keeps its real summary and detail link', async () => {
  owner()
  renderPublished({ pathname: published, state: { post: state.post } })
  expect(await screen.findByRole('heading', { name: 'Sub post published' })).toBeInTheDocument()
  expect(screen.getByText(/Harrison Park/)).toBeInTheDocument()
  expect(screen.getByText('0/2 spots filled')).toBeInTheDocument()
  expect(screen.getByRole('link', { name: /View Post/ })).toHaveAttribute('href', PATH)
  expect(count(DETAIL)).toBe(0)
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

it.each(['account', 'post'])(
  'F23-5: obsolete publication %s load cannot navigate or disclose detail',
  async change => {
    const pending = deferred()
    fakeApi({ [DETAIL]: pending.promise })
    const { router } = renderPublished(published)
    await waitFor(() => expect(count(DETAIL)).toBe(1))
    if (change === 'account') signIn({ id: OWNER })
    const nextPath = change === 'post' ? '/need-a-sub/posts/00000000-0000-4000-8000-000000000099/published' : published
    fakeApi({ [DETAIL]: error('Need a Sub post not found.', 404) })
    await act(async () => router.navigate(nextPath))
    await screen.findByRole('alert')
    await settle(pending, post())
    expect(router.state.location.pathname).toBe(nextPath)
    expect(screen.queryByText('Harrison Park')).not.toBeInTheDocument()
    expect(screen.queryByRole('heading', { name: 'Sub post published' })).not.toBeInTheDocument()
  },
)
