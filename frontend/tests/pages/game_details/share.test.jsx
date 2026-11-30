import { screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { fakePageApi, GAME_ID, officialGame, renderGame, signedOut } from './gameDetailsTestKit.jsx'

vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
  ...(await importOriginal()),
  apiRequest: vi.fn(),
}))
vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))
vi.mock('../../../src/pages/admin/shared/useAdminAccess.js', () => ({
  useAdminAccess: () => ({ hasAdminAccess: false }),
}))
vi.mock('../../../src/components/BrowseAppNav.jsx', () => ({ default: () => null }))

beforeEach(() => {
  signedOut()
  fakePageApi(officialGame())
})

afterEach(() => {
  delete navigator.share
})

async function share(user) {
  await screen.findByRole('heading', { name: 'Evening Pickup' })
  await user.click(screen.getAllByRole('button', { name: 'Share Game' })[0])
}

describe('Game Details: sharing and policies', () => {
  it('F16-11: Share uses the device share action when available', async () => {
    const user = userEvent.setup()
    navigator.share = vi.fn().mockResolvedValue()
    const writeText = vi.spyOn(navigator.clipboard, 'writeText').mockResolvedValue()
    renderGame()

    await share(user)

    expect(navigator.share).toHaveBeenCalledWith({
      title: 'Evening Pickup',
      text: 'Evening Pickup at Central Field',
      url: `${window.location.origin}/games/${GAME_ID}`,
    })
    expect(writeText).not.toHaveBeenCalled()
    expect(screen.queryAllByRole('button', { name: 'Copied' })).toHaveLength(0)
  })

  it('F16-11: Share copies the game link when the device has no share action', async () => {
    const user = userEvent.setup()
    const writeText = vi.spyOn(navigator.clipboard, 'writeText').mockResolvedValue()
    renderGame()

    await share(user)

    expect(writeText).toHaveBeenCalledWith(`${window.location.origin}/games/${GAME_ID}`)
    expect(screen.getAllByRole('button', { name: 'Copied' }).length).toBeGreaterThan(0)
  })

  it('F16-11: closing the share sheet without sharing is harmless', async () => {
    const user = userEvent.setup()
    navigator.share = vi.fn().mockRejectedValue(new DOMException('Share canceled', 'AbortError'))
    renderGame()

    await share(user)

    expect(navigator.share).toHaveBeenCalledTimes(1)
    expect(screen.getByRole('heading', { name: 'Evening Pickup' })).toBeInTheDocument()
    expect(screen.getAllByRole('button', { name: 'Share Game' })[0]).toBeEnabled()
    expect(screen.queryAllByRole('button', { name: 'Copied' })).toHaveLength(0)
  })

  it('F16-11: a game policy opens in a dismissible modal', async () => {
    const user = userEvent.setup()
    renderGame()

    await screen.findByRole('heading', { name: 'Evening Pickup' })
    await user.click(screen.getAllByRole('button', { name: 'View full policy' })[0])
    const dialog = screen.getByRole('dialog', { name: 'Cancellation and Refund Policy' })
    // The scrolling policy text and then the close button take keyboard focus.
    const content = within(dialog).getByRole('region', { name: 'Cancellation and Refund Policy text' })
    expect(content).toHaveAttribute('tabindex', '0')
    await user.tab()
    expect(content).toHaveFocus()
    await user.tab()
    expect(within(dialog).getByRole('button', { name: 'Close Cancellation and Refund Policy' })).toHaveFocus()
    await user.click(within(dialog).getByRole('button', { name: 'Close Cancellation and Refund Policy' }))

    expect(screen.queryAllByRole('dialog', { name: 'Cancellation and Refund Policy' })).toHaveLength(0)
  })
})
