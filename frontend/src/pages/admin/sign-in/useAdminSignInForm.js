import { useEffect, useRef, useState } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import { isValidEmail } from '../../../features/auth/authHelpers.js'
import { useAuth } from '../../../hooks/useAuth.js'
import { getAuthErrorMessage } from '../../../lib/authErrors.js'
import { auth } from '../../../lib/firebase.js'
import { fetchAdminMe } from '../shared/adminApi.js'
import {
  canAccessAdminPath,
  getDefaultAdminPath,
} from '../shared/adminWorkspaceData.js'

const ADMIN_ACCESS_ERROR = 'This account does not have staff access.'

function getAdminReturnPath(from, adminAccess) {
  const defaultPath = getDefaultAdminPath(adminAccess)

  if (typeof from !== 'string') {
    return defaultPath
  }

  if (!from.startsWith('/admin') || from.startsWith('/admin/sign-in')) {
    return defaultPath
  }

  const pathname = from.split('?')[0].split('#')[0]

  return canAccessAdminPath(pathname, adminAccess) ? from : defaultPath
}

// The access check refuses a signed-out, non-staff, inactive, or unverified
// account with 401, 403, or 404; any other failure is a server or connection
// problem the user can retry.
function isAccessDenied(error) {
  return (
    error?.status === 401
    || error?.status === 403
    || error?.status === 404
    || error?.message === ADMIN_ACCESS_ERROR
  )
}

function getAccessCheckErrorMessage(error) {
  return isAccessDenied(error) ? ADMIN_ACCESS_ERROR : getAuthErrorMessage(error)
}

export function useAdminSignInForm() {
  const navigate = useNavigate()
  const location = useLocation()
  const { appUser, currentUser, isLoading, logout, signInWithEmail } = useAuth()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [status, setStatus] = useState('idle')
  const [invalidField, setInvalidField] = useState('')
  const [formError, setFormError] = useState(
    location.state?.adminDenied ? ADMIN_ACCESS_ERROR : '',
  )
  // A fresh sign-in runs its own access check, so the signed-in check below
  // stays out of the way until the form's attempt finishes.
  const isSigningIn = useRef(false)

  useEffect(() => {
    if (isLoading || !appUser || !currentUser || isSigningIn.current) {
      return
    }

    let ignore = false

    async function confirmAdminAccess() {
      setStatus('submitting')
      setFormError('')

      try {
        const adminAccess = await fetchAdminMe({ firebaseUser: currentUser })

        if (ignore) {
          return
        }

        navigate(getAdminReturnPath(location.state?.from, adminAccess), { replace: true })
      } catch (requestError) {
        if (ignore) {
          return
        }

        setFormError(getAccessCheckErrorMessage(requestError))
        setStatus('idle')
      }
    }

    confirmAdminAccess()

    return () => {
      ignore = true
    }
  }, [appUser, currentUser, isLoading, location.state?.from, navigate])

  async function handleEmailSignIn(event) {
    event.preventDefault()
    setInvalidField('')
    setStatus('submitting')
    setFormError('')

    const trimmedEmail = email.trim()

    if (!isValidEmail(trimmedEmail)) {
      setInvalidField('email')
      setFormError('Enter a valid email.')
      setStatus('idle')
      return
    }

    if (!password) {
      setInvalidField('password')
      setFormError('Enter your password.')
      setStatus('idle')
      return
    }

    let didSignIn = false
    isSigningIn.current = true

    try {
      await signInWithEmail(trimmedEmail, password)
      didSignIn = true
      const firebaseUser = auth.currentUser

      if (!firebaseUser) {
        throw new Error(ADMIN_ACCESS_ERROR)
      }

      const adminAccess = await fetchAdminMe({ firebaseUser })

      navigate(getAdminReturnPath(location.state?.from, adminAccess), { replace: true })
    } catch (requestError) {
      if (didSignIn || isAccessDenied(requestError)) {
        await logout().catch(() => null)
      }

      setFormError(getAccessCheckErrorMessage(requestError))
      setStatus('idle')
    } finally {
      isSigningIn.current = false
    }
  }

  return {
    email,
    error: formError,
    handleEmailSignIn,
    invalidField,
    isSubmitting: status === 'submitting' || isLoading,
    password,
    setEmail,
    setPassword,
    setShowPassword,
    showPassword,
  }
}
