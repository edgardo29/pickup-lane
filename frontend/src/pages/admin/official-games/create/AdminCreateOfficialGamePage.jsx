import { useCallback, useEffect, useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../../../../hooks/useAuth.js'
import '../../../../styles/admin/AdminOfficialGames.css'
import '../../../../styles/admin/AdminOfficialGameCreate.css'
import AdminCreateOfficialGameLayout from './AdminCreateOfficialGameLayout.jsx'
import {
  buildInitialAdminOfficialGameForm,
  getPlaceHoldingVenuePhotos,
  MAX_VENUE_PHOTOS,
  placeNewVenuePhotos,
  VENUE_MODE_SELECTED,
  withSelectedVenue,
  withVenueMode,
} from './adminCreateOfficialGameData.js'
import { buildAdminCreateOfficialGamePayload } from './adminCreateOfficialGamePayloads.js'
import {
  validateAdminOfficialCreateForm,
  validateAdminOfficialCreateStep,
  validateVenuePhotoPlaces,
} from './adminCreateOfficialGameValidation.js'
import {
  assertAdminVenueImageUploadsReady,
  createAdminOfficialGame,
  listAdminVenueImages,
  searchAdminVenues,
  uploadAdminVenueImagesSequentially,
} from '../shared/adminOfficialGamesApi.js'

const MAX_VENUE_PHOTO_BYTES = 8 * 1024 * 1024
const ALLOWED_VENUE_PHOTO_TYPES = new Set(['image/jpeg', 'image/png', 'image/webp'])
const PHOTO_RULES_MESSAGE = 'Add up to 3 JPG, PNG, or WebP photos under 8 MB each.'
const NO_SAVED_PHOTO_LOAD = { venueId: '', images: [], error: '' }

function isAllowedVenuePhoto(file) {
  return ALLOWED_VENUE_PHOTO_TYPES.has(file.type) && file.size <= MAX_VENUE_PHOTO_BYTES
}

function createPhotoId(file) {
  const randomId = typeof globalThis.crypto?.randomUUID === 'function'
    ? globalThis.crypto.randomUUID()
    : `${Date.now()}-${Math.random().toString(16).slice(2)}`

  return `${file.name}-${file.size}-${file.lastModified}-${randomId}`
}

function AdminCreateOfficialGamePage() {
  const { currentUser } = useAuth()
  const navigate = useNavigate()
  const [activeStep, setActiveStep] = useState(1)
  const [createdGameId, setCreatedGameId] = useState('')
  const [form, setForm] = useState(buildInitialAdminOfficialGameForm)
  const [venuePhotos, setVenuePhotos] = useState([])
  const [saveState, setSaveState] = useState('idle')
  const [pageError, setPageError] = useState('')
  const [photoError, setPhotoError] = useState('')
  const [photoUploadError, setPhotoUploadError] = useState('')
  const [stepError, setStepError] = useState('')
  const [savedPhotoLoad, setSavedPhotoLoad] = useState(NO_SAVED_PHOTO_LOAD)
  const venuePhotosRef = useRef(venuePhotos)
  const selectedVenueId = form.venueMode === VENUE_MODE_SELECTED ? form.selectedVenueId : ''

  useEffect(() => {
    venuePhotosRef.current = venuePhotos
  }, [venuePhotos])

  useEffect(
    () => () => {
      venuePhotosRef.current.forEach((photo) => URL.revokeObjectURL(photo.previewUrl))
    },
    [],
  )

  // A selected saved venue's photos, which the new photos join (Section 3.2).
  useEffect(() => {
    if (!selectedVenueId) {
      return undefined
    }

    let isCurrent = true
    listAdminVenueImages({ firebaseUser: currentUser, venueId: selectedVenueId })
      .then((images) => {
        if (isCurrent) {
          setSavedPhotoLoad({
            venueId: selectedVenueId,
            images: getPlaceHoldingVenuePhotos(images),
            error: '',
          })
        }
      })
      .catch((error) => {
        if (isCurrent) {
          setSavedPhotoLoad({
            venueId: selectedVenueId,
            images: [],
            error: ['This venue\'s photos could not be loaded.', error.message]
              .filter(Boolean).join(' '),
          })
        }
      })

    return () => {
      isCurrent = false
    }
  }, [currentUser, selectedVenueId])

  const savedPhotos = getSavedPhotos(selectedVenueId, savedPhotoLoad)
  const placedVenuePhotos = placeNewVenuePhotos(venuePhotos, savedPhotos.images)
  const freePhotoPlaces = savedPhotos.status === 'none' || savedPhotos.status === 'ready'
    ? MAX_VENUE_PHOTOS - savedPhotos.images.length
    : 0

  // The venue picker searches again whenever this function changes, so it
  // changes only when the signed-in account does.
  const searchVenues = useCallback(
    (search) => searchAdminVenues({ firebaseUser: currentUser, search }),
    [currentUser],
  )

  function updateField(field, value) {
    setPageError('')
    setStepError('')
    setForm((currentForm) => ({
      ...currentForm,
      [field]: value,
    }))
  }

  function selectVenue(venue) {
    setPageError('')
    setStepError('')
    setSavedPhotoLoad(NO_SAVED_PHOTO_LOAD)
    setForm((currentForm) => withSelectedVenue(currentForm, venue))
  }

  function changeVenueMode(venueMode) {
    setPageError('')
    setStepError('')
    setForm((currentForm) => withVenueMode(currentForm, venueMode))
  }

  function addVenuePhotos(files) {
    const selectedFiles = Array.from(files || [])
    if (selectedFiles.length === 0) {
      return
    }

    // Files past the venue's free places, or breaking the photo rules, are
    // rejected; the rest are added.
    const remainingPlaces = Math.max(freePhotoPlaces - venuePhotos.length, 0)
    const acceptedFiles = selectedFiles.slice(0, remainingPlaces).filter(isAllowedVenuePhoto)
    setPhotoError(acceptedFiles.length < selectedFiles.length ? PHOTO_RULES_MESSAGE : '')

    const addedPhotos = acceptedFiles.map((file) => ({
      id: createPhotoId(file),
      file,
      name: file.name,
      previewUrl: URL.createObjectURL(file),
      size: file.size,
    }))
    setVenuePhotos((currentPhotos) => [...currentPhotos, ...addedPhotos])
  }

  function removeVenuePhoto(photoId) {
    setPhotoError('')
    setStepError('')
    const removedPhoto = venuePhotos.find((photo) => photo.id === photoId)
    if (removedPhoto) {
      URL.revokeObjectURL(removedPhoto.previewUrl)
    }
    setVenuePhotos((currentPhotos) => currentPhotos.filter((photo) => photo.id !== photoId))
  }

  function getVenuePhotoPlacesError() {
    return validateVenuePhotoPlaces({ photoCount: venuePhotos.length, savedPhotos })
  }

  function goNext() {
    const error = validateAdminOfficialCreateStep(activeStep, form)
      || (activeStep === 2 ? getVenuePhotoPlacesError() : '')
    if (error) {
      setStepError(error)
      return
    }

    setActiveStep((step) => Math.min(step + 1, 4))
  }

  function goBack() {
    setStepError('')
    setActiveStep((step) => Math.max(step - 1, 1))
  }

  function handleCancel() {
    navigate('/admin/official-games')
  }

  // The photos join the venue the game was created at, which can be a saved
  // venue the entered location matched, so they take that venue's free places
  // as it is now (Section 3.2). A photo with no place left is not added.
  async function uploadVenuePhotos(venueId) {
    const venueImages = await listAdminVenueImages({ firebaseUser: currentUser, venueId })
    const placedPhotos = placeNewVenuePhotos(venuePhotos, getPlaceHoldingVenuePhotos(venueImages))
    const photosWithPlace = placedPhotos.filter((photo) => photo.sortOrder !== null)
    await uploadAdminVenueImagesSequentially({
      firebaseUser: currentUser,
      photos: photosWithPlace,
      venueId,
    })

    const notAddedCount = placedPhotos.length - photosWithPlace.length
    if (notAddedCount > 0) {
      throw new Error(
        `The venue already has ${MAX_VENUE_PHOTOS} photos, so ${notAddedCount} `
        + `${notAddedCount === 1 ? 'photo was' : 'photos were'} not added.`,
      )
    }
  }

  async function handleCreateGame() {
    if (createdGameId) {
      return
    }

    const photoPlacesMessage = getVenuePhotoPlacesError()
    const validationError = validateAdminOfficialCreateForm(form)
      || (photoPlacesMessage ? { step: 2, message: photoPlacesMessage } : null)
    if (validationError) {
      setActiveStep(validationError.step)
      setStepError(validationError.message)
      return
    }

    setSaveState('saving')
    setPageError('')
    setPhotoError('')
    let createdGame = null

    try {
      if (venuePhotos.length > 0) {
        setSaveState('checking_photos')
        await assertAdminVenueImageUploadsReady({ firebaseUser: currentUser })
      }

      setSaveState('saving')
      const response = await createAdminOfficialGame({
        firebaseUser: currentUser,
        payload: buildAdminCreateOfficialGamePayload(form),
      })
      createdGame = response.game

      if (venuePhotos.length > 0) {
        setSaveState('uploading')
        await uploadVenuePhotos(createdGame.venue_id)
      }

      navigate('/admin/official-games')
    } catch (error) {
      if (createdGame?.id) {
        // The game exists even though a photo did not upload (Section 4.4).
        setCreatedGameId(createdGame.id)
        setPhotoUploadError(error.message || 'A venue photo could not be uploaded.')
        setSaveState('created')
        return
      }

      setPageError(error.message || 'Official game could not be created.')
      setSaveState('idle')
    }
  }

  return (
    <AdminCreateOfficialGameLayout
      activeStep={activeStep}
      createdGameId={createdGameId}
      form={form}
      pageError={pageError}
      photoError={photoError}
      photoUploadError={photoUploadError}
      canAddPhotos={venuePhotos.length < freePhotoPlaces}
      photos={placedVenuePhotos}
      savedPhotos={savedPhotos}
      saveState={saveState}
      stepError={stepError}
      onBack={goBack}
      onCancel={handleCancel}
      onCreate={handleCreateGame}
      onNext={goNext}
      onPhotoAdd={addVenuePhotos}
      onPhotoRemove={removeVenuePhoto}
      onSearchVenues={searchVenues}
      onUpdateField={updateField}
      onVenueModeChange={changeVenueMode}
      onVenueSelect={selectVenue}
    />
  )
}

// The selected saved venue's photos as the page knows them: none when no saved
// venue is selected, then loading until its own answer arrives.
function getSavedPhotos(selectedVenueId, savedPhotoLoad) {
  if (!selectedVenueId) {
    return { status: 'none', images: [], error: '' }
  }

  if (savedPhotoLoad.venueId !== selectedVenueId) {
    return { status: 'loading', images: [], error: '' }
  }

  return {
    status: savedPhotoLoad.error ? 'error' : 'ready',
    images: savedPhotoLoad.images,
    error: savedPhotoLoad.error,
  }
}

export default AdminCreateOfficialGamePage
