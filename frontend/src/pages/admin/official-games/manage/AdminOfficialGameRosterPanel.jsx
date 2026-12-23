import { useState } from 'react'
import {
  ClipboardListIcon,
  TrashIcon,
  UserIcon,
  UsersIcon,
} from '../../../../components/BrowseIcons.jsx'
import AdminOfficialGameSimpleConfirmModal from './AdminOfficialGameSimpleConfirmModal.jsx'
import AdminOfficialGameUserSearchField from './AdminOfficialGameUserSearchField.jsx'
import { useAdminOfficialGameUserSearch } from './useAdminOfficialGameUserSearch.js'

const removableStatuses = new Set(['confirmed', 'pending_payment'])
const activeRosterStatuses = new Set(['confirmed', 'pending_payment'])
const removedRosterStatuses = new Set(['cancelled', 'late_cancelled', 'removed', 'refunded'])

const eligibilityReasonLabels = {
  already_on_roster: 'Already on roster',
  current_host: 'Current host',
  game_full: 'Game is full',
  game_not_addable: 'Game cannot add players',
  game_started: 'Game already started',
  inactive_user: 'Inactive user',
}

const participantTypeLabels = {
  admin_added: 'Admin added',
  guest: 'Guest',
  host: 'Host',
  registered_user: 'Registered user',
}

const participantStatusLabels = {
  cancelled: 'Cancelled',
  confirmed: 'Confirmed',
  late_cancelled: 'Late cancelled',
  pending_payment: 'Pending payment',
  refunded: 'Refunded',
  removed: 'Removed',
  waitlisted: 'Waitlisted',
}

function getRemovalState(participant, canPreviewRemovals) {
  if (!removableStatuses.has(participant.participant_status)) {
    return {
      action: 'disabled',
      title: 'This roster row uses a different removal flow',
    }
  }

  return {
    action: canPreviewRemovals ? 'preview' : 'disabled',
    title: canPreviewRemovals
      ? 'Preview removal impact'
      : 'Admin access is required to preview removal impact',
  }
}

function canAddUser(user) {
  return Boolean(user.eligibility?.can_add)
}

function getEligibilityLabel(reason) {
  return eligibilityReasonLabels[reason] || 'Cannot add'
}

function formatRosterValue(value) {
  const normalizedValue = String(value || '')
  return participantTypeLabels[normalizedValue]
    || participantStatusLabels[normalizedValue]
    || normalizedValue
      .replaceAll('_', ' ')
      .replace(/^\w/, (letter) => letter.toUpperCase())
}

function getActiveRosterMetaLabel(participant) {
  const labels = []

  if (participant.participant_type !== 'registered_user') {
    labels.push(formatRosterValue(participant.participant_type))
  }

  if (participant.participant_status !== 'confirmed') {
    labels.push(formatRosterValue(participant.participant_status))
  }

  return labels.join(' · ')
}

function getRemovedRosterMetaLabel(participant) {
  const labels = []

  if (participant.participant_type !== 'registered_user') {
    labels.push(formatRosterValue(participant.participant_type))
  }
  labels.push(formatRosterValue(participant.participant_status))

  return labels.join(' · ')
}

function formatRosterDate(value) {
  if (!value) {
    return '—'
  }

  const date = new Date(value)
  if (Number.isNaN(date.getTime())) {
    return '—'
  }

  return new Intl.DateTimeFormat(undefined, {
    dateStyle: 'medium',
  }).format(date)
}

function getParticipantEmail(participant) {
  return participant.user_email || participant.guest_email || ''
}

function getHistoryDate(participant) {
  return participant.cancelled_at || participant.updated_at || participant.joined_at
}

// Cancelling the game cancels everyone still on it with the game's own
// cancellation time.
function wasCancelledWithGame(participant, game) {
  return game.game_status === 'cancelled'
    && participant.participant_status === 'cancelled'
    && Boolean(participant.cancelled_at && game.cancelled_at)
    && Date.parse(participant.cancelled_at) === Date.parse(game.cancelled_at)
}

