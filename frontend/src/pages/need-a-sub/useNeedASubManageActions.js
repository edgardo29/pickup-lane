import { useEffect, useRef, useState } from 'react'
import { acceptNeedASubRequest, declineNeedASubRequest, cancelNeedASubRequestByOwner, cancelNeedASubPost } from './needASubApi.js'

export function useNeedASubManageActions({ currentUser, loadManageView, navigate, post, setError, setNotice }) {
  const active = useRef(true)
  const pending = useRef(false)
  const [isPending, setIsPending] = useState(false)
  useEffect(() => { active.current = true; return () => { active.current = false } }, [])

  async function run(action, message, destination) {
    if (pending.current || !active.current) return
    pending.current = true
    setIsPending(true)
    setError('')
    setNotice('')
    try {
      await action()
      if (!active.current) return
      if (destination) navigate(destination)
      else {
        await loadManageView()
        if (active.current) setNotice(message)
      }
    } catch (failure) {
      if (active.current) setError(failure instanceof Error ? failure.message : 'Unable to update request.')
    } finally {
      pending.current = false
      if (active.current) setIsPending(false)
    }
  }
  return {
    isPending,
    handleAcceptRequest: (request) => run(() => acceptNeedASubRequest(currentUser, request.id), 'Request accepted'),
    handleDeclineRequest: (request) => run(() => declineNeedASubRequest(currentUser, request.id), 'Request declined'),
    handleRemoveRequest: (request) => run(() => cancelNeedASubRequestByOwner(currentUser, request.id), 'Player removed'),
    cancelPost: () => run(() => cancelNeedASubPost(currentUser, post.id), '', '/need-a-sub'),
  }
}
