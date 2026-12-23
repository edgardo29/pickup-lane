import { useEffect, useState } from 'react'
import {
  ClipboardListIcon,
  UserIcon,
} from '../../../../components/BrowseIcons.jsx'
import AdminOfficialGameChangeRemovalModal from './AdminOfficialGameChangeRemovalModal.jsx'
import {
  changeRequestStatusLabels,
  formatAdminDateTime,
  getTitleLabel,
  reliefChoiceLabels,
} from './adminOfficialGameManageDisplay.js'

// Requests from players to leave this game because staff changed its details
// (Official Game Manage, Section 3.6). A request alone removes no one
// and moves no money; staff process it from here.
function AdminOfficialGameChangeRequestsPanel({
  canProcess,
  isSaving,
  onCloseRequest,
  onListRequests,
  onPreviewRequest,
  onProcessRequest,
  refreshToken,
}) {
  const [requests, setRequests] = useState([])
  const [loadState, setLoadState] = useState('loading')
  const [loadError, setLoadError] = useState('')
  const [reloadCount, setReloadCount] = useState(0)
  const [openRequest, setOpenRequest] = useState(null)

  useEffect(() => {
    let isMounted = true

    async function loadRequests() {
      setLoadState('loading')
      setLoadError('')

      try {
        const nextRequests = await onListRequests()
        if (!isMounted) {
          return
        }
        setRequests(nextRequests)
        setLoadState('ready')
      } catch (error) {
        if (!isMounted) {
          return
        }
        setRequests([])
        setLoadError(error.message || 'Change requests could not be loaded.')
        setLoadState('error')
      }
    }

    loadRequests()

    return () => {
      isMounted = false
    }
  }, [onListRequests, refreshToken, reloadCount])

  // The page loads this list again after a success. The server can also refuse
  // because the request changed, or record that it failed, so a refusal loads
  // the list again here.
  async function runAndReloadOnRefusal(action, input) {
    try {
      return await action(input)
    } catch (error) {
      if (error.status === 409) {
        setReloadCount((count) => count + 1)
      }
      throw error
    }
  }

  return (
    <section
      className="admin-official-panel admin-official-change-requests"
      aria-label="Change-related removal requests"
    >
      <div className="admin-official-panel__heading">
        <div className="admin-official-panel-title">
          <ClipboardListIcon />
          <h2>Change requests</h2>
        </div>
      </div>

      {loadState === 'loading' && (
        <p className="admin-official-empty">Loading change requests.</p>
      )}
      {loadState === 'error' && (
        <p className="admin-official-alert">{loadError}</p>
      )}

      {loadState === 'ready' && requests.length === 0 && (
        <p className="admin-official-empty">
          No player has asked to leave because the game changed.
        </p>
      )}

      {loadState === 'ready' && requests.length > 0 && (
        <div className="admin-official-roster-list" role="table" aria-label="Change requests">
          <div
            className="admin-official-roster-table-header admin-official-roster-table-header--requests"
            role="row"
          >
            <span role="columnheader">Player</span>
            <span role="columnheader">Chosen relief</span>
            <span role="columnheader">Status</span>
            <span role="columnheader">Review</span>
          </div>

          {requests.map((request) => (
            <div
              className="admin-official-roster-row admin-official-roster-row--requests"
              key={request.id}
              role="row"
            >
              <div className="admin-official-roster-player" role="cell">
                <UserIcon />
                <span>
                  <strong>{request.requester_name}</strong>
                  <small>
                    Booking {request.booking_id}
                    {' · '}
                    {getTitleLabel(request.booking_status)}
                    {' · '}
                    {request.party_size === 1
                      ? '1 player on booking'
                      : `${request.party_size} players on booking`}
                    {' · '}
                    Asked {formatAdminDateTime(request.submitted_at)}
                  </small>
                </span>
              </div>
              <div className="admin-official-roster-event" role="cell">
                {reliefChoiceLabels[request.relief_choice]}
              </div>
              <div className="admin-official-roster-event" role="cell">
                {changeRequestStatusLabels[request.request_status]}
              </div>
              <div className="admin-official-roster-actions" role="cell">
                <button
                  aria-label={`Review change request from ${request.requester_name}`}
                  className="admin-official-icon-button admin-official-icon-button--preview"
                  disabled={isSaving || !canProcess}
                  type="button"
                  onClick={() => setOpenRequest(request)}
                >
                  <ClipboardListIcon />
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      {openRequest && (
        <AdminOfficialGameChangeRemovalModal
          request={openRequest}
          onClose={() => setOpenRequest(null)}
          onCloseRequest={(input) => runAndReloadOnRefusal(onCloseRequest, input)}
          onPreview={onPreviewRequest}
          onProcess={(input) => runAndReloadOnRefusal(onProcessRequest, input)}
        />
      )}
    </section>
  )
}

export default AdminOfficialGameChangeRequestsPanel
