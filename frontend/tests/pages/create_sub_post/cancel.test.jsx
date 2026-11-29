import { screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import {
  CREATE_POST, NOW, fakePageApi, openCreatePanel, requestCount, signIn,
} from './createSubPostTestKit.jsx'

vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
  ...(await importOriginal()),
  apiRequest: vi.fn(),
}))
vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))
vi.mock('../../../src/components/app/AppNav.jsx', () => ({ default: () => null }))

beforeEach(() => {
  vi.useFakeTimers({ toFake: ['Date'] })
  vi.setSystemTime(new Date(NOW))
  signIn()
  fakePageApi()
})

afterEach(() => {
  vi.useRealTimers()
})

// Open the create panel and choose a format, so there is something to discard.
async function openWithAChange(user) {
  await openCreatePanel(user)
  await user.selectOptions(screen.getByRole('combobox', { name: 'Format' }), '7v7')
}

describe('Create Sub Post cancel', () => {
  it('F21-4: Cancel with nothing changed returns to browse without asking', async () => {
    const user = userEvent.setup()
    await openCreatePanel(user)

    await user.click(screen.getByRole('button', { name: 'Cancel' }))

    expect(screen.getByRole('heading', { name: 'Need a Sub' })).toBeInTheDocument()
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument()
  })

  it('F21-4: Cancel after changes offers Keep editing or Discard, and Discard returns to browse without a post', async () => {
    const user = userEvent.setup()
    await openWithAChange(user)

    await user.click(screen.getByRole('button', { name: 'Cancel' }))
    const prompt = screen.getByRole('dialog', { name: 'Discard post?' })
    expect(prompt).toHaveTextContent('Your sub post has not been published.')
    expect(screen.getByRole('button', { name: 'Keep editing' })).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Discard' }))

    expect(screen.getByRole('heading', { name: 'Need a Sub' })).toBeInTheDocument()
    expect(requestCount(CREATE_POST)).toBe(0)
  })

  it('F21-4: the discard dialog takes focus, Escape keeps editing, and focus returns to Cancel', async () => {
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
