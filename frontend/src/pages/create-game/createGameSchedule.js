import {
  addDaysToDateValue,
  buildGameIsoDateTime,
  getGameDateTimeInputs,
  getGameTodayDate,
} from '../../features/game-schedule/gameDateTime.js'

// Community games are scheduled in the market time zone. The form reads and
// shows dates and times there, whatever the device's time zone (Section 4.1).
export const GAME_TIME_ZONE = 'America/Chicago'

// A community game can start no more than this many days ahead; the backend
// enforces the same limit in the game's own time zone.
export const COMMUNITY_SCHEDULE_DAYS_AHEAD = 21

export function buildDateTime(date, time) {
  return buildGameIsoDateTime(date, time, GAME_TIME_ZONE)
}

export function clampDate(value) {
  if (!value) {
    return getTodayDate()
  }

  return value < getTodayDate() ? getTodayDate() : value
}

export function formatTime(value) {
  return new Intl.DateTimeFormat('en-US', {
    hour: 'numeric',
    minute: '2-digit',
  }).format(new Date(`2026-01-01T${value}:00`))
}

export function getDefaultDate() {
  return addDaysToDateValue(getTodayDate(), 10)
}

export function getTodayDate() {
  return getGameTodayDate(GAME_TIME_ZONE)
}

export function getLatestScheduleDate() {
  return addDaysToDateValue(getTodayDate(), COMMUNITY_SCHEDULE_DAYS_AHEAD)
}

// A saved start or end as the form's date and time inputs, in the game's zone.
export function toGameDateTimeInputs(value) {
  return getGameDateTimeInputs(value, GAME_TIME_ZONE)
}
