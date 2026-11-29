import { useState } from 'react'
import { getAuthErrorMessage } from '../../lib/authErrors.js'
import { isValidPassword } from './profileValidation.js'
import { useProfileOperation } from './useProfileOperation.js'

export function useAddPasswordSettings({ addPasswordToCurrentAccount, confirmStepUp, firebaseUser }) {
  const [isPasswordOpen, setIsPasswordOpen] = useState(false)
  const [newPassword, setNewPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [showNewPassword, setShowNewPassword] = useState(false)
  const [passwordStatus, setPasswordStatus] = useState('idle')
  const [passwordError, setPasswordError] = useState('')
  const [passwordSuccess, setPasswordSuccess] = useState('')
  const [passwordInvalidField, setPasswordInvalidField] = useState('')
  const operation = useProfileOperation(firebaseUser)
  function openPasswordModal() {
    setNewPassword(''); setConfirmPassword(''); setShowNewPassword(false); setPasswordError(''); setPasswordSuccess('');
    setPasswordInvalidField(''); setPasswordStatus('idle'); setIsPasswordOpen(true)
  }
  async function handleAddPassword(event) {
    event.preventDefault()
    const request = operation.begin()
    if (!request) return
    setPasswordError(''); setPasswordSuccess(''); setPasswordInvalidField('')
    if (!isValidPassword(newPassword) || newPassword !== confirmPassword) {
      setPasswordInvalidField(!isValidPassword(newPassword) ? 'new' : 'confirm')
      setPasswordError(!isValidPassword(newPassword) ? 'Password must be at least 8 characters and include a number or symbol.' : 'Passwords do not match.')
      operation.end(request); return
    }
    setPasswordStatus('saving')
    try {
      await confirmStepUp({ actionLabel: 'add password sign-in' })
      if (!operation.isCurrent(request)) return
      await addPasswordToCurrentAccount(newPassword)
      if (!operation.isCurrent(request)) return
      setNewPassword(''); setConfirmPassword(''); setPasswordSuccess('Password added.')
    } catch (error) {
      if (operation.isCurrent(request)) setPasswordError(getAuthErrorMessage(error))
    } finally {
      if (operation.isCurrent(request)) setPasswordStatus('idle')
      operation.end(request)
    }
  }
  return { confirmPassword, handleAddPassword, isPasswordOpen, newPassword, openPasswordModal, passwordError, passwordStatus,
    passwordSuccess, passwordInvalidField, setConfirmPassword, setIsPasswordOpen, setNewPassword, setShowNewPassword, showNewPassword }
}
