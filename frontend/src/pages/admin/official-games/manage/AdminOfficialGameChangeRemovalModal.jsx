import { useEffect, useState } from 'react'
import {
  ClipboardListIcon,
  DollarIcon,
  UsersIcon,
} from '../../../../components/BrowseIcons.jsx'
import { FormErrorMessage } from '../../../../components/FormErrorMessage.jsx'
import { formatAdminMoney } from '../../shared/adminMoneyFormatters.js'
import {
  changeRequestStatusLabels,
  reliefChoiceLabels,
} from './adminOfficialGameManageDisplay.js'

function PreviewFact({ label, value }) {
  return (
    <div className="admin-removal-preview__fact">
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  )
}

function PreviewSectionHeading({ children, icon }) {
  return (
    <div className="admin-removal-preview__section-heading">
      <span>{icon}</span>
      <h3>{children}</h3>
    </div>
  )
}

// Shows what processing a change request removes and returns, then processes
// it with a reason once staff confirm their identity.
function AdminOfficialGameChangeRemovalModal({
  onClose,
  onCloseRequest,
  onPreview,
  onProcess,
  request,
}) {
  const [preview, setPreview] = useState(null)
  const [previewState, setPreviewState] = useState('loading')
  const [error, setError] = useState('')
  const [reason, setReason] = useState('')
  const [isProcessing, setIsProcessing] = useState(false)
  const [result, setResult] = useState(null)
  const [previewReloadCount, setPreviewReloadCount] = useState(0)

  useEffect(() => {
    let isCurrent = true

    async function loadPreview() {
      // An earlier preview cannot be submitted while the latest one loads.
      setPreview(null)
      setPreviewState('loading')

      try {
        const nextPreview = await onPreview(request.id)
        if (!isCurrent) {
          return
        }
        setPreview(nextPreview)
        setPreviewState('ready')
      } catch (previewError) {
        if (!isCurrent) {
          return
        }
        setPreview(null)
        setError(previewError.message || 'Request impact could not be loaded.')
        setPreviewState('error')
      }
    }

    loadPreview()

    return () => {
      isCurrent = false
    }
  }, [onPreview, previewReloadCount, request.id])

  function handleClose() {
    if (!isProcessing) {
      onClose()
    }
  }

  // Escape closes the dialog, as it does the removal and confirm dialogs.
  useEffect(() => {
    function handleKeyDown(event) {
      if (event.key === 'Escape' && !isProcessing) {
        onClose()
      }
    }

    window.addEventListener('keydown', handleKeyDown)
    return () => window.removeEventListener('keydown', handleKeyDown)
  }, [isProcessing, onClose])

  // Processing removes the party and provides relief; closing only marks a
  // request whose booking is no longer confirmed as no longer eligible.
  async function handleSubmit(event) {
    event.preventDefault()
    setIsProcessing(true)
    setError('')

    try {
      const nextResult = preview.can_close
        ? {
          request: await onCloseRequest({ reason: reason.trim(), requestId: request.id }),
        }
        : await onProcess({
          previewToken: preview.preview_token,
          reason: reason.trim(),
          requestId: request.id,
        })
      setResult(nextResult)
    } catch (processError) {
      setError(processError.message || 'The request could not be processed.')
      if (processError.status === 409) {
        setPreviewReloadCount((count) => count + 1)
      }
    } finally {
      setIsProcessing(false)
    }
  }

  const currency = preview?.currency || 'USD'

  return (
    <div className="admin-official-modal-backdrop" role="presentation" onClick={handleClose}>
      <section
        className="admin-official-confirm-modal admin-removal-preview"
        role="dialog"
        aria-modal="true"
        aria-labelledby="admin-change-removal-title"
        onClick={(event) => event.stopPropagation()}
      >
        <button
          aria-label="Close change request"
          className="admin-official-modal-close"
          disabled={isProcessing}
          type="button"
          onClick={handleClose}
        >
          <span aria-hidden="true">X</span>
        </button>

        <div className="admin-removal-preview__header">
          <span className="admin-removal-preview__icon">
            <ClipboardListIcon />
          </span>
          <div>
            <h2 id="admin-change-removal-title">Change request</h2>
            <p>{request.requester_name}</p>
          </div>
        </div>

        {previewState === 'loading' && (
          <p className="admin-removal-preview__loading" role="status">
            Loading impact.
          </p>
        )}

        {error && (
          <FormErrorMessage className="admin-removal-preview__error">
            {error}
          </FormErrorMessage>
        )}

        {preview && !result && (
          <div className="admin-removal-preview__body">
            {preview.blocking_reason && (
              <FormErrorMessage className="admin-removal-preview__warning">
                {preview.blocking_reason}
              </FormErrorMessage>
            )}

            <section className="admin-removal-preview__section">
              <PreviewSectionHeading icon={<DollarIcon />}>
                Relief
              </PreviewSectionHeading>
              <div className="admin-removal-preview__money">
                <PreviewFact
                  label="Chosen relief"
                  value={reliefChoiceLabels[preview.request.relief_choice]}
                />
                <PreviewFact
                  label="Status"
                  value={changeRequestStatusLabels[preview.request.request_status]}
                />
                <PreviewFact
                  label="Card refund"
                  value={formatAdminMoney(preview.cash_refund_cents, currency)}
                />
                <PreviewFact
                  label="Credit restored"
                  value={formatAdminMoney(preview.credit_restore_cents, currency)}
                />
                <PreviewFact
                  label="New game credit"
                  value={formatAdminMoney(preview.credit_issue_cents, currency)}
                />
              </div>
            </section>

            <section className="admin-removal-preview__section">
              <PreviewSectionHeading icon={<UsersIcon />}>
                Removed from the roster
              </PreviewSectionHeading>
              <div className="admin-removal-preview__participants">
                {preview.party.map((participant) => (
                  <div key={participant.id}>
                    <span>
                      <strong>{participant.display_name}</strong>
                    </span>
                    <em>{formatAdminMoney(participant.price_cents, currency)}</em>
                  </div>
                ))}
              </div>
            </section>

            {(preview.can_process || preview.can_close) && (
              <form className="admin-removal-preview__confirm" onSubmit={handleSubmit}>
                <label className="admin-official-textarea-field">
                  <span>{preview.can_close ? 'Closing reason' : 'Processing reason'}</span>
                  <textarea
                    maxLength={1000}
                    placeholder="Required internal reason"
                    value={reason}
                    onChange={(event) => setReason(event.target.value)}
                  />
                  <small>{reason.length}/1000</small>
                </label>

                <div className="admin-official-confirm-modal__actions">
                  <button
                    className="admin-official-button"
                    disabled={isProcessing}
                    type="button"
                    onClick={handleClose}
                  >
                    Back
                  </button>
                  <button
                    className="admin-official-button admin-official-button--danger-solid"
                    disabled={isProcessing || !reason.trim()}
                    type="submit"
                  >
                    {isProcessing
                      ? 'Saving'
                      : preview.can_close
                        ? 'Close request'
                        : 'Remove and provide relief'}
                  </button>
                </div>
              </form>
            )}
          </div>
        )}

        {result && (
          <div className="admin-removal-preview__result" role="status">
            <strong>
              {result.refund_follow_up_required
                ? 'Player removed, refund needs Money Issue review'
                : changeRequestStatusLabels[result.request.request_status]}
            </strong>
            {result.removed_participant_ids && (
            <div className="admin-removal-preview__money">
              <PreviewFact
                label="Players removed"
                value={result.removed_participant_ids.length}
              />
              <PreviewFact
                label="Card refund"
                value={formatAdminMoney(result.cash_refund_cents, currency)}
              />
              <PreviewFact
                label="Game credit returned"
                value={formatAdminMoney(result.credit_returned_cents, currency)}
              />
            </div>
            )}
          </div>
        )}
      </section>
    </div>
  )
}

export default AdminOfficialGameChangeRemovalModal
