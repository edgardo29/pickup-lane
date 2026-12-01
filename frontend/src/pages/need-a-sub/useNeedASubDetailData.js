import { useCallback, useEffect, useRef, useState } from 'react'
import { getNeedASubPost, listMyNeedASubRequests, listNeedASubPostRequests } from './needASubApi.js'
import { ApiRequestError } from '../../lib/apiClient.js'

export function useNeedASubDetailData({ appUser, currentUser, postId }) {
  const [post, setPost] = useState(null)
  const [myRequests, setMyRequests] = useState([])
  const [ownerRequests, setOwnerRequests] = useState([])
  const [isLoading, setIsLoading] = useState(true)
  const [isUnavailable, setIsUnavailable] = useState(false)
  const [error, setError] = useState('')
  const [requestsError, setRequestsError] = useState('')
  const [requestsReady, setRequestsReady] = useState(false)
  const [requestsLoading, setRequestsLoading] = useState(false)
  const generation = useRef(0)
  const postRef = useRef(null)
  const ownerId = appUser?.id

  const loadRequests = useCallback(async (record, attempt) => {
    setRequestsLoading(true)
    setRequestsError('')
    setRequestsReady(false)
    try {
      const isOwner = ownerId === record.owner_user_id
      const rows = isOwner
        ? await listNeedASubPostRequests(currentUser, postId)
        : await listMyNeedASubRequests(currentUser, postId)
      if (attempt !== generation.current) return
      setMyRequests(isOwner ? [] : rows)
      setOwnerRequests(isOwner ? rows : [])
      setRequestsReady(true)
    } catch (failure) {
      if (attempt !== generation.current) return
      setRequestsError(failure instanceof Error ? failure.message : 'Unable to load requests.')
    } finally {
      if (attempt === generation.current) setRequestsLoading(false)
    }
  }, [currentUser, ownerId, postId])

  const loadDetail = useCallback(async () => {
    if (!currentUser) return
    const attempt = ++generation.current
    if (!postRef.current) setIsLoading(true)
    setIsUnavailable(false)
    setError('')
    setRequestsReady(false)
    try {
      const record = await getNeedASubPost(postId, currentUser)
      if (attempt !== generation.current) return
      postRef.current = record
      setPost(record)
      setIsLoading(false)
      await loadRequests(record, attempt)
    } catch (failure) {
      if (attempt !== generation.current) return
      if (failure instanceof ApiRequestError && failure.status === 404) {
        postRef.current = null
        setPost(null)
        setMyRequests([])
        setOwnerRequests([])
        setIsUnavailable(true)
      } else {
        setError(failure instanceof Error ? failure.message : 'Unable to load post.')
      }
    } finally {
      if (attempt === generation.current) setIsLoading(false)
    }
  }, [currentUser, loadRequests, postId])

  const retryRequests = useCallback(() => {
    if (postRef.current) return loadRequests(postRef.current, ++generation.current)
    return undefined
  }, [loadRequests])

  useEffect(() => {
    const timer = window.setTimeout(() => { loadDetail() }, 0)
    return () => { window.clearTimeout(timer); generation.current += 1 }
  }, [loadDetail])

  return { error, isLoading, isUnavailable, loadDetail, myRequests, ownerRequests,
    post, setError, requestsError, requestsReady, requestsLoading, retryRequests }
}
