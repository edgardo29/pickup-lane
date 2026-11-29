import { screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import {
  fakePageApi, PUBLISH, renderCreateGame, requestCount, signIn,
} from './createGameTestKit.jsx'

vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
  ...(await importOriginal()),
  apiRequest: vi.fn(),
}))
vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))
vi.mock('../../../src/components/app/AppNav.jsx', () => ({ default: () => null }))
vi.mock('../../../src/components/BrowseAppNav.jsx', () => ({ default: () => null }))
vi.mock('../../../src/lib/stripe.js', () => ({ stripePromise: Promise.resolve(null) }))

beforeEach(() => {
  signIn()
  fakePageApi()
})

// Open the form and choose a format, so there is something to discard.
async function openWithAChange(user) {
  renderCreateGame()
  await user.selectOptions(await screen.findByRole('combobox', { name: 'Format' }), '7v7')
}

describe('Create Game cancel', () => {
  it('F14-5: Cancel after editing offers Keep editing or Discard, and Discard returns to Browse Games without publishing', async () => {
    const user = userEvent.setup()
    await openWithAChange(user)

    await user.click(screen.getByRole('button', { name: 'Cancel' }))
    const prompt = screen.getByRole('dialog', { name: 'Discard game?' })
    expect(prompt).toHaveTextContent('Your game has not been published.')
    expect(screen.getByRole('button', { name: 'Keep editing' })).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Discard' }))

    expect(await screen.findByRole('heading', { name: 'Browse Games' })).toBeInTheDocument()
    expect(requestCount(PUBLISH)).toBe(0)
  })

  it('F14-5: Cancel with nothing entered returns to Browse Games without asking', async () => {
    const user = userEvent.setup()
    renderCreateGame()

    await user.click(await screen.findByRole('button', { name: 'Cancel' }))

    expect(await screen.findByRole('heading', { name: 'Browse Games' })).toBeInTheDocument()
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument()
  })

  it('F14-5: the discard dialog takes focus, and Escape keeps editing', async () => {
    const user = userEvent.setup()
    await openWithAChange(user)

    await user.click(screen.getByRole('button', { name: 'Cancel' }))
    expect(screen.getByRole('button', { name: 'Keep editing' })).toHaveFocus()
    await user.keyboard('{Escape}')

    expect(screen.queryByRole('dialog')).not.toBeInTheDocument()
    expect(screen.getByRole('combobox', { name: 'Format' })).toHaveValue('7v7')
    expect(screen.getByRole('button', { name: 'Cancel' })).toHaveFocus()
  })
})
