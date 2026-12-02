import { act, screen, waitFor } from '@testing-library/react'
import { expect, it } from 'vitest'
import { LOAD_POST, SAVE_POST, PATH, fakePageApi, goToReview, post, renderEditSubPost, sentBody, signIn, signOut, user, error, deferred, settle } from './editSubPostTestKit.jsx'
it('F24-6: signed-out visitors reach Sign In without private details', async () => {
  signOut()
  const router = renderEditSubPost()
  expect(await screen.findByRole('heading', {
    name: 'Sign In'
  })).toBeInTheDocument()
  expect(router.state.location.pathname).toBe('/sign-in')
  expect(screen.queryByLabelText('Date')).not.toBeInTheDocument()
  expect(screen.queryByText(/Harrison Park/)).not.toBeInTheDocument()
  expect(sentBody()).toBeNull()
})

it('F24-6: a non-owner gets ownership feedback without a form', async () => {
  signIn({
    id: '00000000-0000-4000-8000-000000000099'
  })
  renderEditSubPost()
  expect(await screen.findByText('You can only edit posts you created.')).toBeInTheDocument()
  expect(screen.queryByLabelText('Date')).not.toBeInTheDocument()
  expect(sentBody()).toBeNull()
})

it('F24-6: missing or inaccessible posts have no edit form', async () => {
  fakePageApi(post(), {
    [LOAD_POST]: error('Need a Sub post not found.', 404)
  })
  renderEditSubPost()
  expect(await screen.findByText('Post not found.')).toBeInTheDocument()
  expect(screen.queryByLabelText('Date')).not.toBeInTheDocument()
})

it.each(['completed', 'expired', 'cancelled', 'removed', 'started'])('F24-7: %s posts have no edit form or save', async status => {
  const inaccessible = ['cancelled', 'removed'].includes(status)
  fakePageApi(post({
    post_status: status === 'started' ? 'active' : status,
    ...(status === 'started' ? {
      starts_at: '2026-06-15T17:00:00Z'
    } : {}),
    ...(status === 'completed' ? {
      filled_at: '2026-06-14T15:00:00Z'
    } : {})
  }), inaccessible ? {
    [LOAD_POST]: error('Need a Sub post not found.', 404)
  } : {})
  renderEditSubPost()
  expect(await screen.findByText(inaccessible ? 'Post not found.' : 'This post cannot be edited.')).toBeInTheDocument()
  expect(screen.queryByLabelText('Date')).not.toBeInTheDocument()
  expect(screen.queryByRole('button', {
    name: /^Save/
  })).not.toBeInTheDocument()
})

it('F24-12: a failed initial load announces its error without a form', async () => {
  fakePageApi(post(), {
    [LOAD_POST]: error('Firebase authentication is unavailable.', 503)
  })
  renderEditSubPost()
  expect(await screen.findByRole('alert')).toHaveTextContent('Firebase authentication is unavailable.')
  expect(screen.queryByLabelText('Date')).not.toBeInTheDocument()
  expect(screen.queryByText('Post not found.')).not.toBeInTheDocument()
})

it('F24-12: pending load is announced before the form appears', async () => {
  const p = deferred()
  fakePageApi(post(), {
    [LOAD_POST]: p.promise
  })
  renderEditSubPost()
  expect(await screen.findByRole('status')).toHaveTextContent('Loading post management')
  expect(screen.queryByLabelText('Date')).not.toBeInTheDocument()
  await settle(p, post())
  await screen.findByLabelText('Date')
})

it.each(['post', 'account', 'signed-out'])('F24-6, F24-12: changing %s clears the previous form even if the next load fails', async kind => {
  const router = renderEditSubPost()
  await screen.findByLabelText('Date')
  fakePageApi(post(), {
    [LOAD_POST]: error('Need a Sub post not found.', 404)
  })
  if (kind === 'post') {
    await act(async () => router.navigate('/need-a-sub/posts/00000000-0000-4000-8000-000000000099/edit'))
  } else if (kind === 'account') {
    await act(async () => signIn({
      id: '00000000-0000-4000-8000-000000000099'
    }))
  } else {
    await act(async () => signOut())
  }
  await waitFor(() => expect(screen.queryByLabelText('Date')).not.toBeInTheDocument())
  expect(screen.queryByText(/Harrison Park/)).not.toBeInTheDocument()
  expect(sentBody()).toBeNull()
})

it.each(['success', 'failure'])('F24-12: obsolete load %s cannot replace the current missing destination', async kind => {
  const p = deferred()
  fakePageApi(post(), {
    [LOAD_POST]: p.promise
  })
  const router = renderEditSubPost()
  await screen.findByRole('status')
  fakePageApi(post(), {
    [LOAD_POST]: error('Need a Sub post not found.', 404)
  })
  await act(async () => router.navigate('/need-a-sub/posts/00000000-0000-4000-8000-000000000099/edit'))
  await screen.findByText('Post not found.')
  await settle(p, kind === 'success' ? post() : error('Firebase authentication is unavailable.', 503), kind === 'failure')
  expect(screen.queryByLabelText('Date')).not.toBeInTheDocument()
  expect(screen.queryByText('Firebase authentication is unavailable.')).not.toBeInTheDocument()
})

it.each(['destination', 'account'])('F24-12: late saving cannot navigate after changing %s', async kind => {
  const p = deferred()
  fakePageApi(post(), {
    [SAVE_POST]: p.promise
  })
  const router = renderEditSubPost()
  const u = user()
  await goToReview(u)
  await u.click(screen.getByRole('button', {
    name: /^Save Changes/
  }))
  if (kind === 'destination') {
    await act(async () => router.navigate('/away'))
  } else {
    await act(async () => signIn({
      id: '00000000-0000-4000-8000-000000000099'
    }))
  }
  await settle(p, post())
  expect(router.state.location.pathname).toBe(kind === 'destination' ? '/away' : `${PATH}/edit`)
  expect(screen.queryByText('Post updated.')).not.toBeInTheDocument()
})
