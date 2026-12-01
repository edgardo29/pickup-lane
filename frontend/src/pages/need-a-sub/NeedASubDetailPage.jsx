import { useEffect, useMemo, useRef, useState } from 'react'
import { Link, Navigate, useLocation, useNavigate, useParams } from 'react-router-dom'
import { AppPageShell } from '../../components/app/index.js'
import { useAuth } from '../../hooks/useAuth.js'
import {
  cancelNeedASubRequest,
  requestNeedASubSpot,
} from './needASubApi.js'
import {
  NeedASubChatModal,
  NeedASubChatSection,
} from './NeedASubChat.jsx'
import { NeedASubCancelPostModal } from './NeedASubCancelPostModal.jsx'
import NeedASubDetailContent from './NeedASubDetailContent.jsx'
import { NeedASubManageRequestsModal } from './NeedASubManageRequestsModal.jsx'
import { MAX_WAITLIST_REQUESTS_PER_POST } from './needASubData.js'
import { countHeldSpots } from './needASubSelectors.js'
import { NeedASubDetailSkeleton } from './NeedASubSkeleton.jsx'
import { useNeedASubChat } from './useNeedASubChat.js'
import { useNeedASubManageActions } from './useNeedASubManageActions.js'
import { useNeedASubDetailData } from './useNeedASubDetailData.js'
import '../../styles/need-a-sub/NeedASub.css'

function NeedASubDetailPage() {
  const { postId } = useParams()
  const { appUser, currentUser } = useAuth()
  return <NeedASubDetailView key={`${postId}:${currentUser?.uid}:${appUser?.id}`} />
}

