import { screen, waitFor } from '@testing-library/react'
import { expect, it } from 'vitest'
import { requests, DETAIL, PATH, state, owner, renderPublished, count, user } from './publishedTestKit.jsx'

const published = `${PATH}/published`

it('F23-2: View Post opens the created post detail', async () => {
  owner()
  const { router } = renderPublished({ pathname: published, state: { post: state.post } })
  await user().click(screen.getByRole('link', { name: /View Post/ }))
  expect(await screen.findByRole('heading', { name: 'Post Detail' })).toBeInTheDocument()
  expect(router.state.location.pathname).toBe(PATH)
})

it('F23-2: Back to Need a Sub opens browse without another publication', async () => {
  owner()
  const { router } = renderPublished({ pathname: published, state: { post: state.post } })
  await user().click(screen.getByRole('link', { name: 'Back to Need a Sub' }))
  expect(await screen.findByRole('heading', { name: 'Need a Sub' })).toBeInTheDocument()
  expect(router.state.location.pathname).toBe('/need-a-sub')
  expect(requests()).toEqual([])
})

it.each(['published', 'direct'])(
  'F23-2: %s publication viewing makes no business changes', async mode => {
    owner()
    renderPublished(mode === 'published' ? { pathname: published, state: { post: state.post } } : published)
    await screen.findByRole('heading', { name: mode === 'published' ? 'Sub post published' : 'Post Detail' })
    if (mode === 'direct') await waitFor(() => expect(count(DETAIL)).toBe(1))
    expect(requests())
      .toEqual(mode === 'published' ? [] : [[PATH, 'GET']])
  },
)
