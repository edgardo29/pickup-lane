import { useState } from 'react'
import { CloseIcon, PencilIcon } from './ProfileIcons.jsx'
import { ProfileEditForm } from './ProfileEditForm.jsx'
import {
  dismissOnBackdropMouseDown,
  useAccessibleModal,
} from '../../hooks/useDismissibleModal.js'

export function ProfileEditModal({
  currentUser,
  firebaseUser,
  onClose,
  onSaved,
  settings,
}) {
  const [pending, setPending] = useState(false)
  const close = () => { if (!pending) onClose() }
  const modalRef = useAccessibleModal(close)

  return (
    <div
      ref={modalRef}
      tabIndex={-1}
      className="settings-modal profile-edit-modal"
      role="dialog"
      aria-modal="true"
      aria-labelledby="profile-edit-modal-title"
      onMouseDown={(event) => dismissOnBackdropMouseDown(event, close)}
    >
      <section className="settings-modal__card settings-modal__card--neutral profile-edit-modal__card">
        <div className="profile-edit-modal__header">
          <div>
            <h2 className="settings-modal__title" id="profile-edit-modal-title">
              <span className="settings-modal__title-icon" aria-hidden="true">
                <PencilIcon />
              </span>
              <span>Edit profile</span>
            </h2>
            <p className="settings-modal__subtitle">Update the details players and hosts see.</p>
          </div>
          <button
            className="profile-edit-modal__close"
            aria-label="Close edit profile"
            disabled={pending}
            onClick={close}
            type="button"
          >
            <CloseIcon />
          </button>
        </div>

        <ProfileEditForm
          currentUser={currentUser}
          firebaseUser={firebaseUser}
          onCancel={close}
          onPendingChange={setPending}
          onSaved={onSaved}
          settings={settings}
        />
      </section>
    </div>
  )
}