function getHistoryLabel(participant, game) {
  if (wasCancelledWithGame(participant, game)) {
    return 'Game cancelled'
  }

  if (
    participant.participant_status === 'removed'
    || participant.cancellation_type === 'admin_cancelled'
  ) {
    return 'Removed'
  }

  if (
    participant.participant_status === 'late_cancelled'
    || participant.cancellation_type === 'late'
  ) {
    return 'Late drop'
  }

  if (
    participant.participant_status === 'cancelled'
    || participant.cancellation_type === 'on_time'
  ) {
    return 'Dropped'
  }

  if (participant.participant_status === 'refunded') {
    return 'Refunded'
  }

  return getRemovedRosterMetaLabel(participant)
}

function AdminOfficialGameRosterPanel({
  canAddPlayer,
  canManageRoster,
  canPreviewRemovals,
  game,
  isSaving,
  onAddPlayer,
  onPreviewRemoval,
  onSearchUsers,
  participants,
}) {
  const [pendingAddUser, setPendingAddUser] = useState(null)
  const [activeRosterView, setActiveRosterView] = useState('active')
  const activeParticipants = participants.filter((participant) =>
    activeRosterStatuses.has(participant.participant_status),
  )
  const removedParticipants = participants.filter((participant) =>
    removedRosterStatuses.has(participant.participant_status),
  )
  const rosterCapacityLabel = `${activeParticipants.length} / ${game.total_spots} players`

  const search = useAdminOfficialGameUserSearch({
    canSelectUser: canAddUser,
    isEnabled: canAddPlayer,
    onSearchUsers,
  })
  const { selectedUser } = search

  function handleAddPlayer(event) {
    event.preventDefault()
    if (!selectedUser?.eligibility?.can_add) {
      return
    }

    setPendingAddUser(selectedUser)
  }

  async function handleConfirmAddPlayer() {
    if (!pendingAddUser?.eligibility?.can_add) {
      return
    }

    const didAdd = await onAddPlayer({ userId: pendingAddUser.user_id, reason: '' })
    if (didAdd) {
      setPendingAddUser(null)
      search.resetSearch()
    }
  }

  return (
    <>
      <section
        className="admin-official-panel admin-official-roster"
        aria-label="Official game roster"
      >
        <div className="admin-official-panel__heading admin-official-panel__heading--split">
          <div className="admin-official-panel-title-block">
            <div className="admin-official-panel-title">
              <UsersIcon />
              <h2>Roster</h2>
            </div>
          </div>
          <p className="admin-official-roster-count">{rosterCapacityLabel}</p>
        </div>

        <div
          className="admin-official-inner-tabs"
          aria-label="Roster views"
          role="group"
        >
          <button
            aria-pressed={activeRosterView === 'active'}
            className={activeRosterView === 'active' ? 'is-active' : ''}
            type="button"
            onClick={() => setActiveRosterView('active')}
          >
            Active ({activeParticipants.length})
          </button>
          <button
            aria-pressed={activeRosterView === 'history'}
            className={activeRosterView === 'history' ? 'is-active' : ''}
            type="button"
            onClick={() => setActiveRosterView('history')}
          >
            History ({removedParticipants.length})
          </button>
        </div>

        {canAddPlayer && activeRosterView === 'active' && (
          <form
            className="admin-official-compact-form admin-official-compact-form--roster"
            onSubmit={handleAddPlayer}
          >
            <AdminOfficialGameUserSearchField
              canSelectUser={canAddUser}
              getResultLabel={(user) => (
                canAddUser(user)
                  ? formatRosterValue(user.status)
                  : getEligibilityLabel(user.eligibility?.reason)
              )}
              label="Add player"
              search={search}
            />
            <button
              className="admin-official-button admin-official-button--primary"
              disabled={isSaving || !selectedUser?.eligibility?.can_add}
              type="submit"
            >
              <span>Add</span>
            </button>
          </form>
        )}

        {activeRosterView === 'active' && (
          <div className="admin-official-roster-list" role="table" aria-label="Active roster">
            <div
              className="admin-official-roster-table-header admin-official-roster-table-header--active"
              role="row"
            >
              <span role="columnheader">Player</span>
              <span role="columnheader">Added</span>
              {canManageRoster && <span role="columnheader">Impact</span>}
            </div>

          {activeParticipants.length === 0 && (
            <p className="admin-official-empty">No active roster players.</p>
          )}

          {activeParticipants.map((participant) => {
            const removalState = getRemovalState(participant, canPreviewRemovals)
            const isPreview = removalState.action === 'preview'
            const metaLabel = getActiveRosterMetaLabel(participant)
            const email = getParticipantEmail(participant)

            return (
              <div
                className="admin-official-roster-row admin-official-roster-row--active"
                key={participant.id}
                role="row"
              >
                <div className="admin-official-roster-player" role="cell">
                  <UserIcon />
                  <span>
                    <strong>{participant.display_name_snapshot}</strong>
                    {email && <small>{email}</small>}
                  </span>
                </div>
                <div className="admin-official-roster-added" role="cell">
                  <strong>{formatRosterDate(participant.joined_at)}</strong>
                  {metaLabel && <small>{metaLabel}</small>}
                </div>
                {canManageRoster && (
                  <div className="admin-official-roster-actions" role="cell">
                  <button
                    aria-label={
                      isPreview
                        ? `Preview removal impact for ${participant.display_name_snapshot}`
                        : `Remove ${participant.display_name_snapshot}`
                    }
                    className={[
                      'admin-official-icon-button',
                      isPreview ? 'admin-official-icon-button--preview' : '',
                    ].filter(Boolean).join(' ')}
                    disabled={isSaving || !isPreview}
                    title={removalState.title}
                    type="button"
                    onClick={() => {
                      if (isPreview) {
                        onPreviewRemoval(participant)
                      }
                    }}
                  >
                    {isPreview ? <ClipboardListIcon /> : <TrashIcon />}
                  </button>
                  </div>
                )}
              </div>
            )
          })}
          </div>
        )}

        {activeRosterView === 'history' && (
          <div
            className="admin-official-roster-list admin-official-roster-list--history"
            role="table"
            aria-label="Roster history"
          >
            <div
              className="admin-official-roster-table-header admin-official-roster-table-header--history"
              role="row"
            >
              <span role="columnheader">Player</span>
              <span role="columnheader">Event</span>
              <span role="columnheader">Date</span>
            </div>

            {removedParticipants.length === 0 && (
              <p className="admin-official-empty">No roster history yet.</p>
            )}

            {removedParticipants.map((participant) => {
              const email = getParticipantEmail(participant)

              return (
                <div
                  className="admin-official-roster-row admin-official-roster-row--history"
                  key={participant.id}
                  role="row"
                >
                  <div className="admin-official-roster-player" role="cell">
                      <UserIcon />
                      <span>
                        <strong>{participant.display_name_snapshot}</strong>
                        {email && <small>{email}</small>}
                      </span>
                    </div>
                  <div className="admin-official-roster-event" role="cell">
                    {getHistoryLabel(participant, game)}
                  </div>
                  <div className="admin-official-roster-added" role="cell">
                    <strong>{formatRosterDate(getHistoryDate(participant))}</strong>
                  </div>
                </div>
              )
            })}
          </div>
        )}
      </section>

      {pendingAddUser && (
        <AdminOfficialGameSimpleConfirmModal
          confirmLabel="Add player"
          isSaving={isSaving}
          title={`Add ${pendingAddUser.display_name}?`}
          onClose={() => setPendingAddUser(null)}
          onConfirm={handleConfirmAddPlayer}
        />
      )}

    </>
  )
}

export default AdminOfficialGameRosterPanel
