import { screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import {
  CHAT_CONTENT,
  CHAT_MESSAGES,
  CHAT_REMOVE,
  CHAT_RESTORE,
  CHAT_REVIEW,
  GAME,
  CHAT_SUMMARY,
  LONG_EXCERPT,
  LONG_MESSAGE,
  REMOVED_BY_STAFF,
  AUDIT_UNAVAILABLE,
  apiError,
  chatMessage,
  chatPage,
  chatSummary,
  fakeApi,
  gameAnswer,
  historicalGame,
  moderationResult,
  openPage,
  openTab,
  requestsTo,
  signIn,
  factValue,
} from './officialGameManageTestKit.jsx'

vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
  ...(await importOriginal()), apiRequest: vi.fn(),
}))
vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))

beforeEach(() => {
  signIn()
})

const FLAGGED = chatMessage(1, {
  message_excerpt: LONG_EXCERPT,
  review_status: 'needs_review',
  detections: [{ category: 'harassment', severity: 'medium' }],
})

function moderation() {
  return screen.getByRole('region', { name: 'Chat message moderation' })
}

function senders() {
  return within(moderation()).queryAllByRole('article')
    .map((message) => message.querySelector('strong').textContent)
}

async function openChat(user) {
  await openPage()
  await openTab(user, 'Chat')
  await screen.findByLabelText('Chat summary')
}

async function viewMessage(user, sender) {
  const message = within(moderation()).getAllByRole('article')
    .find((article) => article.querySelector('strong').textContent === sender)
  await user.click(within(message).getByRole('button', { name: 'View' }))
  return screen.findByRole('dialog', { name: 'Message Details' })
}


