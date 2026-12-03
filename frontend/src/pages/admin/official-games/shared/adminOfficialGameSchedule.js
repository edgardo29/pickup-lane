// Date input helpers for the official-game forms. Dates follow the game's own
// time zone, never the device's (Create Official Game, Section 4.2): today,
// the default date, and the latest start 30 days ahead use that calendar.

import {
  addDaysToDateValue,
  getGameTodayDate,
} from '../../../../features/game-schedule/gameDateTime.js'

export const OFFICIAL_GAME_TIME_ZONE = 'America/Chicago'

// The backend enforces the same limit in the game's own time zone.
export const OFFICIAL_SCHEDULE_DAYS_AHEAD = 30

const DEFAULT_DAYS_AHEAD = 10

export function getTodayDate(timeZone = OFFICIAL_GAME_TIME_ZONE) {
  return getGameTodayDate(timeZone)
}

export function getDefaultDate(timeZone = OFFICIAL_GAME_TIME_ZONE) {
  return addDaysToDateValue(getTodayDate(timeZone), DEFAULT_DAYS_AHEAD)
}

export function getLatestScheduleDate(timeZone = OFFICIAL_GAME_TIME_ZONE) {
  return addDaysToDateValue(getTodayDate(timeZone), OFFICIAL_SCHEDULE_DAYS_AHEAD)
}

// An empty or past date becomes today in the game's calendar. A date beyond
// the limit is kept, so the game step can report it.
export function clampDate(value, timeZone = OFFICIAL_GAME_TIME_ZONE) {
  const today = getTodayDate(timeZone)
  if (!value) {
    return today
  }

  return value < today ? today : value
}
