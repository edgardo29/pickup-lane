import {
  buildGameIsoDateTime,
  getGameDateTimeInputs,
} from '../../features/game-schedule/gameDateTime.js'
import { NEED_A_SUB_TIME_ZONE } from './needASubData.js'

function buildScheduledInstant(date, time, timeZone, savedInstant, savedTimeZone) {
  if (savedInstant && timeZone === savedTimeZone) {
    const saved = getGameDateTimeInputs(savedInstant, timeZone)
    if (date === saved.date && time === saved.time) {
      return savedInstant
    }
  }

  return buildGameIsoDateTime(date, time, timeZone)
}

export function buildNeedASubSchedule(form) {
  const timeZone = form.timezone || NEED_A_SUB_TIME_ZONE
  const saved = form.savedSchedule
  return {
    timezone: timeZone,
    starts_at: buildScheduledInstant(form.date, form.startTime, timeZone, saved?.startsAt, saved?.timeZone),
    ends_at: buildScheduledInstant(form.endDate || form.date, form.endTime, timeZone, saved?.endsAt, saved?.timeZone),
  }
}

export function buildNeedASubPayload(form, totalSpotsNeeded) {
  return {
    sport_type: 'soccer',
    format_label: form.formatLabel,
    environment_type: form.environment,
    skill_level: form.skillLevel,
    game_player_group: form.gamePlayerGroup,
    team_name: null,
    ...buildNeedASubSchedule(form),
    location_name: form.locationName.trim(),
    address_line_1: form.addressLine1.trim(),
    city: form.city.trim(),
    state: form.state.trim().toUpperCase(),
    postal_code: form.postalCode.trim(),
    country_code: 'US',
    neighborhood: form.neighborhood.trim() || null,
    subs_needed: totalSpotsNeeded,
    price_due_at_venue_cents: getPriceDueCents(form.priceDue),
    currency: 'USD',
    payment_note: null,
    notes: form.notes.trim() || null,
    positions: form.positions.map((position, index) => ({
      position_label: position.position_label,
      player_group: position.player_group,
      spots_needed: Number(position.spots_needed),
      sort_order: index,
    })),
  }
}

export function hydrateNeedASubForm(post) {
  // Saved times load in the post's time zone, so an unchanged save keeps them.
  const timeZone = post.timezone || NEED_A_SUB_TIME_ZONE
  const startsAt = getGameDateTimeInputs(post.starts_at, timeZone)
  const endsAt = getGameDateTimeInputs(post.ends_at, timeZone)

  return {
    savedSchedule: {
      startsAt: post.starts_at,
      endsAt: post.ends_at,
      timeZone,
    },
    date: startsAt.date,
    timezone: timeZone,
    startTime: startsAt.time,
    endTime: endsAt.time,
    endDate: endsAt.date,
    formatLabel: post.format_label,
    environment: post.environment_type || '',
    skillLevel: post.skill_level,
    gamePlayerGroup: post.game_player_group,
    locationName: post.location_name || '',
    addressLine1: post.address_line_1 || '',
    city: post.city || '',
    state: String(post.state || '').toUpperCase(),
    postalCode: post.postal_code || '',
    neighborhood: post.neighborhood || '',
    priceDue: formatHydratedPrice(post.price_due_at_venue_cents),
    notes: post.notes || '',
    positions: (post.positions || []).map((position, index) => ({
      id: position.id,
      pending_count: Number(position.pending_count || 0),
      position_label: position.position_label,
      confirmed_count: Number(position.confirmed_count || 0),
      player_group: position.player_group,
      spots_needed: position.spots_needed,
      sort_order: index,
      sub_waitlist_count: Number(position.sub_waitlist_count || 0),
    })),
  }
}

function getPriceDueCents(value) {
  const amount = Number(String(value || '').trim() || 0)
  if (!Number.isFinite(amount)) {
    return 0
  }

  return Math.max(0, Math.round(amount * 100))
}

function formatHydratedPrice(cents) {
  const amount = Number(cents || 0) / 100
  if (amount <= 0) {
    return ''
  }

  return Number.isInteger(amount) ? String(amount) : String(amount.toFixed(2))
}
