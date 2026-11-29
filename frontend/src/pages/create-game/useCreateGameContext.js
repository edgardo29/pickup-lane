import { useCallback, useEffect, useRef, useState } from 'react'
import {
  loadCommunityPublishFee,
  loadEditableGame,
  loadUserPaymentMethods,
} from './createGameApi.js'
import { useVerificationFormState } from '../../features/email-verification/useVerificationFormState.js'
import { getPreferredPaymentMethod } from '../../lib/paymentMethodCards.js'
import { initialForm } from './createGameData.js'
import { mapGameToForm } from './createGameMappers.js'

export function useCreateGameContext({
  appUser,
  firebaseUser,
  gameId,
  isEditMode,
  isLoading,
  onVerifiedHostRefresh,
  refreshCurrentUserVerification,
}) {
  const { form, setForm, preserveForVerification } = useVerificationFormState({
    userId: firebaseUser?.uid, destination: '/create-game', initialForm, enabled: !isEditMode,
  })
  const initializedEditRef = useRef('')
  const [formBaseline, setFormBaseline] = useState(initialForm)
  const [currentUser, setCurrentUser] = useState(null)
  const [paymentMethod, setPaymentMethod] = useState(null)
  // The publish fee review shows, as verified by the server: idle, loading,
  // ready, or error. Publishing is offered only once it is ready.
  const [publishFee, setPublishFee] = useState(EMPTY_PUBLISH_FEE)
  const publishFeeRequestRef = useRef(0)
  const [createdGameId, setCreatedGameId] = useState('')
  const [loadError, setLoadError] = useState('')
  const [isContextLoading, setIsContextLoading] = useState(false)
  // Changing this reloads the host's saved cards and publish fee.
  const [contextReloadCount, setContextReloadCount] = useState(0)
  // Review's own check of the saved cards: idle, checking, or error.
  const [savedCardsCheck, setSavedCardsCheck] = useState('idle')
  const savedCardsRequestRef = useRef(0)
  const blockedVerificationRefreshRef = useRef('')

  const loadPublishFee = useCallback(async () => {
    if (isEditMode || !firebaseUser) {
      return
    }

    const requestId = publishFeeRequestRef.current + 1
    publishFeeRequestRef.current = requestId
    setPublishFee({ ...EMPTY_PUBLISH_FEE, status: 'loading' })
    try {
      const fee = await loadCommunityPublishFee(firebaseUser)
      if (publishFeeRequestRef.current === requestId) {
        setPublishFee({
          amountCents: fee.amount_cents,
          error: '',
          status: 'ready',
          waiverReason: fee.waiver_reason,
        })
      }
    } catch {
      if (publishFeeRequestRef.current === requestId) {
        setPublishFee({
          ...EMPTY_PUBLISH_FEE,
          error: 'Your publish fee could not be checked.',
          status: 'error',
        })
      }
    }
  }, [firebaseUser, isEditMode])

  // Re-reads only the saved cards, e.g. after the host adds one in another tab.
  const recheckSavedCards = useCallback(async () => {
    const requestId = savedCardsRequestRef.current + 1
    savedCardsRequestRef.current = requestId
    setSavedCardsCheck('checking')
    try {
      const paymentMethods = await loadUserPaymentMethods(firebaseUser)
      if (savedCardsRequestRef.current === requestId) {
        setPaymentMethod(getPreferredPaymentMethod(paymentMethods))
        setSavedCardsCheck('idle')
      }
    } catch {
      if (savedCardsRequestRef.current === requestId) {
        setSavedCardsCheck('error')
      }
    }
  }, [firebaseUser])

  useEffect(() => {
    let ignore = false

    async function loadVerifiedContext(effectiveAppUser) {
      // Saved cards and the publish fee are only for publishing a new game.
      // Editing charges no fee, and a suspended host, who may still edit, cannot
      // load either.
      const [paymentMethods, gameContext] = await Promise.all([
        isEditMode ? Promise.resolve([]) : loadUserPaymentMethods(firebaseUser),
        isEditMode
          ? loadEditableGame(firebaseUser, gameId, effectiveAppUser.id)
          : Promise.resolve(null),
      ])

      if (ignore) {
        return
      }

      setCurrentUser(effectiveAppUser)
      // The default card when it is usable, otherwise the first usable card.
      setPaymentMethod(getPreferredPaymentMethod(paymentMethods))
      // A failed fee check shows its own error and Retry on review.
      loadPublishFee()

      const editKey = `${effectiveAppUser.id}:${gameId}`
      if (gameContext && initializedEditRef.current !== editKey) {
        const editableForm = mapGameToForm(
          gameContext.game,
          gameContext.venue,
          gameContext.communityDetails,
        )
        initializedEditRef.current = editKey
        setForm(editableForm)
        setFormBaseline(editableForm)
      }
    }

    async function refreshBlockedHost() {
      const refreshedAppUser = await refreshCurrentUserVerification().catch(() => null)

      if (!refreshedAppUser?.email_verified_at || ignore) {
        return
      }

      onVerifiedHostRefresh(refreshedAppUser.id)
      await loadVerifiedContext(refreshedAppUser)
    }

    async function loadCreateGameContext() {
      try {
        if (isLoading) {
          return
        }

        if (!appUser?.id) {
          throw new Error('Sign in to create a game.')
        }

        if (!ignore) {
          setLoadError('')
          setCurrentUser(appUser)
        }

        if (!isEditMode && !appUser.email_verified_at) {
          if (!ignore) {
            setPaymentMethod(null)
            setPublishFee(EMPTY_PUBLISH_FEE)
            setCreatedGameId('')
          }

          if (blockedVerificationRefreshRef.current !== appUser.id) {
            blockedVerificationRefreshRef.current = appUser.id
            refreshBlockedHost()
          }
          return
        }

        blockedVerificationRefreshRef.current = ''
        if (!ignore) {
          setIsContextLoading(true)
        }
        await loadVerifiedContext(appUser)
      } catch (error) {
        if (!ignore) {
          setLoadError(
            isEditMode
              ? (error instanceof Error ? error.message : 'Unable to load this game.')
              : 'Your saved cards could not be loaded.',
          )
        }
      } finally {
        if (!ignore) {
          setIsContextLoading(false)
        }
      }
    }

    loadCreateGameContext()

    return () => {
      ignore = true
      // Fee and card answers for an earlier account or page load are ignored.
      publishFeeRequestRef.current += 1
      savedCardsRequestRef.current += 1
    }
  }, [
    appUser,
    contextReloadCount,
    firebaseUser,
    gameId,
    isEditMode,
    isLoading,
    loadPublishFee,
    onVerifiedHostRefresh,
    refreshCurrentUserVerification,
    setForm,
  ])

  return {
    createdGameId,
    currentUser,
    form,
    formBaseline,
    isContextLoading,
    loadError,
    paymentMethod,
    preserveForVerification,
    publishFee,
    recheckSavedCards,
    reloadContext: () => setContextReloadCount((count) => count + 1),
    reloadPublishFee: loadPublishFee,
    savedCardsCheck,
    setCreatedGameId,
    setForm,
  }
}

const EMPTY_PUBLISH_FEE = { amountCents: null, error: '', status: 'idle', waiverReason: '' }
