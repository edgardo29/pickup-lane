import { useRef, useState } from 'react'
import {
  getCommunityPublishAttempt,
  patchHostEditGame,
  publishCommunityGame,
  upsertHostCommunityGameDetails,
} from './createGameApi.js'
import {
  buildCommunityGameDetailPayload,
  buildCommunityPublishPayload,
  buildHostEditPayload,
} from './createGamePayloads.js'
import { getPriceCents } from './createGamePayment.js'
import { validateCreateGame } from './createGameValidation.js'
import { stripePromise } from '../../lib/stripe.js'

const PUBLISH_FEE_CHANGED_CODE = 'PUBLISH.FEE_CHANGED'
const PUBLISH_ATTEMPT_POLL_COUNT = 12
const PUBLISH_ATTEMPT_POLL_DELAY_MS = 1200

function wait(milliseconds) {
  return new Promise((resolve) => window.setTimeout(resolve, milliseconds))
}

export function useCreateGamePublish({
  currentUser,
  firebaseUser,
  form,
  gameId,
  isEditMode,
  isHostEmailVerified,
  navigate,
  onPublishFeeChanged,
  paymentMethod,
  publishFee,
  savedPrice,
  setActiveStep,
  setCreatedGameId,
}) {
  const [status, setStatus] = useState('idle')
  const [publishError, setPublishError] = useState('')
  const [stepError, setStepError] = useState('')
  // A fee payment still confirming when the page stopped waiting. Check again
  // asks about this attempt; publishing again would start a second payment.
  const [pendingAttemptId, setPendingAttemptId] = useState('')
  // The last game and community-detail changes the server accepted while
  // editing, so a retry repeats only the part that has not been saved.
  const savedEditPayloadsRef = useRef({ game: '', details: '' })

  function clearPublishFeedback() {
    setStepError('')
    setPublishError('')
  }

  async function pollPublishAttempt(attemptId) {
    for (let attempt = 0; attempt < PUBLISH_ATTEMPT_POLL_COUNT; attempt += 1) {
      const latestStatus = await getCommunityPublishAttempt(firebaseUser, attemptId)

      if (latestStatus.status === 'published' && latestStatus.created_game_id) {
        setPendingAttemptId('')
        setCreatedGameId(latestStatus.created_game_id)
        setStatus('published')
        return latestStatus
      }

      if (latestStatus.status === 'failed') {
        setPendingAttemptId('')
        throw new Error(
          latestStatus.error_message || 'Publish fee payment could not be confirmed.',
        )
      }

      await wait(PUBLISH_ATTEMPT_POLL_DELAY_MS)
    }

    setPendingAttemptId(attemptId)
    throw new Error('Your publish fee is still confirming. Check again in a moment.')
  }

  async function checkPendingPublish() {
    if (!pendingAttemptId || status === 'publishing') {
      return
    }

    setStatus('publishing')
    setPublishError('')
    try {
      await pollPublishAttempt(pendingAttemptId)
    } catch (error) {
      setStatus('idle')
      setPublishError(error instanceof Error ? error.message : 'Unable to check the publish fee.')
    }
  }

  async function handlePublishResult(result) {
    if (result.status === 'published' && result.game?.id) {
      setCreatedGameId(result.game.id)
      setStatus('published')
      return
    }

    if (!result.attempt_id) {
      throw new Error(result.error_message || 'Unable to publish game.')
    }

    if (result.status === 'failed') {
      throw new Error(result.error_message || 'Publish fee payment could not be confirmed.')
    }

    if (result.status === 'requires_action') {
      if (!result.client_secret) {
        throw new Error('Secure payment authentication could not be started.')
      }

      const stripe = await stripePromise
      if (!stripe) {
        throw new Error('Secure payment is not ready. Please try again.')
      }

      const nextActionResult = await stripe.handleNextAction({
        clientSecret: result.client_secret,
      })
      if (nextActionResult.error) {
        throw new Error(
          nextActionResult.error.message || 'Payment authentication failed.',
        )
      }
    }

    await pollPublishAttempt(result.attempt_id)
  }

  // The game and its community details save separately. Each part is sent only
  // if it changed since the server last accepted it, and success is reported
  // only once both are saved.
  async function saveEdit() {
    const gamePayload = buildHostEditPayload(form)
    const detailsPayload = buildCommunityGameDetailPayload(form)
    const gameKey = JSON.stringify(gamePayload)
    const detailsKey = JSON.stringify(detailsPayload)
    const saved = savedEditPayloadsRef.current

    async function saveGame(failureMessage) {
      if (saved.game === gameKey) return
      try {
        await patchHostEditGame(firebaseUser, gameId, gamePayload)
      } catch (error) {
        throw new Error(failureMessage(getErrorMessage(error)), { cause: error })
      }
      saved.game = gameKey
    }

    async function saveDetails(failureMessage) {
      if (saved.details === detailsKey) return
      try {
        await upsertHostCommunityGameDetails(firebaseUser, gameId, detailsPayload)
      } catch (error) {
        throw new Error(failureMessage(getErrorMessage(error)), { cause: error })
      }
      saved.details = detailsKey
    }

    // A free game becoming paid saves its payment methods first, so players
    // never see a paid game without a way to pay the host.
    if (Number(savedPrice) === 0 && getPriceCents(form) > 0) {
      await saveDetails((reason) => `Your changes were not saved. ${reason}`)
      await saveGame((reason) => (
        'Your payment details were saved, but the game changes were not. ' +
        `${reason} Save again to retry the game changes.`
      ))
    } else {
      await saveGame((reason) => `Your game changes were not saved. ${reason}`)
      await saveDetails((reason) => (
        'Your game changes were saved, but the payment details were not. ' +
        `${reason} Save again to retry the payment details.`
      ))
    }

    navigate(`/games/${gameId}`)
  }

  async function submitGame() {
    if (!currentUser) {
      return
    }

    if (!isHostEmailVerified) {
      setPublishError(isEditMode ? 'Verify your email before saving changes.' : 'Verify your email before publishing.')
      return
    }

    const error = validateCreateGame(form)
    if (error) {
      setPublishError('')
      setStepError(error.message)
      setActiveStep(error.step)
      return
    }

    setStatus('publishing')
    setPublishError('')

    try {
      if (isEditMode) {
        await saveEdit()
        return
      }

      const publishResult = await publishCommunityGame(
        firebaseUser,
        buildCommunityPublishPayload(form, paymentMethod, publishFee.amountCents),
      )
      await handlePublishResult(publishResult)
    } catch (error) {
      setStatus('idle')
      setPublishError(error instanceof Error ? error.message : 'Unable to publish game.')
      // The fee changed since review: show the corrected fee before any retry.
      if (error?.code === PUBLISH_FEE_CHANGED_CODE) {
        onPublishFeeChanged()
      }
    }
  }

  return {
    checkPendingPublish,
    clearPublishFeedback,
    pendingAttemptId,
    publishError,
    setStepError,
    status,
    stepError,
    submitGame,
  }
}

function getErrorMessage(error) {
  return error instanceof Error && error.message ? error.message : 'Please try again.'
}