describe('chat summary and messages', () => {
  it.each(['cancelled', 'completed', 'expired', 'removed'])(
    'F30-50: the %s game Chat tab shows saved moderated messages and counts',
    async (status) => {
      // Completed, expired, removed: State set by hand: no app workflow reaches it yet
      fakeApi({
        [GAME]: gameAnswer(historicalGame(status)),
        [CHAT_SUMMARY]: chatSummary({
          chat_status: 'closed', message_count: 1, needs_review_count: 1,
        }),
        [CHAT_MESSAGES]: chatPage([FLAGGED]),
      })
      const user = userEvent.setup()

      await openPage()
      await openTab(user, 'Chat')

      const summary = await screen.findByLabelText('Chat summary')
      expect(factValue(summary, 'Room')).toBe('Closed')
      expect(factValue(summary, 'Visible')).toBe('1')
      expect(factValue(summary, 'Needs review')).toBe('1')
      expect(factValue(summary, 'Removed')).toBe('0')
      const [message] = await within(moderation()).findAllByRole('article')
      expect(message).toHaveTextContent('Player 1')
      expect(message).toHaveTextContent(LONG_EXCERPT)
      expect(message).toHaveTextContent('Needs review · Harassment: Medium')
      expect(requestsTo(CHAT_MESSAGES)).toHaveLength(1)
    },
  )

  it('F30-49, F33-35: a failed chat-list audit shows an error and no messages', async () => {
    fakeApi({
      [CHAT_SUMMARY]: chatSummary({ message_count: 1 }),
      [CHAT_MESSAGES]: apiError(503, AUDIT_UNAVAILABLE),
    })
    const user = userEvent.setup()

    await openChat(user)

    await within(moderation()).findByText(AUDIT_UNAVAILABLE)
    expect(within(moderation()).queryAllByRole('article')).toHaveLength(0)
    expect(moderation()).not.toHaveTextContent(LONG_EXCERPT)
  })

  it('F30-37: the Chat tab shows the chat summary and the moderation messages', async () => {
    fakeApi({
      [CHAT_SUMMARY]: chatSummary({ message_count: 2, needs_review_count: 1, removed_count: 0 }),
      [CHAT_MESSAGES]: chatPage([FLAGGED, chatMessage(2)]),
    })
    const user = userEvent.setup()

    await openChat(user)

    const summary = screen.getByLabelText('Chat summary')
    expect(factValue(summary, 'Game setting')).toBe('Enabled')
    expect(factValue(summary, 'Room')).toBe('Active')
    expect(factValue(summary, 'Visible')).toBe('2')
    expect(factValue(summary, 'Needs review')).toBe('1')
    expect(factValue(summary, 'Removed')).toBe('0')
    await waitFor(() => expect(senders()).toEqual(['Player 1', 'Player 2']))
    const [flagged] = within(moderation()).getAllByRole('article')
    expect(flagged).toHaveTextContent(LONG_EXCERPT)
    expect(flagged).toHaveTextContent('Needs review · Harassment: Medium')
  })

  it('F30-37, F33-31: the chat moderation filters All messages, Needs review, and Removed, 20 at a time, with previous and next pages', async () => {
    // Message 1 needs review, and staff removed message 25.
    const removed = chatMessage(25, REMOVED_BY_STAFF)
    const all = [
      FLAGGED,
      ...Array.from({ length: 23 }, (_, index) => chatMessage(index + 2)),
      removed,
    ]
    fakeApi({
      [CHAT_SUMMARY]: chatSummary({ message_count: 24, needs_review_count: 1, removed_count: 1 }),
      [CHAT_MESSAGES]: ({ query }) => {
        if (query.view === 'needs_review') return chatPage([FLAGGED])
        if (query.view === 'removed') return chatPage([removed])
        const offset = Number(query.offset)
        return chatPage(all.slice(offset, offset + Number(query.limit)), { offset, total: 25 })
      },
    })
    const user = userEvent.setup()
    await openChat(user)

    const filters = within(moderation()).getByRole('tablist', { name: 'Message filters' })
    expect(within(filters).getAllByRole('tab').map((tab) => tab.textContent))
      .toEqual(['All messages', 'Needs review', 'Removed'])
    await within(moderation()).findAllByRole('article')
    expect(senders()).toHaveLength(20)
    expect(moderation()).toHaveTextContent('1-20 of 25')
    expect(within(moderation()).getByRole('button', { name: 'Previous chat messages' })).toBeDisabled()

    await user.click(within(moderation()).getByRole('button', { name: 'Next chat messages' }))
    await waitFor(() => expect(moderation()).toHaveTextContent('21-25 of 25'))
    expect(senders()).toEqual(['Player 21', 'Player 22', 'Player 23', 'Player 24', 'Player 25'])
    await user.click(within(moderation()).getByRole('button', { name: 'Previous chat messages' }))
    await within(moderation()).findByText('1-20 of 25')

    await user.click(within(filters).getByRole('tab', { name: 'Needs review' }))
    await within(moderation()).findByText(LONG_EXCERPT)
    expect(senders()).toEqual(['Player 1'])
    await user.click(within(filters).getByRole('tab', { name: 'Removed' }))
    await within(moderation()).findByText('Message 25')
    expect(senders()).toEqual(['Player 25'])
    expect(requestsTo(CHAT_MESSAGES).map((sent) => [sent.query.view, sent.query.offset, sent.query.limit]))
      .toEqual([
        ['all', '0', '20'],
        ['all', '20', '20'],
        ['all', '0', '20'],
        ['needs_review', '0', '20'],
        ['removed', '0', '20'],
      ])
  })
})

