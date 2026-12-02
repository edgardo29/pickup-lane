import { addDaysToDateValue, getGameTodayDate } from '../../features/game-schedule/gameDateTime.js'

export { US_STATE_OPTIONS } from '../../data/usStates.js'

export const FORMAT_OPTIONS = ['3v3', '4v4', '5v5', '6v6', '7v7', '8v8', '9v9', '10v10', '11v11']

export const SKILL_OPTIONS = [
  { label: 'Any Skill', value: 'any' },
  { label: 'Beginner', value: 'beginner' },
  { label: 'Recreational', value: 'recreational' },
  { label: 'Intermediate', value: 'intermediate' },
  { label: 'Advanced', value: 'advanced' },
  { label: 'Competitive', value: 'competitive' },
]

export const ENVIRONMENT_OPTIONS = [
  { label: 'Indoor', value: 'indoor' },
  { label: 'Outdoor', value: 'outdoor' },
]

export const GROUP_OPTIONS = [
  { label: 'Men', value: 'men' },
  { label: 'Women', value: 'women' },
  { label: 'Coed', value: 'coed' },
]

export const POSITION_OPTIONS = [
  { label: 'Field Player', value: 'field_player' },
  { label: 'Goalkeeper', value: 'goalkeeper' },
]

export const MAX_SUB_ROWS = 6
export const MAX_TOTAL_SUBS = 11
export const MAX_WAITLIST_REQUESTS_PER_POST = 25
export const needASubFieldLimits = {
  locationName: 60,
  addressLine1: 80,
  city: 50,
  postalCode: 10,
  neighborhood: 40,
  priceDue: 8,
  notes: 500,
}

// Need a Sub posts are created in, and filed under the dates of, the Chicago
// market's time zone. The form reads and shows dates and times there, whatever
// the device's time zone (Create Sub Post, Section 4.1).
export const NEED_A_SUB_TIME_ZONE = 'America/Chicago'

// A post can start no later than this many calendar days ahead; the backend
// enforces the same limit in the post's time zone.
export const MAX_SCHEDULE_DAYS_AHEAD = 14

export const POST_TABS = [
  { key: 'all', label: 'All Posts' },
  { key: 'mine', label: 'My Posts' },
]

export function buildInitialNeedASubForm() {
  return {
    date: getDefaultDate(),
    startTime: '19:00',
    endTime: '21:00',
    formatLabel: '',
    environment: '',
    skillLevel: '',
    gamePlayerGroup: '',
    locationName: '',
    addressLine1: '',
    city: '',
    state: '',
    postalCode: '',
    neighborhood: '',
    priceDue: '',
    notes: '',
    positions: getDefaultPositions(),
  }
}

export const TIME_OPTIONS = buildTimeOptions()

export function getTodayDate(timeZone = NEED_A_SUB_TIME_ZONE) {
  return getGameTodayDate(timeZone)
}

export function getLatestScheduleDate(timeZone = NEED_A_SUB_TIME_ZONE) {
  return addDaysToDateValue(getTodayDate(timeZone), MAX_SCHEDULE_DAYS_AHEAD)
}

export function getDefaultDate() {
  return addDaysToDateValue(getTodayDate(), 3)
}

function buildTimeOptions() {
  const options = []
  for (let hour = 5; hour <= 23; hour += 1) {
    for (let minute = 0; minute < 60; minute += 5) {
      const value = `${String(hour).padStart(2, '0')}:${String(minute).padStart(2, '0')}`
      const date = new Date(`2026-01-01T${value}:00`)
      options.push({
        value,
        label: new Intl.DateTimeFormat('en-US', {
          hour: 'numeric',
          minute: '2-digit',
        }).format(date),
      })
    }
  }
  return options
}

export function getDefaultPositions() {
  return [
    {
      position_label: 'field_player',
      player_group: '',
      spots_needed: 1,
      sort_order: 0,
    },
  ]
}

export function getPositionGroupOptions(postGroup) {
  if (postGroup === 'men') {
    return [{ label: 'Men', value: 'men' }]
  }

  if (postGroup === 'women') {
    return [{ label: 'Women', value: 'women' }]
  }

  return [
    { label: 'Any Player', value: 'open' },
    { label: 'Men', value: 'men' },
    { label: 'Women', value: 'women' },
  ]
}

export function getAllowedPositionGroups(postGroup) {
  return getPositionGroupOptions(postGroup).map((option) => option.value)
}

export function positionsAreCompatibleWithPostGroup(positions, postGroup) {
  if (!postGroup) {
    return true
  }

  const allowedGroups = new Set(getAllowedPositionGroups(postGroup))

  return positions.every((position) =>
    !position.player_group || allowedGroups.has(position.player_group)
  )
}

export function gamePlayerGroupCreatesPositionConflict(postGroup, positions) {
  return !positionsAreCompatibleWithPostGroup(positions, postGroup)
}

export function getNextPosition(positions, postGroup) {
  const groups = getPositionGroupOptions(postGroup).map((option) => option.value)

  for (const position of POSITION_OPTIONS) {
    const hasDraftRow = positions.some((currentPosition) =>
      currentPosition.position_label === position.value && !currentPosition.player_group
    )
    const hasAvailableGroup = groups.some((group) =>
      !positionGroupCreatesAnyConflict(group, positions, null, position.value)
    )

    if (!hasDraftRow && hasAvailableGroup) {
      return {
        position_label: position.value,
        player_group: '',
      }
    }
  }

  return null
}

export function buildAddedPositions(currentForm) {
  const nextPosition = getNextPosition(currentForm.positions, currentForm.gamePlayerGroup)

  if (!nextPosition) {
    return currentForm.positions
  }

  return [
    ...currentForm.positions,
    {
      ...nextPosition,
      spots_needed: 1,
      sort_order: currentForm.positions.length,
    },
  ]
}

export function positionGroupCreatesAnyConflict(group, positions, rowIndex, positionLabel) {
  const otherRows = positions.filter((position, index) =>
    index !== rowIndex && position.position_label === positionLabel
  )

  if (otherRows.some((position) => position.player_group === group)) {
    return true
  }

  if (group === 'open') {
    return otherRows.some((position) => ['men', 'women'].includes(position.player_group))
  }

  return ['men', 'women'].includes(group)
    && otherRows.some((position) => position.player_group === 'open')
}

export function positionLabelCreatesAnyConflict(positionLabel, positions, rowIndex, group) {
  const otherRows = positions.filter((position, index) =>
    index !== rowIndex && position.position_label === positionLabel
  )

  if (otherRows.some((position) => position.player_group === group)) {
    return true
  }

  if (group === 'open') {
    return otherRows.some((position) => ['men', 'women'].includes(position.player_group))
  }

  return ['men', 'women'].includes(group)
    && otherRows.some((position) => position.player_group === 'open')
}

export function getAnyExclusivePositionConflict(positions) {
  for (const option of POSITION_OPTIONS) {
    const groups = new Set(
      positions
        .filter((position) => position.position_label === option.value)
        .map((position) => position.player_group),
    )

    if (groups.has('open') && (groups.has('men') || groups.has('women'))) {
      return option.value
    }
  }

  return ''
}
