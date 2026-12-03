import { adminOfficialTimeOptions } from './adminCreateOfficialGameData.js'

export function buildAdminOfficialAddress(form) {
  const stateLine = [form.state.trim(), form.postalCode.trim()].filter(Boolean).join(' ')
  const cityLine = [form.city.trim(), stateLine].filter(Boolean).join(', ')
  return [form.addressLine1.trim(), cityLine].filter(Boolean).join(', ')
}

export function formatAdminOfficialDate(date) {
  if (!date) {
    return 'Date not set'
  }

  return new Intl.DateTimeFormat('en-US', {
    weekday: 'short',
    month: 'short',
    day: 'numeric',
    year: 'numeric',
  }).format(new Date(`${date}T12:00:00`))
}

export function formatAdminOfficialTime(value) {
  return adminOfficialTimeOptions.find((option) => option.value === value)?.label || value
}

export function formatAdminOfficialMoney(value) {
  const cents = Math.round((Number(value) || 0) * 100)
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
  }).format(cents / 100)
}

// The game's title holds 150 characters.
const GAME_TITLE_MAX_LENGTH = 150

// The title the backend gives the game: the venue name and the format, with a
// name too long for the title shortened so the format still fits (Section 4.1).
export function buildAdminOfficialGeneratedTitle(form) {
  const format = form.formatLabel ? ` ${form.formatLabel}` : ''
  const venueName = (form.venueName.trim() || 'Official')
    .slice(0, GAME_TITLE_MAX_LENGTH - format.length)
    .trimEnd()
  return `${venueName}${format}`
}

export function formatAdminOfficialVenue(form) {
  return form.venueName || 'Venue not set'
}

export function getAdminOfficialReview(form) {
  return {
    date: formatAdminOfficialDate(form.date),
    time: `${formatAdminOfficialTime(form.startTime)} - ${formatAdminOfficialTime(form.endTime)}`,
    venue: formatAdminOfficialVenue(form),
    address: buildAdminOfficialAddress(form),
    price: formatAdminOfficialMoney(form.price),
  }
}
