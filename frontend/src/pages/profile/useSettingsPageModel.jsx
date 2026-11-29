import { useMemo, useState } from 'react'
import { useAuth } from '../../hooks/useAuth.js'
import { useStepUp } from '../../hooks/useStepUp.js'
import { getNotificationSummary } from './profileFormatters.js'
import { buildSettingsRows } from './settingsRows.jsx'
import { useAddPasswordSettings } from './useAddPasswordSettings.js'
import { useDeleteAccountSettings } from './useDeleteAccountSettings.js'
import { useNotificationSettings } from './useNotificationSettings.js'
import { useProfileContext } from './useProfileContext.js'
import { useProfileOperation } from './useProfileOperation.js'

export function useSettingsPageModel({ onSignOutStart }) {
  const {
    addPasswordToCurrentAccount,
    currentUser: authUser,
    deleteAccount,
    logout,
  } = useAuth()
  const { confirmStepUp, runWithStepUp } = useStepUp()
  const {
    currentUser,
    gameCreditBalance,
    paymentMethods,
    settings,
    stats,
    status,
    error,
  } = useProfileContext()
  const [currentUserOverride, setCurrentUserOverride] = useState(null)
  const [settingsOverride, setSettingsOverride] = useState(null)
  const [activeLegalPolicyId, setActiveLegalPolicyId] = useState('')
  const [statusMessage, setStatusMessage] = useState('')
  const [logoutError, setLogoutError] = useState('')
  const logoutOperation = useProfileOperation(authUser)
  const clearFeedback = () => { setStatusMessage(''); setLogoutError('') }
  async function handleLogout() {
    const request = logoutOperation.begin()
    if (!request) return
    clearFeedback()
    onSignOutStart(request.uid)
    try { await logout() }
    catch (error) {
      if (logoutOperation.isCurrent(request)) {
        onSignOutStart('')
        setLogoutError(error instanceof Error ? error.message : 'Unable to sign out.')
      }
    }
    finally { logoutOperation.end(request) }
  }
  const effectiveCurrentUser = useMemo(
    () => (currentUser ? { ...currentUser, ...(currentUserOverride?.id === currentUser.id ? currentUserOverride : {}) } : currentUser),
    [currentUser, currentUserOverride],
  )
  const effectiveSettings = useMemo(
    () => ({ ...settings, ...(settingsOverride?.user_id === currentUser?.id ? settingsOverride : {}) }),
    [currentUser?.id, settings, settingsOverride],
  )
  const deleteSettings = useDeleteAccountSettings({
    deleteAccount,
    logout,
    runWithStepUp,
    firebaseUser: authUser,
    onSignOutStart,
  })
  const notificationSettings = useNotificationSettings({
    effectiveSettings,
    firebaseUser: authUser,
    setSettingsOverride,
    onSaved: setStatusMessage,
  })
  const passwordSettings = useAddPasswordSettings({
    addPasswordToCurrentAccount,
    confirmStepUp,
    firebaseUser: authUser,
  })
  const defaultPaymentMethod =
    paymentMethods.find((method) => method.is_default) || paymentMethods[0] || null
  const providerIds = authUser?.providerData?.map((provider) => provider.providerId) ?? []
  const canAddPassword =
    Boolean(authUser?.email) &&
    providerIds.includes('google.com') &&
    !providerIds.includes('password')
  const rows = buildSettingsRows({
    canAddPassword,
    defaultPaymentMethod,
    logout: handleLogout,
    notificationSummary: getNotificationSummary(effectiveSettings),
    onOpenLegalPolicy: setActiveLegalPolicyId,
    onOpenDelete: () => { clearFeedback(); deleteSettings.openDeleteModal() },
    onOpenNotifications: () => { clearFeedback(); notificationSettings.openNotificationModal() },
    onOpenPassword: () => { clearFeedback(); passwordSettings.openPasswordModal() },
  })

  const handleProfileSaved = ({ currentUser: savedUser, settings: savedSettings }) => {
    setStatusMessage('Profile updated.')
    if (savedUser) {
      setCurrentUserOverride(savedUser)
    }
    if (savedSettings) {
      setSettingsOverride(savedSettings)
    }
  }

  return {
    ...rows,
    clearFeedback,
    statusMessage,
    logoutError,
    confirmPassword: passwordSettings.confirmPassword,
    currentUser: effectiveCurrentUser,
    deleteConfirmation: deleteSettings.deleteConfirmation,
    deleteError: deleteSettings.deleteError,
    deleteStatus: deleteSettings.deleteStatus,
    emailNotificationsEnabled: notificationSettings.emailNotificationsEnabled,
    error,
    gameCreditBalance,
    handleAddPassword: passwordSettings.handleAddPassword,
    handleDeleteAccount: deleteSettings.handleDeleteAccount,
    handleProfileSaved,
    handleSaveNotifications: notificationSettings.handleSaveNotifications,
    firebaseUser: authUser,
    activeLegalPolicyId,
    isDeleteOpen: deleteSettings.isDeleteOpen,
    isNotificationOpen: notificationSettings.isNotificationOpen,
    isPasswordOpen: passwordSettings.isPasswordOpen,
    newPassword: passwordSettings.newPassword,
    notificationError: notificationSettings.notificationError,
    notificationStatus: notificationSettings.notificationStatus,
    passwordError: passwordSettings.passwordError,
    passwordInvalidField: passwordSettings.passwordInvalidField,
    passwordStatus: passwordSettings.passwordStatus,
    passwordSuccess: passwordSettings.passwordSuccess,
    setConfirmPassword: passwordSettings.setConfirmPassword,
    setDeleteConfirmation: deleteSettings.setDeleteConfirmation,
    setEmailNotificationsEnabled: notificationSettings.setEmailNotificationsEnabled,
    setActiveLegalPolicyId,
    setIsDeleteOpen: deleteSettings.setIsDeleteOpen,
    setIsNotificationOpen: notificationSettings.setIsNotificationOpen,
    setIsPasswordOpen: passwordSettings.setIsPasswordOpen,
    setNewPassword: passwordSettings.setNewPassword,
    setShowNewPassword: passwordSettings.setShowNewPassword,
    showNewPassword: passwordSettings.showNewPassword,
    settings: effectiveSettings,
    status,
    stats,
  }
}
