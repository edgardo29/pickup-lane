import { screen } from '@testing-library/react'
import { expect, it } from 'vitest'
import { PATH, goTo, renderEditSubPost, replace, sentBody, user } from './editSubPostTestKit.jsx'
it.each(['Cancel', '← Back'])('F24-4: unchanged %s returns to detail without saving', async button => {
  const router = renderEditSubPost()
  const u = user()
  await screen.findByLabelText('Date')
  await u.click(screen.getByRole('button', {
    name: button,
    exact: true
  }))
  expect(await screen.findByRole('heading', {
    name: 'Post Detail'
  })).toBeInTheDocument()
  expect(router.state.location.pathname).toBe(PATH)
  expect(sentBody()).toBeNull()
})
async function dirty() {
  const router = renderEditSubPost()
  const u = user()
  await goTo(u, 'Location')
  await replace(u, 'Venue name', 'Unsaved Park')
  return {
    router,
    u
  }
}
it.each(['Cancel', '← Back'])('F24-4: changed %s offers keep or discard', async button => {
  const {
    u
  } = await dirty()
  await u.click(screen.getByRole('button', {
    name: button,
    exact: true
  }))
  expect(await screen.findByRole('dialog', {
    name: 'Discard changes?'
  })).toBeInTheDocument()
  expect(screen.getByRole('button', {
    name: 'Keep editing'
  })).toBeInTheDocument()
  expect(screen.getByRole('button', {
    name: 'Discard',
    exact: true
  })).toBeInTheDocument()
})

it.each(['button', 'Escape', 'backdrop'])('F24-4: keep editing through %s preserves entered values', async kind => {
  const {
    u
  } = await dirty()
  await u.click(screen.getByRole('button', {
    name: 'Cancel',
    exact: true
  }))
  const dialog = await screen.findByRole('dialog')
  if (kind === 'button') {
    await u.click(screen.getByRole('button', {
      name: 'Keep editing'
    }))
  } else if (kind === 'Escape') {
    await u.keyboard('{Escape}')
  } else {
    await u.click(dialog.parentElement)
  }
  expect(screen.queryByRole('dialog')).not.toBeInTheDocument()
  expect(screen.getByLabelText('Venue name')).toHaveValue('Unsaved Park')
  expect(sentBody()).toBeNull()
})

it('F24-4: discard returns to detail without saving', async () => {
  const {
    u,
    router
  } = await dirty()
  await u.click(screen.getByRole('button', {
    name: 'Cancel',
    exact: true
  }))
  await u.click(await screen.findByRole('button', {
    name: 'Discard',
    exact: true
  }))
  expect(await screen.findByRole('heading', {
    name: 'Post Detail'
  })).toBeInTheDocument()
  expect(router.state.location.pathname).toBe(PATH)
  expect(sentBody()).toBeNull()
})

it('F24-4: discard keyboard focus enters, stays inside, and returns', async () => {
  const {
    u
  } = await dirty()
  const opener = screen.getByRole('button', {
    name: 'Cancel',
    exact: true
  })
  await u.click(opener)
  const keep = await screen.findByRole('button', {
    name: 'Keep editing'
  })
  expect(keep).toHaveFocus()
  await u.tab({
    shift: true
  })
  expect(screen.getByRole('button', {
    name: 'Discard',
    exact: true
  })).toHaveFocus()
  await u.tab()
  expect(keep).toHaveFocus()
  await u.keyboard('{Escape}')
  expect(opener).toHaveFocus()
})
