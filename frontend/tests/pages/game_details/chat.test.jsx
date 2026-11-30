import { screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { apiRequest } from '../../../src/lib/apiClient.js'
import {
  asHost,
  CHAT_ID,
  chatMessage,
  communityGame,
  fakePageApi,
  gameChat,
  HOST_ID,
  hostRow,
  PLAYER_ID,
  readState,
  renderGame,
  rosterRow,
  serverError,
  signedInAs,
  waitlistedRow,
} from './gameDetailsTestKit.jsx'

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
  signedInAs()
})

const BOOKED = communityGame({ roster_counts: { occupied_spots: 2, spots_remaining: 12, waitlist_count: 0 } })
const ROSTER = [hostRow(), rosterRow()]

async function openChat(user) {
  await screen.findByRole('heading', { name: 'Central Field 7v7' })
  await user.click(screen.getByRole('button', { name: 'Open chat' }))
  return screen.findByRole('dialog', { name: 'Game Chat' })
}

describe('Game Details: game chat', () => {
  it('F16-3: a confirmed player can open chat', async () => {
    const user = userEvent.setup()
    fakePageApi(BOOKED, { 'GET /games/{game_id}/participants': ROSTER })
    renderGame()

    expect(await openChat(user)).toBeInTheDocument()
  })

  it('F16-3: the host can open chat', async () => {
    const user = userEvent.setup()
    asHost()
    fakePageApi(communityGame({ showHostId: true }), {
      'POST /game-chats/{game_chat_id}/read': readState({ user_id: HOST_ID }),
    })
    renderGame()

    expect(await openChat(user)).toBeInTheDocument()
  })

  it('F16-3: a waitlisted player cannot open chat', async () => {
    fakePageApi(communityGame({ roster_counts: { occupied_spots: 14, spots_remaining: 0, waitlist_count: 1 } }), {
      'GET /games/{game_id}/participants': [hostRow(), waitlistedRow()],
    })
    renderGame()

    await screen.findByRole('heading', { name: 'Central Field 7v7' })
    expect(screen.getByRole('button', { name: 'Open chat' })).toBeDisabled()
  })

  it('F16-10: opening chat clears the unread state', async () => {
    const user = userEvent.setup()
    fakePageApi(BOOKED, {
      'GET /games/{game_id}/participants': ROSTER,
      // The host wrote a message the player has not read yet.
      'POST /game-chats/for-game/{game_id}': gameChat({ unread_count: 1, message_count: 1 }),
      'GET /chat-messages': [chatMessage({ message_body: 'Field 2 tonight' })],
    })
    renderGame()

    expect(await screen.findByText('New')).toBeInTheDocument()
    await openChat(user)

    expect(screen.queryByText('New')).not.toBeInTheDocument()
    expect(apiRequest).toHaveBeenCalledWith(`/game-chats/${CHAT_ID}/read`, expect.objectContaining({ method: 'POST' }))
  })

  it('F16-10: a valid message appears after sending', async () => {
    const user = userEvent.setup()
    fakePageApi(BOOKED, {
      'GET /games/{game_id}/participants': ROSTER,
      'POST /chat-messages': chatMessage({
        id: '00000000-0000-4000-8000-000000000012', sender_user_id: PLAYER_ID, message_body: 'Ready to play',
      }),
    })
    renderGame()
    const dialog = await openChat(user)

    await user.type(within(dialog).getByRole('textbox', { name: 'Message' }), 'Ready to play')
    await user.click(within(dialog).getByRole('button', { name: 'Send' }))

    expect(await within(dialog).findByText('Ready to play')).toBeInTheDocument()
    expect(apiRequest).toHaveBeenCalledWith('/chat-messages', expect.objectContaining({
      method: 'POST', body: JSON.stringify({ chat_id: CHAT_ID, message_body: 'Ready to play' }),
    }))
  })

  it('F16-18: an empty message cannot be sent', async () => {
    const user = userEvent.setup()
    fakePageApi(BOOKED, { 'GET /games/{game_id}/participants': ROSTER })
    renderGame()
    const dialog = await openChat(user)

    await user.type(within(dialog).getByRole('textbox', { name: 'Message' }), '   ')

    expect(within(dialog).getByRole('button', { name: 'Send' })).toBeDisabled()
  })

  it('F16-18: a message cannot exceed the length limit', async () => {
    const user = userEvent.setup()
    fakePageApi(BOOKED, { 'GET /games/{game_id}/participants': ROSTER })
    renderGame()
    const dialog = await openChat(user)
    const messageBox = within(dialog).getByRole('textbox', { name: 'Message' })

    // Paste rather than type 301 keystrokes, which is slow enough to time out.
    await user.click(messageBox)
    await user.paste('x'.repeat(301))

    expect(messageBox.value).toHaveLength(300)
  })

  it('F16-18: a rate-limited send shows an error without adding the message', async () => {
    const user = userEvent.setup()
    fakePageApi(BOOKED, {
      'GET /games/{game_id}/participants': ROSTER,
      'POST /chat-messages': serverError(429, 'You can send up to 5 chat messages per minute. Try again shortly.'),
    })
    renderGame()
    const dialog = await openChat(user)

    await user.type(within(dialog).getByRole('textbox', { name: 'Message' }), 'Slow down')
    await user.click(within(dialog).getByRole('button', { name: 'Send' }))

    expect(await within(dialog).findByText(
      'You can send up to 5 chat messages per minute. Try again shortly.',
    )).toBeInTheDocument()
    expect(within(dialog).getByText('No messages yet.')).toBeInTheDocument()
  })

  it('F16-19: a rejected chat message shows the error without adding it', async () => {
    const user = userEvent.setup()
    fakePageApi(BOOKED, {
      'GET /games/{game_id}/participants': ROSTER,
      'POST /chat-messages': serverError(403, 'Verified email required.'),
    })
    renderGame()
    const dialog = await openChat(user)

    await user.type(within(dialog).getByRole('textbox', { name: 'Message' }), 'Hello')
    await user.click(within(dialog).getByRole('button', { name: 'Send' }))

    expect(await within(dialog).findByText('Verified email required.')).toBeInTheDocument()
    expect(within(dialog).getByText('No messages yet.')).toBeInTheDocument()
  })
})
