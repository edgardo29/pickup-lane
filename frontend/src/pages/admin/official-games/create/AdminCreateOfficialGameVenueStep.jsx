import { useRef } from 'react'
import { MapPinIcon, PlusCircleIcon } from '../../../../components/BrowseIcons.jsx'
import { FormErrorMessage } from '../../../../components/FormErrorMessage.jsx'
import VenuePicker from '../../../../features/venue-picker/VenuePicker.jsx'
import { formatVenueAddress } from '../../../../features/venue-picker/venuePickerFormatters.js'
import {
  AdminCreateSelectInput,
  AdminCreateStepHeading,
  AdminCreateTextarea,
  AdminCreateTextInput,
} from './AdminCreateOfficialGameControls.jsx'
import {
  adminOfficialCreateFieldLimits,
  US_STATE_OPTIONS,
  VENUE_MODE_NEW,
  VENUE_MODE_SEARCH,
  VENUE_MODE_SELECTED,
} from './adminCreateOfficialGameData.js'

function SelectedVenue({ form, onChangeVenue }) {
  const address = formatVenueAddress({
    address_line_1: form.addressLine1,
    city: form.city,
    postal_code: form.postalCode,
    state: form.state,
  })

  return (
    <div className="admin-create-selected-venue" aria-label="Selected venue" role="group">
      <div>
        <strong>{form.venueName}</strong>
        <span>{address}</span>
        {form.neighborhood && <span>{form.neighborhood}</span>}
      </div>
      <button className="admin-create-secondary" type="button" onClick={onChangeVenue}>
        Change venue
      </button>
    </div>
  )
}

function NewVenueFields({ form, onSearchVenues, updateField }) {
  return (
    <>
      <div className="admin-create-location-fields">
        <div className="admin-create-location-field admin-create-location-field--venue">
          <AdminCreateTextInput
            field="venueName"
            form={form}
            label="Venue name"
            maxLength={adminOfficialCreateFieldLimits.venueName}
            updateField={updateField}
          />
        </div>
        <div className="admin-create-location-field admin-create-location-field--street">
          <AdminCreateTextInput
            field="addressLine1"
            form={form}
            label="Street address"
            maxLength={adminOfficialCreateFieldLimits.addressLine1}
            updateField={updateField}
          />
        </div>
        <div className="admin-create-location-field admin-create-location-field--city">
          <AdminCreateTextInput
            field="city"
            form={form}
            label="City"
            maxLength={adminOfficialCreateFieldLimits.city}
            updateField={updateField}
          />
        </div>
        <div className="admin-create-location-field admin-create-location-field--state">
          <AdminCreateSelectInput
            field="state"
            form={form}
            label="State"
            options={US_STATE_OPTIONS}
            updateField={updateField}
          />
        </div>
        <div className="admin-create-location-field admin-create-location-field--zip">
          <AdminCreateTextInput
            field="postalCode"
            form={form}
            label="ZIP code"
            maxLength={adminOfficialCreateFieldLimits.postalCode}
            updateField={updateField}
          />
        </div>
        <div className="admin-create-location-field admin-create-location-field--neighborhood">
          <AdminCreateTextInput
            field="neighborhood"
            form={form}
            label="Neighborhood (optional)"
            maxLength={adminOfficialCreateFieldLimits.neighborhood}
            updateField={updateField}
          />
        </div>
      </div>
      <button className="admin-create-secondary admin-create-venue-switch" type="button" onClick={onSearchVenues}>
        Search saved venues instead
      </button>
    </>
  )
}

