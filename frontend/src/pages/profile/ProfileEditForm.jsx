import { useMemo, useRef, useState } from 'react'
import { InitialsAvatar } from './ProfileAvatar.jsx'
import { ProfileEditField } from './ProfileFields.jsx'
import { saveUserSettings, updateProfileUser } from './profileApi.js'
import { useProfileOperation } from './useProfileOperation.js'

export function ProfileEditForm({ currentUser, firebaseUser, onCancel, onSaved, onPendingChange, settings }) {
  const [formEdits, setFormEdits] = useState({})
  const [saveStatus, setSaveStatus] = useState('idle')
  const [feedback, setFeedback] = useState({ message: '', field: '' })
  const saved = useRef({})
  const operation = useProfileOperation(firebaseUser)
  const loadedForm = useMemo(() => currentUser ? {
    first_name: currentUser.first_name || '', last_name: currentUser.last_name || '', phone: currentUser.phone || '',
    home_city: currentUser.home_city || settings.selected_city || '', home_state: currentUser.home_state || settings.selected_state || '',
  } : null, [currentUser, settings])
  const form = loadedForm ? { ...loadedForm, ...formEdits } : null
  if (!form) return null
  const isSaving = saveStatus === 'saving'
  function updateField(field, value) { setFormEdits((edits) => ({ ...edits, [field]: value })) }
  async function handleSubmit(event) {
    event.preventDefault()
    const request = operation.begin()
    if (!request) return
    setFeedback({ message: '', field: '' })
    const values = Object.fromEntries(Object.entries(form).map(([key, value]) => [key, value.trim()]))
    for (const [field, label, limit, required] of [
      ['first_name', 'first name', 100, true], ['last_name', 'last name', 100, true],
      ['phone', 'phone number', 30, true], ['home_city', 'home city', 120, false], ['home_state', 'home state', 120, false],
    ]) {
      if ((required && !values[field]) || [...values[field]].length > limit) {
        setFeedback({ field, message: !values[field] ? `Enter your ${label}.` : `Your ${label} must be ${limit} characters or fewer.` })
        operation.end(request)
        return
      }
    }
    const profilePayload = { ...values, home_city: values.home_city || null, home_state: values.home_state || null }
    const settingsPayload = { selected_city: profilePayload.home_city, selected_state: profilePayload.home_state }
    setSaveStatus('saving'); onPendingChange?.(true)
    try {
      if (JSON.stringify(saved.current.profilePayload) !== JSON.stringify(profilePayload)) {
        const user = await updateProfileUser(firebaseUser, profilePayload)
        if (!operation.isCurrent(request)) return
        saved.current = { ...saved.current, user, profilePayload }
      }
      if (JSON.stringify(saved.current.settingsPayload) !== JSON.stringify(settingsPayload)) {
        const nextSettings = await saveUserSettings(firebaseUser, settingsPayload)
        if (!operation.isCurrent(request)) return
        saved.current = { ...saved.current, settings: nextSettings, settingsPayload }
      }
      if (operation.isCurrent(request)) onSaved({ currentUser: saved.current.user, settings: saved.current.settings })
    } catch (error) {
      if (!operation.isCurrent(request)) return
      const detail = error instanceof Error ? error.message : 'Unable to save profile.'
      const partial = JSON.stringify(saved.current.profilePayload) === JSON.stringify(profilePayload)
      setFeedback({ field: '', message: partial ? `Profile details saved. Location preferences not saved. ${detail}` : detail })
    } finally {
      if (operation.isCurrent(request)) { setSaveStatus('idle'); onPendingChange?.(false) }
      operation.end(request)
    }
  }
  const field = (name, label, props = {}) => <ProfileEditField key={name} label={label} value={form[name]}
    disabled={isSaving} aria-invalid={feedback.field === name}
    aria-describedby={feedback.field === name ? 'profile-edit-error' : undefined}
    onChange={(value) => updateField(name, value)} {...props} />
  return <form noValidate className="profile-edit-card" onSubmit={handleSubmit}>
    <div className="profile-edit-card__intro"><InitialsAvatar user={{ first_name: form.first_name, last_name: form.last_name }} /><div><h2>{`${form.first_name} ${form.last_name}`.trim() || 'Player'}</h2></div></div>
    <div className="profile-edit-grid">
      {field('first_name', 'First name', { required: true })}
      {field('last_name', 'Last name', { required: true })}
      {field('phone', 'Phone', { required: true, type: 'tel' })}
      {field('home_city', 'Home city')}
      {field('home_state', 'Home state', { maxLength: 2, onChange: (value) => updateField('home_state', value.toUpperCase()) })}
    </div>
    {feedback.message && <p className="profile-edit-error" id="profile-edit-error" role="alert">{feedback.message}</p>}
    <div className="profile-edit-actions">
      <button className="profile-edit-cancel" disabled={isSaving} onClick={onCancel} type="button">Back</button>
      <button className="profile-primary-action" disabled={isSaving} type="submit">{isSaving ? 'Saving...' : 'Save changes'}</button>
    </div>
  </form>
}
