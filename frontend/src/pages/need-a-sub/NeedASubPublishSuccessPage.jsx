import { useEffect, useState } from 'react'
import { Link, useLocation, useNavigate, useParams } from 'react-router-dom'
import { AppPageShell } from '../../components/app/index.js'
import {
  AddressIcon,
  GameDateIcon,
  GameSpotsIcon,
  GameStatusIcon,
  GameTimeIcon,
} from '../../components/GameFactIcons.jsx'
import { useAuth } from '../../hooks/useAuth.js'
import { getNeedASubPost } from './needASubApi.js'
import {
  buildPostHeadline,
  buildPostSubtitle,
  formatDateWithYear,
  formatLocation,
  formatTimeRangeOnly,
} from './needASubFormatters.js'
import '../../styles/need-a-sub/NeedASub.css'

function NeedASubPublishSuccessPage() {
  const { postId } = useParams()
  const location = useLocation()
  const { appUser, currentUser } = useAuth()

  return (
    <PublicationResult
      key={`${postId}:${currentUser?.uid}:${appUser?.id}:${location.key}`}
      postId={postId}
      currentUser={currentUser}
      appUserId={appUser?.id}
      routedPost={location.state?.post}
    />
  )
}

function PublicationResult({ postId, currentUser, appUserId, routedPost }) {
  // The route key gives each destination its own opening time and load state.
  const [openedAt] = useState(() => Date.now())
  const publishedPost = routedPost?.id === postId
    && routedPost.owner_user_id === appUserId
    && routedPost.post_status === 'active'
    && routedPost.public_visibility_status === 'visible'
    && Date.parse(routedPost.starts_at) > openedAt
    ? routedPost : null

  const navigate = useNavigate()
  const [result, setResult] = useState({ status: 'loading', message: '' })

  useEffect(() => {
    if (publishedPost || !currentUser || !postId) return undefined
    let ignore = false

    getNeedASubPost(postId, currentUser).then(() => {
      // A readable post does not establish that this visitor published it.
      if (!ignore) navigate(`/need-a-sub/posts/${postId}`, { replace: true })
    }).catch((loadError) => {
      if (ignore) return
      const unavailable = [401, 403, 404].includes(loadError?.status)
      setResult({
        status: unavailable ? 'unavailable' : 'error',
        message: unavailable ? 'This post is no longer available.'
          : loadError instanceof Error ? loadError.message : 'Unable to load the post.',
      })
    })

    return () => { ignore = true }
  }, [currentUser, navigate, postId, publishedPost])

  return (
    <AppPageShell className="need-sub-page" mainClassName="need-sub-shell need-sub-success-shell">
      <section className="need-sub-publish-success" aria-labelledby="need-sub-publish-success-title">
        {publishedPost ? (
          <>
            <div className="need-sub-publish-success__mark" aria-hidden="true">
              <GameStatusIcon />
            </div>
            <div className="need-sub-publish-success__copy">
              <span>Post published</span>
              <h1 id="need-sub-publish-success-title">Sub post published</h1>
              <p>Your sub post is live. Players can now request the spot.</p>
            </div>
            <SuccessSummary post={publishedPost} />
          </>
        ) : (
          <div className="need-sub-publish-success__copy">
            <h1 id="need-sub-publish-success-title">
              {result.status === 'unavailable' ? 'Post unavailable'
                : result.status === 'error' ? 'Unable to load post' : 'Opening post'}
            </h1>
            {result.status === 'loading' ? <p role="status">Loading post...</p> : (
              <div role="alert" className="need-sub-alert need-sub-alert--error need-sub-publish-success__alert">
                {result.message}
              </div>
            )}
          </div>
        )}
        <div className="need-sub-publish-success__actions">
          {publishedPost && (
            <Link className="need-sub-primary" to={`/need-a-sub/posts/${postId}`}>
              View Post
              <span aria-hidden="true">→</span>
            </Link>
          )}
          <Link className="need-sub-create-secondary" to="/need-a-sub">
            Back to Need a Sub
          </Link>
        </div>
      </section>
    </AppPageShell>
  )
}

function SuccessSummary({ post }) {
  return (
    <div className="need-sub-publish-success__summary">
      <div className="need-sub-publish-success__summary-heading">
        <strong>{buildPostHeadline(post)}</strong>
        <span>{buildPostSubtitle(post)}</span>
      </div>

      <div className="need-sub-publish-success__facts">
        <SuccessFact icon={<GameDateIcon />} label={formatDateWithYear(post.starts_at)} />
        <SuccessFact icon={<GameTimeIcon />} label={formatTimeRangeOnly(post)} />
        <SuccessFact icon={<AddressIcon />} label={formatLocation(post, { includeStreet: true })} />
        <SuccessFact
          icon={<GameSpotsIcon />}
          label={`${post.confirmed_count || 0}/${post.subs_needed} spots filled`}
        />
      </div>
    </div>
  )
}

function SuccessFact({ icon, label }) {
  return (
    <span className="need-sub-publish-success__fact">
      {icon}
      <span>{label}</span>
    </span>
  )
}

export default NeedASubPublishSuccessPage
