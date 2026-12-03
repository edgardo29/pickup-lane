import { buildGameIsoDateTime } from '../../../../features/game-schedule/gameDateTime.js'
import { VENUE_MODE_SELECTED } from './adminCreateOfficialGameData.js'

function cleanText(value) {
  return String(value ?? '').trim()
}

function moneyToCents(value) {
  const normalized = String(value ?? '').replace(/[^\d.]/g, '')
  return Math.round((Number(normalized) || 0) * 100)
}

// The backend builds the title from the venue's name and the format, so the
// page sends neither a title nor any host, roster, payment, or policy setting.
export function buildAdminCreateOfficialGamePayload(form) {
  const timeZone = cleanText(form.timezone) || 'America/Chicago'
  const location = form.venueMode === VENUE_MODE_SELECTED
    ? { venue_id: form.selectedVenueId }
    : {
        venue: {
          name: cleanText(form.venueName),
          address_line_1: cleanText(form.addressLine1),
          city: cleanText(form.city),
          state: cleanText(form.state),
          postal_code: cleanText(form.postalCode),
          country_code: cleanText(form.countryCode) || 'US',
          neighborhood: cleanText(form.neighborhood) || null,
        },
      }

  return {
    starts_at: buildGameIsoDateTime(form.date, form.startTime, timeZone),
    ends_at: buildGameIsoDateTime(form.date, form.endTime, timeZone),
    timezone: timeZone,
    format_label: form.formatLabel,
    game_player_group: form.gamePlayerGroup,
    skill_level: form.skillLevel,
    environment_type: form.environmentType,
    total_spots: Number(form.totalSpots),
    price_per_player_cents: moneyToCents(form.price),
    allow_guests: Boolean(form.allowGuests),
    max_guests_per_booking: Number(form.maxGuestsPerBooking),
    waitlist_enabled: Boolean(form.waitlistEnabled),
    is_chat_enabled: Boolean(form.isChatEnabled),
    game_notes: null,
    parking_notes: cleanText(form.parkingNotes) || null,
    ...location,
  }
}
