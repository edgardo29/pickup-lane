import { useCallback, useEffect, useRef, useState } from 'react'
import { ensureNeedASubChat, getNeedASubChat, listNeedASubChatMessages, markNeedASubChatRead, sendNeedASubChatMessage } from './needASubApi.js'

const SUB_CHAT_MESSAGE_MAX_LENGTH = 300
const SUB_CHAT_MESSAGE_PAGE_SIZE = 50

function mergeMessages(previous, incoming) {
  const unique = new Map(previous.map((message) => [message.id, message]))
  incoming.forEach((message) => unique.set(message.id, message))
  return [...unique.values()].sort((a, b) => Date.parse(a.created_at) - Date.parse(b.created_at) || a.id.localeCompare(b.id))
}

export function useNeedASubChat({ canOpenSubChat, firebaseUser, onError, postId }) {
  const [activeChat, setActiveChat] = useState(null)
  const [messages, setMessages] = useState([])
  const [draft, setDraft] = useState('')
  const [error, setError] = useState('')
  const [historyError, setHistoryError] = useState('')
  const [isOpen, setIsOpen] = useState(false)
  const [isOpening, setIsOpening] = useState(false)
  const [isSending, setIsSending] = useState(false)
  const [isLoadingOlder, setIsLoadingOlder] = useState(false)
  const [isLoadingMessages, setIsLoadingMessages] = useState(false)
  const [hasMoreMessages, setHasMoreMessages] = useState(false)
  const [unreadCount, setUnreadCount] = useState(0)
  const generation = useRef(0)
  const opening = useRef(false)
  const sending = useRef(false)
  const loadingOlder = useRef(false)

  useEffect(() => {
    const attempt = ++generation.current
    opening.current = false
    sending.current = false
    loadingOlder.current = false
    const timer = window.setTimeout(() => {
    setActiveChat(null)
    setMessages([])
    setDraft('')
    setError('')
    setHistoryError('')
    setIsOpen(false)
    setIsOpening(false)
    setIsSending(false)
    setIsLoadingOlder(false)
    setUnreadCount(0)
    if (canOpenSubChat && firebaseUser && postId) {
      getNeedASubChat(firebaseUser, postId).then((chat) => {
        if (attempt !== generation.current) return
        setActiveChat(chat)
        setUnreadCount(Number(chat.unread_count || 0))
      }).catch(() => { /* A chat need not exist until its first open. */ })
    }
    }, 0)
    return () => { window.clearTimeout(timer); generation.current += 1 }
  }, [canOpenSubChat, firebaseUser, postId])

  const readLatest = useCallback(async (attempt) => {
    setIsLoadingMessages(true)
    setHistoryError('')
    setError('')
    try {
      const latest = await listNeedASubChatMessages(firebaseUser, postId, { limit: SUB_CHAT_MESSAGE_PAGE_SIZE })
      if (attempt !== generation.current) return
      setMessages((previous) => mergeMessages(previous, latest))
      setHasMoreMessages(latest.length === SUB_CHAT_MESSAGE_PAGE_SIZE)
      try {
        const receipt = await markNeedASubChatRead(firebaseUser, postId)
        if (attempt === generation.current) {
          setUnreadCount(0)
          setActiveChat((current) => current ? { ...current, unread_count: 0, last_read_at: receipt.last_read_at } : current)
        }
      } catch (failure) {
        if (attempt === generation.current) setError(failure instanceof Error ? failure.message : 'Unable to mark chat read.')
      }
    } catch (failure) {
      if (attempt === generation.current) setHistoryError(failure instanceof Error ? failure.message : 'Unable to load messages.')
    } finally {
      if (attempt === generation.current) setIsLoadingMessages(false)
    }
  }, [firebaseUser, postId])

  const openChat = useCallback(async () => {
    if (!canOpenSubChat || !firebaseUser || opening.current) return
    const attempt = ++generation.current
    opening.current = true
    setIsOpening(true)
    setError('')
    onError?.('')
    try {
      const chat = activeChat?.id ? activeChat : await ensureNeedASubChat(firebaseUser, postId)
      if (attempt !== generation.current) return
      setActiveChat(chat)
      setUnreadCount(Number(chat.unread_count || 0))
      setIsOpen(true)
      await readLatest(attempt)
    } catch (failure) {
      if (attempt === generation.current) onError?.(failure instanceof Error ? failure.message : 'Unable to open chat.')
    } finally {
      if (attempt === generation.current) { opening.current = false; setIsOpening(false) }
    }
  }, [activeChat, canOpenSubChat, firebaseUser, onError, postId, readLatest])

  async function loadOlderMessages() {
    if (!canOpenSubChat || !isOpen || loadingOlder.current || !messages.length) return
    const attempt = generation.current
    loadingOlder.current = true
    setIsLoadingOlder(true)
    setError('')
    try {
      const older = await listNeedASubChatMessages(firebaseUser, postId, { beforeMessageId: messages[0].id, limit: SUB_CHAT_MESSAGE_PAGE_SIZE })
      if (attempt !== generation.current) return
      setMessages((previous) => mergeMessages(previous, older))
      setHasMoreMessages(older.length === SUB_CHAT_MESSAGE_PAGE_SIZE)
    } catch (failure) {
      if (attempt === generation.current) setError(failure instanceof Error ? failure.message : 'Unable to load older messages.')
    } finally {
      if (attempt === generation.current) { loadingOlder.current = false; setIsLoadingOlder(false) }
    }
  }

  async function sendMessage(event) {
    event.preventDefault()
    if (!canOpenSubChat || !isOpen || sending.current || !activeChat?.id) return
    const text = draft.trim()
    if (!text || text.length > SUB_CHAT_MESSAGE_MAX_LENGTH) {
      setError('Enter a message of up to 300 characters.')
      return
    }
    const attempt = generation.current
    const sentDraft = draft
    sending.current = true
    setIsSending(true)
    setError('')
    try {
      const saved = await sendNeedASubChatMessage(firebaseUser, postId, activeChat.id, text)
      if (attempt !== generation.current) return
      setMessages((previous) => mergeMessages(previous, [saved]))
      setDraft((current) => current === sentDraft ? '' : current)
    } catch (failure) {
      if (attempt === generation.current) setError(failure?.status === 429
        ? 'You can send up to 5 messages per minute. Try again shortly.'
        : failure instanceof Error ? failure.message : 'Unable to send message.')
    } finally {
      if (attempt === generation.current) { sending.current = false; setIsSending(false) }
    }
  }

  function closeChat() {
    if (sending.current) return
    generation.current += 1
    opening.current = false
    loadingOlder.current = false
    setIsOpening(false)
    setIsLoadingOlder(false)
    setIsLoadingMessages(false)
    setIsOpen(false)
  }

  return { draft, setDraft, messages, error, historyError, isOpen, isOpening, isSending,
    isLoadingOlder, isLoadingMessages, hasMoreMessages, unreadCount,
    maxLength: SUB_CHAT_MESSAGE_MAX_LENGTH, openChat, closeChat, loadOlderMessages,
    sendMessage, retryMessages: () => readLatest(generation.current) }
}
