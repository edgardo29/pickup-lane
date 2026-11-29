import { useEffect, useRef } from 'react'
import { useDismissibleModal } from '../../hooks/useDismissibleModal.js'

export function DiscardModal({ isEditMode = false, onClose, onDiscard }) {
  const keepEditingRef = useRef(null)
  // Escape keeps editing, the same as the Keep editing button.
  useDismissibleModal(onClose)

  useEffect(() => {
    const previouslyFocused = document.activeElement
    keepEditingRef.current?.focus()

    return () => {
      if (previouslyFocused?.isConnected) {
        previouslyFocused.focus()
      }
    }
  }, [])

  return (
    <div className="create-game-modal-backdrop" role="presentation">
      <div className="create-game-modal" role="dialog" aria-modal="true" aria-labelledby="discard-game-title">
        {/* An edited game is already published; discarding drops only the changes. */}
        <h2 id="discard-game-title">{isEditMode ? 'Discard changes?' : 'Discard game?'}</h2>
        <p>
          {isEditMode
            ? 'Your game changes have not been saved.'
            : 'Your game has not been published. Any details you entered will be lost.'}
        </p>
        <div className="create-game-modal__actions">
          <button ref={keepEditingRef} type="button" className="create-game-secondary" onClick={onClose}>
            Keep editing
          </button>
          <button type="button" className="create-game-danger" onClick={onDiscard}>
            Discard
          </button>
        </div>
      </div>
    </div>
  )
}
