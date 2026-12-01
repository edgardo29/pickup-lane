import { useId, useRef } from 'react'
import { CheckCircle2, ClipboardList, Clock3, UsersRound } from 'lucide-react'
import { getRequesterInitials, getRequesterName } from './needASubFormatters.js'

export function NeedASubPlayerPanel({
  activeStatus, disabled = false,
  group,
  onAccept,
  onDecline,
  onRemove,
  onStatusChange,
  onViewWaitlist,
}) {
  const tabsId = useId()
  const tabRefs = useRef([])
  const panelId = `${tabsId}-panel`
  const statusTabs = [
    { id: 'pending', label: 'Pending', count: group.pending.length, Icon: Clock3 },
    { id: 'confirmed', label: 'Confirmed', count: group.confirmed.length, Icon: CheckCircle2 },
    { id: 'waitlist', label: 'Waitlist', count: group.waitlisted.length, Icon: UsersRound },
  ]
  const activeRequests = {
    pending: group.pending,
    confirmed: group.confirmed,
    waitlist: group.waitlisted,
  }[activeStatus] || []

  function handleTabKeyDown(event, index) {
    const nextIndex = {
      ArrowRight: (index + 1) % statusTabs.length,
      ArrowLeft: (index + statusTabs.length - 1) % statusTabs.length,
      Home: 0,
      End: statusTabs.length - 1,
    }[event.key]
    if (nextIndex === undefined) return
    event.preventDefault()
    onStatusChange(statusTabs[nextIndex].id)
    tabRefs.current[nextIndex]?.focus()
  }

  return (
    <section className="need-sub-manage-card need-sub-player-panel">
      <header className="need-sub-player-panel__header">
        <h2>
          <ClipboardList aria-hidden="true" />
          Requests
        </h2>
      </header>

      <div className="need-sub-request-tabs" role="tablist" aria-label="Request status">
        {statusTabs.map((tab, index) => {
          const TabIcon = tab.Icon

          return (
            <button
              ref={(node) => { tabRefs.current[index] = node }}
              id={`${tabsId}-${tab.id}`}
              aria-controls={panelId}
              aria-selected={activeStatus === tab.id}
              tabIndex={activeStatus === tab.id ? 0 : -1}
              onKeyDown={(event) => handleTabKeyDown(event, index)}
              className={activeStatus === tab.id ? 'need-sub-request-tabs__tab--active' : ''}
              key={tab.id}
              role="tab"
              type="button"
              onClick={() => onStatusChange(tab.id)}
            >
              <TabIcon aria-hidden="true" />
              <span>{tab.label}</span>
              <strong>{tab.count}</strong>
            </button>
          )
        })}
      </div>

      <PlayerSection
        id={panelId}
        labelledBy={`${tabsId}-${activeStatus}`}
        onViewWaitlist={onViewWaitlist}
        requests={activeRequests}
        status={activeStatus}
        waitlistTotal={group.waitlisted.length}
        renderActions={(request) => {
          if (activeStatus === 'pending') {
            return (
              <>
                <button
                  className="need-sub-manage-request__action need-sub-manage-request__action--primary"
                  disabled={disabled}
                  type="button"
                  onClick={() => onAccept(request)}
                >
                  Accept
                </button>
                <button
                  className="need-sub-manage-request__action need-sub-secondary-action"
                  disabled={disabled}
                  type="button"
                  onClick={() => onDecline(request)}
                >
                  Decline
                </button>
              </>
            )
          }

          if (activeStatus === 'confirmed') {
            return (
              <button
                className="need-sub-manage-request__action need-sub-secondary-action"
                disabled={disabled}
                type="button"
                onClick={() => onRemove(request)}
              >
                Remove
              </button>
            )
          }

          if (activeStatus === 'waitlist') {
            return (
              <button
                className="need-sub-manage-request__action need-sub-secondary-action"
                disabled={disabled}
                type="button"
                onClick={() => onDecline(request)}
              >
                Decline
              </button>
            )
          }

          return null
        }}
      />
    </section>
  )
}

function PlayerSection({
  id,
  labelledBy,
  onViewWaitlist = null,
  renderActions = null,
  requests,
  status,
  waitlistTotal = 0,
}) {
  const isWaitlist = status === 'waitlist'
  const emptyText = {
    pending: 'No pending requests',
    confirmed: 'No confirmed players',
    waitlist: 'No waitlisted players',
  }[status] || 'No requests'

  if (!requests.length) {
    return (
      <section id={id} role="tabpanel" aria-labelledby={labelledBy} tabIndex={0} className="need-sub-player-section need-sub-player-section--empty">
        <div className="need-sub-manage-empty need-sub-manage-empty--center">
          {emptyText}
        </div>
      </section>
    )
  }

  return (
    <section id={id} role="tabpanel" aria-labelledby={labelledBy} tabIndex={0} className="need-sub-player-section">
      <div className="need-sub-manage-request-list">
        {requests.map((request) => (
          <PlayerRow
            key={request.id}
            request={request}
            renderActions={renderActions}
          />
        ))}
      </div>
      {requests.length > 1 && (
        <p className="need-sub-player-section__count">
          {buildRequestCountText(status, requests.length)}
        </p>
      )}
      {isWaitlist && waitlistTotal > requests.length && (
        <button className="need-sub-waitlist-link" type="button" onClick={onViewWaitlist}>
          View all {waitlistTotal} waitlisted
        </button>
      )}
    </section>
  )
}

function PlayerRow({ renderActions, request }) {
  const actions = renderActions?.(request)

  return (
    <div className={`need-sub-manage-request ${actions ? '' : 'need-sub-manage-request--static'}`}>
      <span className="need-sub-manage-request__avatar" aria-hidden="true">
        {getRequesterInitials(request)}
      </span>
      <div>
        <strong>{getRequesterName(request)}</strong>
      </div>
      {actions && (
        <div className="need-sub-manage-request__actions">
          {actions}
        </div>
      )}
    </div>
  )
}

function buildRequestCountText(status, count) {
  const labels = {
    pending: count === 1 ? 'pending request' : 'pending requests',
    confirmed: count === 1 ? 'confirmed player' : 'confirmed players',
    waitlist: count === 1 ? 'waitlisted player' : 'waitlisted players',
  }

  return `Showing ${count} ${labels[status] || 'requests'}`
}
