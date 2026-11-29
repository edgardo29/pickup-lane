import { useRef, useState } from 'react'
import { useProfileOperation } from './useProfileOperation.js'

export function useDeleteAccountSettings({ deleteAccount, logout, runWithStepUp, firebaseUser, onSignOutStart }) {
  const [isDeleteOpen, setIsDeleteOpen] = useState(false)
  const [deleteConfirmation, setDeleteConfirmation] = useState('')
  const [deleteStatus, setDeleteStatus] = useState('idle')
  const [deleteError, setDeleteError] = useState('')
  const operation = useProfileOperation(firebaseUser)
  const accountDeleted = useRef(false)
  function openDeleteModal() { setDeleteConfirmation(''); setDeleteError(''); setIsDeleteOpen(true) }
  async function handleDeleteAccount(event) {
    event.preventDefault()
    if (!accountDeleted.current && deleteConfirmation.trim().toLowerCase() !== 'delete') { setDeleteError('Type delete to confirm.'); return }
    const request = operation.begin()
    if (!request) return
    setDeleteStatus(accountDeleted.current ? 'success' : 'deleting'); setDeleteError('')
    try {
      if (!accountDeleted.current) {
        await runWithStepUp(() => {
          if (!operation.isCurrent(request)) throw new Error('The signed-in account changed.')
          return deleteAccount(deleteConfirmation)
        }, { actionLabel: 'delete your account' })
        if (!operation.isCurrent(request)) return
        accountDeleted.current = true
      }
      setDeleteStatus('success')
      onSignOutStart(request.uid)
      await logout()
    } catch (error) {
      if (operation.isCurrent(request)) {
        setDeleteError(accountDeleted.current
          ? 'Your account was deleted, but sign-out failed. Try signing out again.'
          : error instanceof Error ? error.message : 'Unable to delete account.')
        setDeleteStatus(accountDeleted.current ? 'signout_failed' : 'idle')
      }
    } finally { operation.end(request) }
  }
  return { deleteConfirmation, deleteError, deleteStatus, handleDeleteAccount, isDeleteOpen, openDeleteModal,
    setDeleteConfirmation, setIsDeleteOpen }
}