function AdminCreateOfficialGameVenueStep({
  canAddPhotos,
  form,
  onPhotoAdd,
  onPhotoRemove,
  onSearchVenues,
  onVenueModeChange,
  onVenueSelect,
  photoError,
  photos,
  savedPhotos,
  updateField,
}) {
  const photoInputRef = useRef(null)
  // Only photos that have a place count toward the venue's three.
  const usedPhotoPlaces = savedPhotos.images.length
    + photos.filter((photo) => photo.sortOrder !== null).length

  function openPhotoPicker() {
    photoInputRef.current?.click()
  }

  function handlePhotoChange(event) {
    onPhotoAdd(event.target.files)
    event.target.value = ''
  }

  return (
    <>
      <AdminCreateStepHeading
        title="Where will you play?"
        text="Search saved venues first, or create a new venue when none fits."
      />

      {form.venueMode === VENUE_MODE_SEARCH && (
        <VenuePicker
          searchVenues={onSearchVenues}
          onCreateNew={() => onVenueModeChange(VENUE_MODE_NEW)}
          onSelect={onVenueSelect}
        />
      )}

      {form.venueMode === VENUE_MODE_SELECTED && (
        <SelectedVenue form={form} onChangeVenue={() => onVenueModeChange(VENUE_MODE_SEARCH)} />
      )}

      {form.venueMode === VENUE_MODE_NEW && (
        <NewVenueFields
          form={form}
          updateField={updateField}
          onSearchVenues={() => onVenueModeChange(VENUE_MODE_SEARCH)}
        />
      )}

      <div className="admin-create-location-note">
        <AdminCreateTextarea
          field="parkingNotes"
          form={form}
          label="Parking note (optional)"
          maxLength={adminOfficialCreateFieldLimits.parkingNotes}
          placeholder="Share parking info or nearby options."
          updateField={updateField}
        />
      </div>

      <div className="admin-create-photo-panel" aria-label="Venue photos" role="group">
        <div>
          <MapPinIcon />
          <div>
            <h3>Venue photos</h3>
            <p>{usedPhotoPlaces ? `${usedPhotoPlaces}/3 photos` : 'No venue photos added yet.'}</p>
          </div>
        </div>
        <button type="button" disabled={!canAddPhotos} onClick={openPhotoPicker}>
          <PlusCircleIcon />
          Add photos
        </button>
        <input
          ref={photoInputRef}
          accept="image/jpeg,image/png,image/webp"
          aria-label="Choose venue photos"
          className="admin-create-photo-input"
          disabled={!canAddPhotos}
          multiple
          type="file"
          onChange={handlePhotoChange}
        />
      </div>

      {savedPhotos.status === 'loading' && (
        <p className="admin-create-photo-status" role="status">Loading venue photos...</p>
      )}
      <FormErrorMessage>{savedPhotos.error}</FormErrorMessage>
      <FormErrorMessage>{photoError}</FormErrorMessage>

      {savedPhotos.images.length > 0 && (
        <div className="admin-create-photo-grid" aria-label="Saved venue photos" role="group">
          {savedPhotos.images.map((image) => (
            <figure className="admin-create-photo-thumb" key={image.id}>
              {image.image_url ? (
                <img src={image.image_url} alt="" />
              ) : (
                // An upload that was never finished still holds its place.
                <div className="admin-create-photo-thumb__unfinished">Upload not finished</div>
              )}
              <figcaption>
                <span>{describeSavedPhotoPlace(image)}</span>
              </figcaption>
            </figure>
          ))}
        </div>
      )}

      {photos.length > 0 && (
        <div className="admin-create-photo-grid" aria-label="Selected venue photos" role="group">
          {photos.map((photo) => (
            <figure className="admin-create-photo-thumb" key={photo.id}>
              <img src={photo.previewUrl} alt="" />
              <figcaption>
                <span>{describePhotoPlace(photo)}</span>
                <button
                  className="admin-create-photo-remove"
                  type="button"
                  aria-label={describePhotoRemoval(photo)}
                  title="Remove photo"
                  onClick={() => onPhotoRemove(photo.id)}
                >
                  <span aria-hidden="true" />
                </button>
              </figcaption>
            </figure>
          ))}
        </div>
      )}
    </>
  )
}

// A saved photo's place, with places 0 to 2 shown as photos 1 to 3. Only a
// finished upload is the venue's primary photo, as the backend counts it.
function describeSavedPhotoPlace(image) {
  return image.is_primary && image.image_status === 'active'
    ? 'Primary'
    : `Photo ${image.sort_order + 1}`
}

// A new photo's place among the venue's photos; "No room" when the venue has
// no free place left for it.
function describePhotoPlace(photo) {
  if (photo.isPrimary) {
    return 'Primary'
  }

  return photo.sortOrder === null ? 'No room' : `Photo ${photo.sortOrder + 1}`
}

function describePhotoRemoval(photo) {
  if (photo.isPrimary) {
    return 'Remove primary photo'
  }

  return photo.sortOrder === null
    ? 'Remove photo with no room'
    : `Remove photo ${photo.sortOrder + 1}`
}

export default AdminCreateOfficialGameVenueStep
