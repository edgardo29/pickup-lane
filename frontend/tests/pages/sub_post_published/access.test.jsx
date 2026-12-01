import { act, screen, waitFor } from '@testing-library/react'
import { expect, it, vi } from 'vitest'
import { DETAIL, PATH, OWNER, state, post, owner, signIn, signOut, fakeApi, renderPublished, deferred, settle, count, error } from './publishedTestKit.jsx'

const published = `${PATH}/published`

it.each([false, true])('F23-4: signed-out visits with old context %s go to sign in without private content', async context => {
  const entry = context ? { pathname: published, state: { post: state.post } } : published
  signOut()
  const { router } = renderPublished(entry)
  expect(await screen.findByRole('heading', { name: 'Sign In' })).toBeInTheDocument()
  expect(router.state.location.pathname).toBe('/sign-in')
  expect(screen.queryByText(/Harrison Park/)).not.toBeInTheDocument()
  expect(screen.queryByRole('heading', { name: 'Sub post published' })).not.toBeInTheDocument()
  expect(count(DETAIL)).toBe(0)
})

it('F23-5: pending detail announces loading without an invented summary', async () => {
  const pending = deferred()
  fakeApi({ [DETAIL]: pending.promise })
  renderPublished(published)
  expect(await screen.findByRole('status')).toHaveTextContent('Loading post...')
  expect(screen.queryByRole('heading', { name: 'Sub post published' })).not.toBeInTheDocument()
  expect(screen.queryByText(/Harrison Park/)).not.toBeInTheDocument()
  expect(screen.queryByRole('link', { name: /View Post/ })).not.toBeInTheDocument()
  await settle(pending, state.post)
  await screen.findByRole('heading', { name: 'Post Detail' })
})

it.each(['account', 'post', 'signed-out'])(
  'F23-4, F23-6: changing %s clears an already visible private success summary', async change => {
    owner()
    const { router } = renderPublished({ pathname: published, state: { post: state.post } })
    expect(await screen.findByText(/Harrison Park/)).toBeInTheDocument()
    const next = change === 'post' ? '/need-a-sub/posts/00000000-0000-4000-8000-000000000099/published' : published
    const pending = deferred()
    fakeApi({ [DETAIL]: pending.promise })
    // Account changes notify the real page without navigating away or replacing its context.
    if (change === 'account') await act(async () => signIn())
    else if (change === 'signed-out') await act(async () => signOut())
    else await act(async () => router.navigate({ pathname: next }, { state: { post: state.post } }))
    expect(screen.queryByText(/Harrison Park/)).not.toBeInTheDocument()
    expect(screen.queryByRole('heading', { name: 'Sub post published' })).not.toBeInTheDocument()
    expect(screen.queryByRole('link', { name: /View Post/ })).not.toBeInTheDocument()
    if (change === 'signed-out') {
      expect(router.state.location.pathname).toBe('/sign-in')
    } else {
      expect(await screen.findByRole('status')).toHaveTextContent('Loading post...')
      await settle(pending, error('Need a Sub post not found.', 404), true)
      expect(await screen.findByRole('alert')).toHaveTextContent('This post is no longer available.')
    }
  },
)

it.each(['account-success', 'post-success', 'account-error', 'post-error'])(
  'F23-5: obsolete %s cannot replace the current unavailable result', async change => {
    const pending = deferred()
    fakeApi({ [DETAIL]: pending.promise })
    const { router } = renderPublished(published)
    await waitFor(() => expect(count(DETAIL)).toBe(1))
    const next = change.startsWith('post') ? '/need-a-sub/posts/00000000-0000-4000-8000-000000000099/published' : published
    fakeApi({ [DETAIL]: error('Need a Sub post not found.', 404) })
    if (change.startsWith('account')) await act(async () => signIn({ id: OWNER }))
    else await act(async () => router.navigate(next))
    expect(await screen.findByRole('alert')).toHaveTextContent('This post is no longer available.')
    await settle(pending, change.endsWith('error') ? error('Firebase authentication is unavailable.', 503) : state.post, change.endsWith('error'))
    expect(router.state.location.pathname).toBe(next)
    expect(screen.getByRole('alert')).toHaveTextContent('This post is no longer available.')
    expect(screen.queryByText('Firebase authentication is unavailable.')).not.toBeInTheDocument()
    expect(screen.queryByText(/Harrison Park/)).not.toBeInTheDocument()
    expect(screen.queryByRole('heading', { name: 'Sub post published' })).not.toBeInTheDocument()
  },
)

it.each(['post', 'history'])(
  'F23-6: a new %s destination checks game start against its own opening time', async change => {
    owner()
    const schedule = {
      starts_at: '2026-06-15T17:05:00Z',
      ends_at: '2026-06-15T19:05:00Z',
      expires_at: '2026-06-15T17:05:00Z',
    }
    const initial = post(change === 'history' ? schedule : {})
    const { router } = renderPublished({ pathname: published, state: { post: initial } })
    expect(await screen.findByRole('heading', { name: 'Sub post published' })).toBeInTheDocument()
    vi.setSystemTime(new Date('2026-06-15T17:06:00Z'))
    const routed = change === 'post'
      ? post({ ...schedule, id: '00000000-0000-4000-8000-000000000099' })
      : initial
    state.post = { ...routed, post_status: 'expired' }
    const detail = `/need-a-sub/posts/${routed.id}`
    await act(async () => router.navigate(`${detail}/published`, { state: { post: routed } }))
    expect(screen.queryByRole('heading', { name: 'Sub post published' })).not.toBeInTheDocument()
    expect(await screen.findByRole('heading', { name: 'Post Detail' })).toBeInTheDocument()
    expect(router.state.location.pathname).toBe(detail)
  },
)
