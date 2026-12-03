import {
  createGameFieldLimits,
  environmentOptions,
  formatOptions,
  MAX_TOTAL_SPOTS,
  MINIMUM_TOTAL_SPOTS,
  playerGroupOptions,
  skillLevelOptions,
  timeOptions,
} from '../../../create-game/createGameData.js'
import {
  clampDate,
  getDefaultDate,
  getLatestScheduleDate,
  getTodayDate,
  OFFICIAL_SCHEDULE_DAYS_AHEAD,
} from '../shared/adminOfficialGameSchedule.js'

export { US_STATE_OPTIONS } from '../../../../data/usStates.js'
export { clampDate, getLatestScheduleDate, getTodayDate, OFFICIAL_SCHEDULE_DAYS_AHEAD }

export const adminCreateOfficialGameSteps = [
  { id: 1, label: 'Game' },
  { id: 2, label: 'Location' },
  { id: 3, label: 'Details' },
  { id: 4, label: 'Review & Create', mobileLabel: 'Review' },
]

export const adminOfficialCreateFieldLimits = {
  venueName: createGameFieldLimits.venueName,
  addressLine1: createGameFieldLimits.street,
  city: createGameFieldLimits.city,
  postalCode: createGameFieldLimits.zip,
  neighborhood: createGameFieldLimits.neighborhood,
  // Create and Edit Official Game allow a parking note of up to 160 characters.
  parkingNotes: 160,
}

// A venue holds at most three photos, in places 0 to 2. A photo waiting for
// its upload holds a place too, as the backend counts it.
export const MAX_VENUE_PHOTOS = 3
const VENUE_PHOTO_PLACES = [0, 1, 2]
const PLACE_HOLDING_PHOTO_STATUSES = new Set(['pending_upload', 'active'])

export function getPlaceHoldingVenuePhotos(images) {
  return images.filter((image) => PLACE_HOLDING_PHOTO_STATUSES.has(image.image_status))
}

// The places new photos take among a venue's saved photos: its free places in
// order, and primary only when the venue has no primary photo. A photo with no
// free place left gets none, and is never the primary photo.
export function placeNewVenuePhotos(photos, savedPhotos) {
  const takenPlaces = new Set(savedPhotos.map((image) => image.sort_order))
  const freePlaces = VENUE_PHOTO_PLACES
    .filter((place) => !takenPlaces.has(place))
    .slice(0, Math.max(MAX_VENUE_PHOTOS - savedPhotos.length, 0))
  const hasPrimary = savedPhotos.some(
    (image) => image.is_primary && image.image_status === 'active',
  )

  return photos.map((photo, index) => {
    const sortOrder = freePlaces[index] ?? null
    return {
      ...photo,
      isPrimary: !hasPrimary && index === 0 && sortOrder !== null,
      sortOrder,
    }
  })
}

// How staff choose the location: searching saved venues, a selected saved
// venue, or a new venue they enter.
export const VENUE_MODE_SEARCH = 'search'
export const VENUE_MODE_SELECTED = 'selected'
export const VENUE_MODE_NEW = 'new'

export const adminOfficialFormatOptions = formatOptions
export const adminOfficialEnvironmentOptions = environmentOptions
export const adminOfficialMaxTotalSpots = MAX_TOTAL_SPOTS
export const adminOfficialMinTotalSpots = MINIMUM_TOTAL_SPOTS
export const adminOfficialPlayerGroupOptions = playerGroupOptions
export const adminOfficialSkillLevelOptions = skillLevelOptions
export const adminOfficialTimeOptions = timeOptions

export const initialAdminOfficialGameForm = {
  date: getDefaultDate(),
  startTime: '19:00',
  endTime: '20:00',
  timezone: 'America/Chicago',
  venueMode: VENUE_MODE_SEARCH,
  selectedVenueId: '',
  venueName: '',
  addressLine1: '',
  city: '',
  state: '',
  postalCode: '',
  countryCode: 'US',
  neighborhood: '',
  formatLabel: '',
  gamePlayerGroup: '',
  skillLevel: '',
  environmentType: '',
  totalSpots: '',
  price: 15,
  allowGuests: true,
  maxGuestsPerBooking: 2,
  waitlistEnabled: true,
  isChatEnabled: true,
  parkingNotes: '',
  reason: '',
}

// A new create form, with the default date read from the game's calendar now.
export function buildInitialAdminOfficialGameForm() {
  return {
    ...initialAdminOfficialGameForm,
    date: getDefaultDate(initialAdminOfficialGameForm.timezone),
  }
}

const EMPTY_LOCATION = {
  selectedVenueId: '',
  venueName: '',
  addressLine1: '',
  city: '',
  state: '',
  postalCode: '',
  neighborhood: '',
}

// The form's location after staff select a saved venue: its saved location.
export function withSelectedVenue(form, venue) {
  return {
    ...form,
    venueMode: VENUE_MODE_SELECTED,
    selectedVenueId: venue.id,
    venueName: venue.name,
    addressLine1: venue.address_line_1,
    city: venue.city,
    state: venue.state,
    postalCode: venue.postal_code,
    neighborhood: venue.neighborhood || '',
  }
}

// The form's location after staff go back to searching or start a new venue.
export function withVenueMode(form, venueMode) {
  return { ...form, ...EMPTY_LOCATION, venueMode }
}