function NeedASubDetailView() {
  const { postId } = useParams()
  const location = useLocation()
  const navigate = useNavigate()
  const { appUser, currentUser } = useAuth()
  const [isActing, setIsActing] = useState(false)
  const [isCancelPostModalOpen, setIsCancelPostModalOpen] = useState(false)
  const [isCancellingPost, setIsCancellingPost] = useState(false)
  const [isManageRequestsOpen, setIsManageRequestsOpen] = useState(false)
  const [selectedPositionId, setSelectedPositionId] = useState('')
  const [notice, setNotice] = useState('')
  const [now, setNow] = useState(Date.now)
  const active = useRef(true)
  const acting = useRef(false)
  useEffect(() => { active.current = true; return () => { active.current = false } }, [])
  const {
    error,
    isLoading,
    isUnavailable,
    loadDetail,
    myRequests,
    ownerRequests,
    post,
    setError, requestsError, requestsReady, requestsLoading, retryRequests,
  } = useNeedASubDetailData({
    appUser,
    currentUser,
    postId,
  })

  const postRequests = useMemo(
    () => myRequests.filter((request) => request.sub_post_id === postId),
    [myRequests, postId],
  )
  const activeRequest = useMemo(
    () =>
      postRequests.find((request) =>
        ['pending', 'confirmed', 'sub_waitlist'].includes(request.request_status),
      ),
    [postRequests],
  )
  const isOwner = Boolean(appUser?.id && post?.owner_user_id === appUser.id)
  const chatAccess = getNeedASubChatAccessState({ activeRequest, currentUser, isOwner, post, now })
  const subChat = useNeedASubChat({
    appUser,
    canOpenSubChat: chatAccess.canOpen,
    firebaseUser: currentUser,
    onError: setError,
    postId,
  })
  const isUpcomingPost = post?.starts_at
    ? Date.parse(post.starts_at) > now
    : false
  const canUseOwnerActions = Boolean(
    isOwner &&
    post?.post_status === 'active' &&
    isUpcomingPost,
  )
  const canCancelPost = canUseOwnerActions
  const canEditPost = canUseOwnerActions
  const canManageRequests = canUseOwnerActions && requestsReady
  const canRequest = Boolean(
    currentUser &&
    post?.post_status === 'active' &&
    isUpcomingPost && requestsReady && appUser?.account_status !== 'suspended' &&
    !isOwner &&
    !activeRequest,
  )
  const canSelectSpot = Boolean(
    post?.post_status === 'active' &&
    isUpcomingPost && requestsReady && appUser?.account_status !== 'suspended' &&
    !isOwner &&
    !activeRequest,
  )
  const effectiveSelectedPositionId = selectedPositionId || post?.positions?.[0]?.id || ''
  const selectedPosition = (post?.positions || [])
    .find((position) => position.id === effectiveSelectedPositionId)
  const selectedPositionNeedsWaitlist = selectedPosition
    ? countHeldSpots(selectedPosition) >= selectedPosition.spots_needed
    : false
  const isPostWaitlistFull = Number(post?.sub_waitlist_count || 0) >= MAX_WAITLIST_REQUESTS_PER_POST
  const canSubmitRequest = Boolean(
    canRequest &&
    selectedPosition &&
    (!selectedPositionNeedsWaitlist || !isPostWaitlistFull),
  )
  const requestNotice = notice && !isOwner
    ? notice
    : ''
  const ownerNotice = notice && isOwner
    ? notice
    : ''
  const {
    cancelPost, isPending: isManaging,
    handleAcceptRequest,
    handleDeclineRequest,
    handleRemoveRequest,
  } = useNeedASubManageActions({
    currentUser,
    loadManageView: loadDetail,
    navigate,
    post,
    setError,
    setNotice,
  })
  const chatSection = post ? (
    <NeedASubChatSection
      canOpen={chatAccess.canOpen}
      disabledReason={chatAccess.disabledReason}
      isOpening={subChat.isOpening}
      unreadCount={subChat.unreadCount}
      onOpen={subChat.openChat}
    />
  ) : null

  useEffect(() => {
    const routedNotice = location.state?.needASubNotice
    if (!routedNotice) {
      return undefined
    }

    const timerId = window.setTimeout(() => {
      setNotice(routedNotice)
      navigate(location.pathname, { replace: true })
    }, 0)

    return () => window.clearTimeout(timerId)
  }, [location.pathname, location.state, navigate])

  // The sign-in arrival mark applies only to the first load. Once the post has
  // shown, a later unavailable result shows the unavailable message.
  useEffect(() => {
    if (post && location.state?.authReturn) {
      navigate(location.pathname, { replace: true })
    }
  }, [location.pathname, location.state, navigate, post])

  async function runAction(action, successMessage) {
    if (acting.current || !active.current) return
    acting.current = true
    setIsActing(true)
    setNotice('')
    setError('')

    try {
      await action()
      if (!active.current) return
      setNotice(successMessage)
      await loadDetail()
    } catch (actionError) {
      if (active.current) setError(actionError instanceof Error ? actionError.message : 'Unable to update request.')
    } finally {
      acting.current = false
      if (active.current) setIsActing(false)
    }
  }

  function openManageRequests() {
    setNotice('')
    setError('')
    setIsManageRequestsOpen(true)
  }

  async function confirmCancelPost() {
    if (isCancellingPost) {
      return
    }

    setIsCancellingPost(true)

    try {
      await cancelPost()
    } finally {
      if (active.current) setIsCancellingPost(false)
    }
  }

  useEffect(() => {
    if (!post) return undefined
    const boundaries = [Date.parse(post.starts_at), Date.parse(post.ends_at) + 24 * 60 * 60 * 1000 + 1]
    const next = boundaries.filter((deadline) => deadline > now).sort((a, b) => a - b)[0]
    if (!next) return undefined
    const timer = window.setTimeout(() => setNow(Date.now()), Math.min(next - Date.now(), 2147483647))
    return () => window.clearTimeout(timer)
  }, [now, post])

  const detailWindowClosed = post && now > Date.parse(post.ends_at) + 24 * 60 * 60 * 1000
  if (!currentUser) return <Navigate to="/sign-in" replace state={{ from: `/need-a-sub/posts/${postId}` }} />

  // Arriving straight from sign-in at a post that is no longer available
  // follows the game-discovery fallback instead of the unavailable message.
  if (isUnavailable && location.state?.authReturn) {
    return <Navigate to="/games" replace />
  }

  return (
    <AppPageShell className="need-sub-page" mainClassName="need-sub-shell need-sub-detail-shell">
        <div className="need-sub-detail-top">
          <Link className="need-sub-back-link" to="/need-a-sub">← Back</Link>
        </div>

        {(error || ownerNotice) && (
          <div role={error ? 'alert' : 'status'} className={`need-sub-alert ${error ? 'need-sub-alert--error' : ''}`}>
            {error || ownerNotice}
          </div>
        )}

        {requestsError && <div role="alert" className="need-sub-alert need-sub-alert--error">
          {requestsError} <button type="button" disabled={requestsLoading} onClick={retryRequests}>Retry requests</button>
        </div>}
        {requestsLoading && !requestsError && <p role="status">Loading requests...</p>}
        {isLoading ? (
          <NeedASubDetailSkeleton />
        ) : isUnavailable || detailWindowClosed ? (
          <div className="need-sub-empty">
            <strong>This post isn't available right now.</strong>
            <span>Browse other Need a Sub posts.</span>
            <Link className="need-sub-back-link" to="/need-a-sub">Browse Need a Sub</Link>
          </div>
        ) : !post ? (
          <div className="need-sub-empty">
            <strong>{error ? 'Could not load post.' : 'Post not found.'}</strong>
            <span>Go back to Need a Sub and choose another post.</span>
          </div>
        ) : (
          <NeedASubDetailContent
            activeRequest={activeRequest}
            canRequest={canRequest}
            canSubmitRequest={canSubmitRequest}
            canSelectSpot={canSelectSpot}
            canCancelPost={canCancelPost}
            canEditPost={canEditPost}
            canManageRequests={canManageRequests && !isManaging}
            requestsReady={requestsReady}
            canCancelRequest={requestsReady && isUpcomingPost && post.post_status === 'active'}
            chatSection={chatSection}
            currentUser={currentUser}
            isActing={isActing}
            isOwner={isOwner}
            isPostWaitlistFull={isPostWaitlistFull}
            onCancelRequest={() =>
              runAction(
                () => cancelNeedASubRequest(currentUser, activeRequest.id),
                activeRequest.request_status === 'sub_waitlist'
                  ? 'Left waitlist'
                  : 'Request canceled',
              )
            }
            onCancelPost={() => setIsCancelPostModalOpen(true)}
            onManageRequests={openManageRequests}
            onRequestSpot={() =>
              runAction(
                () => requestNeedASubSpot(currentUser, post.id, selectedPosition.id),
                selectedPositionNeedsWaitlist
                  ? 'Added to waitlist'
                  : 'Request sent',
              )
            }
            onSelectPosition={setSelectedPositionId}
            ownerRequests={ownerRequests}
            post={post}
            requestNotice={requestNotice}
            selectedPositionId={effectiveSelectedPositionId}
            selectedPositionNeedsWaitlist={selectedPositionNeedsWaitlist}
          />
        )}
        {subChat.isOpen && chatAccess.canOpen && (
          <NeedASubChatModal
            currentUserId={appUser?.id}
            draft={subChat.draft}
            error={subChat.error}
            hasMoreMessages={subChat.hasMoreMessages}
            isLoadingOlder={subChat.isLoadingOlder}
            isSending={subChat.isSending}
            isLoadingMessages={subChat.isLoadingMessages}
            historyError={subChat.historyError}
            onRetryMessages={subChat.retryMessages}
            maxLength={subChat.maxLength}
            messages={subChat.messages}
            onChangeDraft={subChat.setDraft}
            onClose={subChat.closeChat}
            onLoadOlder={subChat.loadOlderMessages}
            onSend={subChat.sendMessage}
          />
        )}
        {isManageRequestsOpen && post && canUseOwnerActions && (
          <NeedASubManageRequestsModal
            error={error}
            isPending={isManaging}
            notice={ownerNotice}
            onAcceptRequest={handleAcceptRequest}
            onClose={() => { if (!isManaging) setIsManageRequestsOpen(false) }}
            onDeclineRequest={handleDeclineRequest}
            onRemoveRequest={handleRemoveRequest}
            post={post}
            requests={ownerRequests}
          />
        )}
        {isCancelPostModalOpen && (
          <NeedASubCancelPostModal
            error={error}
            isCancelling={isCancellingPost || isManaging}
            onClose={() => setIsCancelPostModalOpen(false)}
            onConfirm={confirmCancelPost}
          />
        )}
    </AppPageShell>
  )
}

export default NeedASubDetailPage

function getNeedASubChatAccessState({
  activeRequest,
  currentUser,
  isOwner,
  post, now,
}) {
  if (!post || !currentUser) {
    return {
      canOpen: false,
      disabledReason: 'Chat available for confirmed players only.',
    }
  }

  if (!isNeedASubChatWindowOpen(post, now)) {
    return {
      canOpen: false,
      disabledReason: 'Chat closed.',
    }
  }

  if (isOwner || activeRequest?.request_status === 'confirmed') {
    return {
      canOpen: true,
      disabledReason: '',
    }
  }

  return {
    canOpen: false,
    disabledReason: 'Chat available for confirmed players only.',
  }
}

function isNeedASubChatWindowOpen(post, now) {
  if (!post || ['cancelled', 'removed'].includes(post.post_status)) {
    return false
  }

  const endTime = post.ends_at || post.starts_at
  if (!endTime) {
    return false
  }

  const closesAt = Date.parse(endTime) + 24 * 60 * 60 * 1000
  return now <= closesAt
}
