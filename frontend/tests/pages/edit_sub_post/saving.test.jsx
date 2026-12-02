import { screen } from '@testing-library/react'
import { expect, it } from 'vitest'
import { fakePageApi, goTo, goToReview, post, renderEditSubPost, replace, error, SAVE_POST, user } from './editSubPostTestKit.jsx'
it('F24-2: successful saving returns to real Post Detail with revised content', async () => {
  const router = renderEditSubPost(undefined, {
    detail: true
  })
  const u = user()
  await goTo(u, 'Location')
  await replace(u, 'Venue name', 'Revised Park')
  await goToReview(u)
  await u.click(screen.getByRole('button', {
    name: /^Save Changes/
  }))
  expect(await screen.findByText('Revised Park')).toBeInTheDocument()
  expect(router.state.location.pathname).not.toMatch(/\/edit$/)
})

it('F24-2: successful saving shows the confirmation on real Post Detail', async () => {
  renderEditSubPost(undefined, {
    detail: true
  })
  const u = user()
  await goToReview(u)
  await u.click(screen.getByRole('button', {
    name: /^Save Changes/
  }))
  expect(await screen.findByText('Post updated.')).toBeInTheDocument()
})

it('F24-5: notes-only saving shows revised notes on real Post Detail', async () => {
  renderEditSubPost(undefined, {
    detail: true
  })
  const u = user()
  await goTo(u, 'Notes')
  await replace(u, 'Notes (optional)', 'Revised notes')
  await goToReview(u)
  await u.click(screen.getByRole('button', {
    name: /^Save Changes/
  }))
  expect(await screen.findByText('Revised notes')).toBeInTheDocument()
})

it('F24-11: stale restrictions retain changes and show no success', async () => {
  fakePageApi(post(), {
    [SAVE_POST]: error('Sub requirements with active requests cannot be removed or changed.', 400)
  })
  const router = renderEditSubPost()
  const u = user()
  await goTo(u, 'Location')
  await replace(u, 'Venue name', 'Entered venue')
  await goToReview(u)
  await u.click(screen.getByRole('button', {
    name: /^Save Changes/
  }))
  expect(await screen.findByRole('alert')).toHaveTextContent('Sub requirements with active requests cannot be removed or changed.')
  expect(screen.getByRole('region', {
    name: 'Sub post review'
  })).toHaveTextContent('Entered venue')
  expect(router.state.location.pathname).toMatch(/\/edit$/)
  expect(screen.queryByText('Post updated.')).not.toBeInTheDocument()
})

it.each([500, 503])('F24-12: save failure %s keeps entered values and claims no success', async status => {
  const message = status === 500 ? 'An unexpected error occurred.' : 'Firebase authentication is unavailable.'
  fakePageApi(post(), {
    [SAVE_POST]: error(message, status)
  })
  const router = renderEditSubPost()
  const u = user()
  await goTo(u, 'Notes')
  await replace(u, 'Notes (optional)', 'Entered notes')
  await goToReview(u)
  await u.click(screen.getByRole('button', {
    name: /^Save Changes/
  }))
  expect(await screen.findByRole('alert')).toHaveTextContent(message)
  expect(screen.getByRole('region', {
    name: 'Sub post review'
  })).toHaveTextContent('Entered notes')
  expect(router.state.location.pathname).toMatch(/\/edit$/)
  expect(screen.queryByText('Post updated.')).not.toBeInTheDocument()
})

it('F24-12: unverified-email rejection preserves the form without success', async () => {
  fakePageApi(post(), {
    [SAVE_POST]: error('Verified email required.', 403)
  })
  const router = renderEditSubPost()
  const u = user()
  await goToReview(u)
  await u.click(screen.getByRole('button', {
    name: /^Save Changes/
  }))
  expect(await screen.findByRole('alert')).toHaveTextContent('Verified email required.')
  expect(router.state.location.pathname).toMatch(/\/edit$/)
  expect(screen.getByRole('region', {
    name: 'Sub post review'
  })).toBeInTheDocument()
})