describe('moderating a message', () => {
  it('F30-49, F33-35: a failed full-text audit shows an error without revealing the text', async () => {
    fakeApi({
      [CHAT_SUMMARY]: chatSummary({ message_count: 1, needs_review_count: 1 }),
      [CHAT_MESSAGES]: chatPage([FLAGGED]),
      [CHAT_CONTENT]: apiError(503, AUDIT_UNAVAILABLE),
    })
    const user = userEvent.setup()
    await openChat(user)
    await within(moderation()).findAllByRole('article')

    const dialog = await viewMessage(user, 'Player 1')

    await within(dialog).findByText(AUDIT_UNAVAILABLE)
    expect(dialog).not.toHaveTextContent(LONG_MESSAGE)
  })

  it('F30-37, F33-27: opening a message shows its full text, visibility, review status, and flags', async () => {
    fakeApi({
      [CHAT_SUMMARY]: chatSummary({ message_count: 1, needs_review_count: 1 }),
      [CHAT_MESSAGES]: chatPage([FLAGGED]),
      [CHAT_CONTENT]: { id: FLAGGED.id, message_body: LONG_MESSAGE },
    })
    const user = userEvent.setup()
    await openChat(user)
    await within(moderation()).findAllByRole('article')

    const dialog = await viewMessage(user, 'Player 1')

    await waitFor(() => expect(dialog).toHaveTextContent(LONG_MESSAGE))
    expect(factValue(dialog, 'Visibility')).toBe('Visible')
    expect(factValue(dialog, 'Review Status')).toBe('Needs Review')
    expect(factValue(dialog, 'Flags')).toBe('Harassment: Medium')
  })

  it('F30-37, F33-27: Mark reviewed clears a message that needs review', async () => {
    let reviewed = false
    fakeApi({
      [CHAT_SUMMARY]: () => chatSummary({ message_count: 1, needs_review_count: reviewed ? 0 : 1 }),
      [CHAT_MESSAGES]: () => chatPage([reviewed ? { ...FLAGGED, review_status: 'reviewed' } : FLAGGED]),
      [CHAT_CONTENT]: { id: FLAGGED.id, message_body: LONG_MESSAGE },
      [CHAT_REVIEW]: () => {
        reviewed = true
        return moderationResult(FLAGGED.id)
      },
    })
    const user = userEvent.setup()
    await openChat(user)
    await within(moderation()).findAllByRole('article')
    const dialog = await viewMessage(user, 'Player 1')

    await user.click(within(dialog).getByRole('button', { name: 'Mark reviewed' }))

    expect(requestsTo(CHAT_REVIEW)).toHaveLength(1)
    await waitFor(() => {
      expect(factValue(screen.getByLabelText('Chat summary'), 'Needs review')).toBe('0')
    })
    await within(moderation()).findAllByRole('article')
    expect(within(moderation()).getAllByRole('article')[0]).not.toHaveTextContent('Needs review')
  })

  it.each([
    ['Remove', CHAT_REMOVE, chatMessage(1)],
    ['Restore', CHAT_RESTORE, chatMessage(1, REMOVED_BY_STAFF)],
  ])('F30-37, F33-3: %s needs a reason before it can be submitted', async (action, endpoint, message) => {
    let current = message
    const isRemoved = () => current.visibility_status === 'removed'
    fakeApi({
      [CHAT_SUMMARY]: () => chatSummary({ message_count: isRemoved() ? 0 : 1, removed_count: isRemoved() ? 1 : 0 }),
      [CHAT_MESSAGES]: () => chatPage([current]),
      [CHAT_CONTENT]: { id: message.id, message_body: 'Message 1' },
      [endpoint]: () => {
        current = isRemoved()
          ? { ...message, visibility_status: 'visible', removed_source: null, review_status: 'reviewed' }
          : { ...message, ...REMOVED_BY_STAFF }
        return moderationResult(message.id)
      },
    })
    const user = userEvent.setup()
    await openChat(user)
    await within(moderation()).findAllByRole('article')
    const dialog = await viewMessage(user, 'Player 1')

    await user.click(within(dialog).getByRole('button', { name: action }))
    await user.click(within(dialog).getByRole('button', { name: 'Confirm' }))
    expect(within(dialog).queryByText('Reason is required.')).toBeInTheDocument()
    expect(requestsTo(endpoint)).toHaveLength(0)

    await user.type(within(dialog).getByLabelText('Reason'), 'Off topic')
    await user.click(within(dialog).getByRole('button', { name: 'Confirm' }))
    expect(requestsTo(endpoint).map((sent) => sent.body.reason)).toEqual(['Off topic'])
  })

  it('F30-37, F33-30: Restore is not offered for a message that an admin did not remove', async () => {
    // State set by hand: no app workflow reaches it yet
    const removedBySender = chatMessage(1, { visibility_status: 'removed', removed_source: 'sender' })
    fakeApi({
      [CHAT_SUMMARY]: chatSummary({ message_count: 0, removed_count: 1 }),
      [CHAT_MESSAGES]: chatPage([removedBySender]),
      [CHAT_CONTENT]: { id: removedBySender.id, message_body: 'Message 1' },
    })
    const user = userEvent.setup()
    await openChat(user)
    await within(moderation()).findAllByRole('article')

    const dialog = await viewMessage(user, 'Player 1')

    expect(factValue(dialog, 'Visibility')).toBe('Removed')
    expect(within(dialog).queryByRole('button', { name: 'Restore' })).not.toBeInTheDocument()
  })
})
