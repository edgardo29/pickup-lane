import { useMemo, useState } from 'react'
import { UserIcon } from '../../../../components/BrowseIcons.jsx'
import AdminOfficialGameSimpleConfirmModal from './AdminOfficialGameSimpleConfirmModal.jsx'
import AdminOfficialGameUserSearchField from './AdminOfficialGameUserSearchField.jsx'
import { useAdminOfficialGameUserSearch } from './useAdminOfficialGameUserSearch.js'

// Official Game Manage, Section 3.4: a confirmed player's paid spot is credited
// when they become host. A user outside the roster is added free.
const hostEligibilityReasonLabels = {
  current_host: 'Current host',
  game_full: 'Game is full',
  game_not_changeable: 'Game cannot change host',
  game_started: 'Game already started',
  inactive_user: 'Inactive user',
  overlapping_hosted_game: 'Hosts an overlapping game',
  spot_not_confirmed: 'Spot not confirmed',
}

function canAssignUser(user) {
  return Boolean(user.host_eligibility?.can_assign)
}

function isOnRoster(user) {
  return user.eligibility?.reason === 'already_on_roster'
}

function getHostResultLabel(user) {
  if (!canAssignUser(user)) {
    return hostEligibilityReasonLabels[user.host_eligibility?.reason] || 'Cannot host'
  }

  return isOnRoster(user) ? 'On roster' : 'Added free'
}

function AdminOfficialGameHostPanel({
  canAssignHost,
  canRemoveHost,
  game,
  hostAccountStatus,
  isSaving,
  onAssignHost,
  onRemoveHost,
  onSearchUsers,
  participants,
}) {
  const [pendingHostUser, setPendingHostUser] = useState(null)
  const [isRemoveHostConfirmOpen, setIsRemoveHostConfirmOpen] = useState(false)
  const [removeHostReason, setRemoveHostReason] = useState('')
  const search = useAdminOfficialGameUserSearch({
    canSelectUser: canAssignUser,
    isEnabled: canAssignHost,
    onSearchUsers,
  })
  const { selectedUser } = search
  const currentHostParticipant = useMemo(
    () => participants.find((participant) =>
      participant.user_id === game.host_user_id
      && participant.participant_status === 'confirmed',
    ),
    [game.host_user_id, participants],
  )
  const currentHostLabel = currentHostParticipant?.display_name_snapshot || 'No host assigned'
  const isHostSuspended = Boolean(game.host_user_id) && hostAccountStatus === 'suspended'

  function handleAssign(event) {
    event.preventDefault()
    if (selectedUser && canAssignUser(selectedUser)) {
      setPendingHostUser(selectedUser)
    }
  }

  async function handleConfirmAssignHost() {
    const didAssign = await onAssignHost({
      hostUserId: pendingHostUser.user_id,
      reason: '',
    })
    if (didAssign) {
      setPendingHostUser(null)
      search.resetSearch()
    }
  }

  async function handleConfirmRemoveHost() {
    const didRemove = await onRemoveHost(removeHostReason.trim())
    if (didRemove) {
      setIsRemoveHostConfirmOpen(false)
      setRemoveHostReason('')
    }
  }

  return (
    <>
      <section
        className="admin-official-panel admin-official-host"
        aria-label="Official game host"
      >
        <div className="admin-official-panel__heading">
          <div className="admin-official-panel-title">
            <UserIcon />
            <h2>Host</h2>
          </div>
        </div>

        <div className="admin-official-host-current">
          <span>Current host</span>
          <strong>{currentHostLabel}</strong>
          {isHostSuspended && (
            <em className="admin-official-host-flag">Suspended</em>
          )}
        </div>

        <div className="admin-official-host-controls">
          {canAssignHost && (
            <form
              className="admin-official-compact-form admin-official-host-form"
              onSubmit={handleAssign}
            >
              <AdminOfficialGameUserSearchField
                canSelectUser={canAssignUser}
                getResultLabel={getHostResultLabel}
                label="Change host"
                search={search}
              />
              <button
                className="admin-official-button admin-official-button--primary"
                disabled={isSaving || !selectedUser || !canAssignUser(selectedUser)}
                type="submit"
              >
                <span>Assign host</span>
              </button>
            </form>
          )}

          {canRemoveHost && (
            <div className="admin-official-button-row admin-official-host-remove">
              <button
                aria-label="Remove host"
                className="admin-official-button admin-official-button--danger-solid"
                disabled={isSaving || !game.host_user_id}
                type="button"
                onClick={() => {
                  setRemoveHostReason('')
                  setIsRemoveHostConfirmOpen(true)
                }}
              >
                <span>Remove host</span>
              </button>
            </div>
          )}
        </div>
      </section>

      {pendingHostUser && (
        <AdminOfficialGameSimpleConfirmModal
          confirmLabel="Assign host"
          description={
            pendingHostUser.host_eligibility?.credit_paid_spot
              ? 'Any eligible value for their own spot will be returned as game credit.'
              : undefined
          }
          isSaving={isSaving}
          title={
            isOnRoster(pendingHostUser)
              ? `Assign ${pendingHostUser.display_name} as host?`
              : `Add ${pendingHostUser.display_name} to the roster for free and make them host?`
          }
          onClose={() => setPendingHostUser(null)}
          onConfirm={handleConfirmAssignHost}
        />
      )}

      {isRemoveHostConfirmOpen && (
        <AdminOfficialGameSimpleConfirmModal
          confirmLabel="Remove host"
          isSaving={isSaving}
          reasonLabel="Internal reason"
          reasonMaxLength={1000}
          reasonPlaceholder="Required host removal reason"
          reasonValue={removeHostReason}
          requireReason
          title="Remove host?"
          variant="danger"
          onClose={() => {
            setIsRemoveHostConfirmOpen(false)
            setRemoveHostReason('')
          }}
          onConfirm={handleConfirmRemoveHost}
          onReasonChange={setRemoveHostReason}
        />
      )}
    </>
  )
}

export default AdminOfficialGameHostPanel
