import { useEffect, useRef, useState } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../../hooks/useAuth.js'
import { getAuthErrorMessage } from '../../lib/authErrors.js'
import { auth } from '../../lib/firebase.js'
import {
  getPostAuthNavigation,
  getBirthdayValidation,
  hasCompleteProfile,
  splitDisplayName,
  splitIsoDate,
} from '../../features/auth/authHelpers.js'
import { updateSignupProfile } from './finishProfileApi.js'

export function useFinishProfileForm() {
  const navigate = useNavigate()
  const location = useLocation()
  const {
    appUser,
    cleanupUnfinishedSignup,
    currentUser,
    isLoading,
    pendingSignup,
    syncCurrentFirebaseUser,
    settleGoogleSignupRedirect,
    signUpWithEmail,
    updateAppUser,
  } = useAuth()
  const uid = currentUser?.uid || ''
  const [formEdits, setFormEdits] = useState({ owner: uid, values: {} })
  const [status, setStatus] = useState('idle')
  const [feedback, setFeedback] = useState({ owner: uid, message: '', field: '' })
  const [previousUid, setPreviousUid] = useState(uid)
  if (previousUid !== uid) {
    setPreviousUid(uid)
    // Discard the old form's feedback, retaining any fresh failure for this UID.
    setFeedback((previous) => previous.owner === uid
      ? previous : { owner: uid, message: '', field: '' })
  }
  const error = feedback.owner === uid ? feedback.message : ''
  const invalidField = feedback.owner === uid ? feedback.field : ''
  const operation = useRef(null)
  const mounted = useRef(false)
  const returnPath = typeof location.state?.from === 'string' ? location.state.from : ''
  const displayName = splitDisplayName(currentUser?.displayName)
  const birthday = splitIsoDate(appUser?.date_of_birth)
  // Session refreshes may fill untouched fields, but never replace typed values.
  // Edits from another signed-in account are never displayed for this account.
  const form = {
    firstName: appUser?.first_name ?? displayName.firstName,
    lastName: appUser?.last_name ?? displayName.lastName,
    birthMonth: birthday.month,
    birthDay: birthday.day,
    birthYear: birthday.year,
    ...(formEdits.owner === uid ? formEdits.values : {}),
  }
  function setError(message) {
    const owner = auth.currentUser?.uid || ''
    setFeedback((previous) => ({
      owner, message, field: previous.owner === owner ? previous.field : '',
    }))
  }
  function setInvalidField(field) {
    const owner = auth.currentUser?.uid || ''
    setFeedback((previous) => ({
      owner, field, message: previous.owner === owner ? previous.message : '',
    }))
  }
  function edit(field, value) {
    setFormEdits((previous) => ({
      owner: uid,
      values: { ...(previous.owner === uid ? previous.values : {}), [field]: value },
    }))
  }

  useEffect(() => {
    mounted.current = true
    return () => {
      mounted.current = false
      if (operation.current) operation.current.cancelled = true
    }
  }, [])
  useEffect(() => {
    const request = operation.current
    // Signing out is expected when successful Back cleanup deletes this identity.
    if (request && (request.uid || '') !== uid
      && !(request.kind === 'cleanup' && !uid)) {
      request.cancelled = true
      operation.current = null
      setStatus('idle')
    }
  }, [uid])
  useEffect(() => {
    if (!isLoading && !appUser?.id && !pendingSignup && !currentUser) {
      navigate('/create-account', { replace: true, state: { from: returnPath } })
    }
  }, [appUser?.id, currentUser, isLoading, navigate, pendingSignup, returnPath])
  useEffect(() => {
    if (currentUser && !pendingSignup) settleGoogleSignupRedirect()
  }, [currentUser, pendingSignup, settleGoogleSignupRedirect])

  function isPending(request) {
    return mounted.current && operation.current === request && !request.cancelled
  }
  function isCurrent(request) {
    return isPending(request) && (auth.currentUser?.uid || '') === (request.uid || '')
  }
  function release(request) {
    if (operation.current === request) {
      operation.current = null
      if (mounted.current) setStatus('idle')
    }
  }

  async function handleBackFromProfile() {
    if (operation.current || isLoading) return
    const request = { kind: 'cleanup', uid: currentUser?.uid, cancelled: false }
    operation.current = request
    setStatus('submitting')
    setError('')
    setInvalidField('')
    const canReturn = () => mounted.current && operation.current === request && !request.cancelled
      && (!auth.currentUser || auth.currentUser.uid === request.uid)
    try {
      if (currentUser && !hasCompleteProfile(appUser)) await cleanupUnfinishedSignup()
      if (canReturn()) navigate('/create-account', { state: { from: returnPath } })
    } catch {
      if (canReturn()) setError('Could not cancel sign-up. Please try again.')
    } finally {
      release(request)
    }
  }

  async function handleFinishProfile(event) {
    event.preventDefault()
    if (operation.current || isLoading) return
    setError('')
    setInvalidField('')
    const firstName = form.firstName.trim()
    const lastName = form.lastName.trim()
    const birthdayValidation = getBirthdayValidation(form.birthMonth, form.birthDay, form.birthYear)
    for (const [field, value, label] of [['firstName', firstName, 'first'], ['lastName', lastName, 'last']]) {
      if (!value || [...value].length > 100) {
        setInvalidField(field)
        setError(!value ? `Enter your ${label} name.` : `Your ${label} name must be 100 characters or fewer.`)
        return
      }
    }
    if (!birthdayValidation.isValid) {
      setInvalidField('birthday')
      setError(birthdayValidation.message)
      return
    }

    const request = { kind: 'save', uid: currentUser?.uid, email: pendingSignup?.email, cancelled: false }
    operation.current = request
    setStatus('submitting')
    try {
      let userToUpdate = appUser
      let firebaseUserToUpdate = currentUser
      if (!userToUpdate?.id) {
        // A previous attempt may already have created Firebase's identity.
        if (currentUser) userToUpdate = await syncCurrentFirebaseUser()
        else if (pendingSignup) {
          userToUpdate = await signUpWithEmail(pendingSignup.email, pendingSignup.password, (created) => {
            if (!isPending(request) || (auth.currentUser?.uid || '') !== (request.uid || '')) {
              request.cancelled = true
              throw new Error('The signed-in account changed.')
            }
            request.uid = created.uid
            firebaseUserToUpdate = created
            setFormEdits({ owner: created.uid, values: form })
          })
        } else {
          navigate('/create-account', { replace: true, state: { from: returnPath } })
          return
        }
      }
      if (!isCurrent(request)) return
      if (!userToUpdate?.id) throw new Error('Profile sync did not finish.')
      const updatedUser = await updateSignupProfile(firebaseUserToUpdate, {
        dateOfBirth: birthdayValidation.value, firstName, lastName,
      })
      if (!isCurrent(request)) return
      updateAppUser(updatedUser)
      const next = getPostAuthNavigation(updatedUser, returnPath)
      navigate(next.to, { replace: true, state: next.state })
    } catch (requestError) {
      if (isCurrent(request)) setError(getAuthErrorMessage(requestError))
    } finally {
      release(request)
    }
  }

  const isSubmitting = status === 'submitting'
  return {
    ...form,
    error,
    invalidField,
    handleBackFromProfile,
    handleFinishProfile,
    isDisabled: isLoading || isSubmitting,
    isSubmitting,
    setFirstName: (value) => edit('firstName', value),
    setLastName: (value) => edit('lastName', value),
    setBirthMonth: (value) => edit('birthMonth', value),
    setBirthDay: (value) => edit('birthDay', value),
    setBirthYear: (value) => edit('birthYear', value),
  }
}
