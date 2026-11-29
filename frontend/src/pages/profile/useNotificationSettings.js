import { useState } from 'react'
import { saveUserSettings } from './profileApi.js'
import { useProfileOperation } from './useProfileOperation.js'

export function useNotificationSettings({ effectiveSettings, firebaseUser, setSettingsOverride, onSaved }) {
  const [isNotificationOpen, setIsNotificationOpen] = useState(false)
  const [emailNotificationsEnabled, setEmailNotificationsEnabled] = useState(false)
  const [notificationStatus, setNotificationStatus] = useState('idle')
  const [notificationError, setNotificationError] = useState('')
  const operation = useProfileOperation(firebaseUser)
  function openNotificationModal() {
    setNotificationError(''); setNotificationStatus('idle')
    setEmailNotificationsEnabled(Boolean(effectiveSettings.email_notifications_enabled)); setIsNotificationOpen(true)
  }
  async function handleSaveNotifications(event) {
    event.preventDefault()
    const request = operation.begin()
    if (!request) return
    setNotificationStatus('saving'); setNotificationError('')
    try {
      const result = await saveUserSettings(firebaseUser, { email_notifications_enabled: emailNotificationsEnabled })
      if (!operation.isCurrent(request)) return
      setSettingsOverride(result); setIsNotificationOpen(false); onSaved?.('Notification preferences saved.')
    } catch (error) {
      if (operation.isCurrent(request)) setNotificationError(error instanceof Error ? error.message : 'Unable to save notifications.')
    } finally {
      if (operation.isCurrent(request)) setNotificationStatus('idle')
      operation.end(request)
    }
  }
  return { emailNotificationsEnabled, handleSaveNotifications, isNotificationOpen, notificationError, notificationStatus,
    openNotificationModal, setEmailNotificationsEnabled, setIsNotificationOpen }
}
