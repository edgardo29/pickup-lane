import { screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import {
  COMPLETE, CREATE, READINESS, SEARCH, UPLOAD_URL, VENUE_PHOTOS, completedImage, createdGame,
  enterNewVenue, fakeApi, fakeStorage, fillGameStep, id, invalidImageError, nextButton,
  renderPage, requestsTo, savedVenue, savedVenueImage, signIn, storageUnavailableError,
  unfinishedVenueImage, uploadTicket,
} from './createOfficialGameTestKit.jsx'

vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
  ...(await importOriginal()), apiRequest: vi.fn(),
}))
vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))

const PHOTO_RULES = 'Add up to 3 JPG, PNG, or WebP photos under 8 MB each.'

beforeEach(() => {
  signIn()
  // The browser's previews of chosen files, which jsdom does not make.
  URL.createObjectURL = vi.fn((file) => `blob:preview-${file.name}`)
  URL.revokeObjectURL = vi.fn()
})

function photo(name, { type = 'image/jpeg', size } = {}) {
  const file = new File([`photo ${name}`], name, { type })
  if (size) Object.defineProperty(file, 'size', { value: size })
  return file
}

// The backend's answers for a creation with photos that all upload, at a new
// venue with no photos yet.
function photosUpload() {
  const tickets = []
  return {
    [READINESS]: { ready: true },
    [CREATE]: ({ body }) => createdGame(body),
    [VENUE_PHOTOS]: [],
    [UPLOAD_URL]: ({ path, body }) => {
      const venueId = path.split('/')[3]
      const ticket = uploadTicket(body, { venueId, imageId: id(500 + tickets.length) })
      tickets.push(ticket)
      return ticket
    },
    [COMPLETE]: ({ path }) => completedImage(tickets.find((ticket) => path.includes(ticket.image.id))),
  }
}

async function openLocationStep(user) {
  renderPage()
  await fillGameStep(user)
  await user.click(nextButton())
  await enterNewVenue(user)
}

// A saved venue that an earlier game gave photos, at the places listed.
const SAVED_VENUE = savedVenue(1, { name: 'Union Park' })

function savedPhotosAt(places) {
  return places.map(([sortOrder, isPrimary], number) => (
    savedVenueImage(SAVED_VENUE.id, { number, sortOrder, isPrimary })
  ))
}

async function openLocationStepWithoutVenue(user) {
  renderPage()
  await fillGameStep(user)
  await user.click(nextButton())
}

async function selectSavedVenue(user) {
  await user.type(screen.getByRole('searchbox', { name: 'Search saved venues' }), 'union')
  await user.click(await screen.findByRole('button', { name: /Union Park/ }))
}

async function addPhotos(user, files) {
  await user.upload(screen.getByLabelText('Choose venue photos'), files)
}

async function createGame(user) {
  await user.click(nextButton())
  await user.click(nextButton())
  await user.click(screen.getByRole('button', { name: /Create Official Game/ }))
}

describe('Create Official Game photos', () => {
  it('F29-2: three photos are uploaded to the created venue in order, with the first as primary', async () => {
    fakeApi(photosUpload())
    const storage = fakeStorage()
    const user = userEvent.setup()
    await openLocationStep(user)
    const files = [photo('entrance.jpg'), photo('field.png', { type: 'image/png' }), photo('lot.webp', { type: 'image/webp' })]

    await addPhotos(user, files)
    await createGame(user)

    await screen.findByRole('heading', { name: 'Official Games' })
    const venueId = id(401)
    expect(requestsTo(UPLOAD_URL).map(({ path, body }) => [path, body])).toEqual(
      files.map((file, index) => [
        `/admin/venues/${venueId}/images/upload-url`,
        {
          file_name: file.name,
          content_type: file.type,
          size_bytes: file.size,
          image_role: index === 0 ? 'card' : 'gallery',
          is_primary: index === 0,
          sort_order: index,
        },
      ]),
    )
    expect(storage.mock.calls.map(([, options]) => options.body)).toEqual(files)
    expect(requestsTo(COMPLETE).map(({ path }) => path)).toEqual(
      [500, 501, 502].map((number) => `/admin/venue-images/${id(number)}/complete`),
    )
  })

  it('F29, Section 3.2: a photo removed before publishing is not uploaded', async () => {
    fakeApi(photosUpload())
    const storage = fakeStorage()
    const user = userEvent.setup()
    await openLocationStep(user)
    const kept = photo('field.jpg')

    await addPhotos(user, [photo('blurry.jpg'), kept])
    await user.click(screen.getByRole('button', { name: 'Remove primary photo' }))
    await createGame(user)

    await screen.findByRole('heading', { name: 'Official Games' })
    expect(requestsTo(UPLOAD_URL).map(({ body }) => [body.file_name, body.is_primary, body.sort_order]))
      .toEqual([['field.jpg', true, 0]])
    expect(storage.mock.calls.map(([, options]) => options.body)).toEqual([kept])
  })

  it('F29-10: a fourth photo is rejected with the photo rules message', async () => {
    fakeApi({})
    const user = userEvent.setup()
    await openLocationStep(user)

    await addPhotos(user, ['1.jpg', '2.jpg', '3.jpg', '4.jpg'].map((name) => photo(name)))

    expect(screen.getByRole('alert')).toHaveTextContent(PHOTO_RULES)
    expect(within(screen.getByLabelText('Selected venue photos')).getAllByRole('figure')).toHaveLength(3)
  })

  it('F29-10: an unsupported file type is rejected with the photo rules message', async () => {
    fakeApi({})
    // Staff can pick any file by choosing "All files" in the file dialog.
    const user = userEvent.setup({ applyAccept: false })
    await openLocationStep(user)

    await addPhotos(user, [photo('field.gif', { type: 'image/gif' })])

    expect(screen.getByRole('alert')).toHaveTextContent(PHOTO_RULES)
    expect(screen.getByText('No venue photos added yet.')).toBeInTheDocument()
  })

  it('F29-10: a file over 8 MB is rejected with the photo rules message', async () => {
    fakeApi({})
    const user = userEvent.setup()
    await openLocationStep(user)

    await addPhotos(user, [photo('huge.jpg', { size: 8 * 1024 * 1024 + 1 })])

    expect(screen.getByRole('alert')).toHaveTextContent(PHOTO_RULES)
    expect(screen.getByText('No venue photos added yet.')).toBeInTheDocument()
  })

  it('F29-11: creating with photos while uploads are unavailable creates no game and shows an error', async () => {
    fakeApi({ ...photosUpload(), [READINESS]: storageUnavailableError() })
    fakeStorage()
    const user = userEvent.setup()
    await openLocationStep(user)

    await addPhotos(user, [photo('field.jpg')])
    await createGame(user)

    expect(await screen.findByRole('alert')).toHaveTextContent(
      'Image storage configuration is unavailable.',
    )
    expect(requestsTo(CREATE)).toHaveLength(0)
    expect(screen.queryByRole('heading', { name: 'Official Games' })).not.toBeInTheDocument()
  })

  it('F29-12: after a photo upload fails, the page says the game was created, reports the photo failure, and opens the game from its link', async () => {
    fakeApi({ ...photosUpload(), [COMPLETE]: invalidImageError() })
    fakeStorage()
    const user = userEvent.setup()
    await openLocationStep(user)

    await addPhotos(user, [photo('field.jpg')])
    await createGame(user)

    const notice = await screen.findByText(/The official game was created/)
    expect(notice).toHaveTextContent(
      'The official game was created, but a venue photo could not be uploaded. Uploaded image content is invalid.',
    )
    expect(screen.queryByRole('button', { name: /Create Official Game/ })).not.toBeInTheDocument()
    await user.click(screen.getByRole('link', { name: 'Open game' }))
    expect(await screen.findByRole('heading', {
      name: `Official Game Manage /admin/official-games/${id(1)}`,
    })).toBeInTheDocument()
  })

  it('F29-20: selecting a saved venue that has photos shows its photos', async () => {
    const saved = savedPhotosAt([[0, true], [1, false]])
    fakeApi({ [SEARCH]: { venues: [SAVED_VENUE] }, [VENUE_PHOTOS]: saved })
    const user = userEvent.setup()
    await openLocationStepWithoutVenue(user)

    await selectSavedVenue(user)

    const shown = await screen.findByRole('group', { name: 'Saved venue photos' })
    expect(within(shown).getAllByRole('figure').map((photo) => [
      within(photo).getByRole('presentation').getAttribute('src'), photo.textContent,
    ])).toEqual([[saved[0].image_url, 'Primary'], [saved[1].image_url, 'Photo 2']])
    expect(screen.getByText('2/3 photos')).toBeInTheDocument()
    expect(requestsTo(VENUE_PHOTOS).map(({ path }) => path))
      .toEqual([`/admin/venues/${SAVED_VENUE.id}/images`])
  })

  it('F29-20: only as many photos as keep a saved venue at three can be added', async () => {
    fakeApi({ [SEARCH]: { venues: [SAVED_VENUE] }, [VENUE_PHOTOS]: savedPhotosAt([[0, true], [1, false]]) })
    const user = userEvent.setup()
    await openLocationStepWithoutVenue(user)
    await selectSavedVenue(user)
    await screen.findByRole('group', { name: 'Saved venue photos' })

    await addPhotos(user, [photo('stands.jpg'), photo('lot.jpg')])

    expect(screen.getByRole('alert')).toHaveTextContent(PHOTO_RULES)
    const added = screen.getByRole('group', { name: 'Selected venue photos' })
    expect(within(added).getAllByRole('figure').map((figure) => figure.textContent)).toEqual(['Photo 3'])
    expect(screen.getByRole('button', { name: 'Add photos' })).toBeDisabled()
  })

  it('F29-20: photos added for a saved venue are uploaded into its free places, and it keeps its primary photo', async () => {
    const tickets = []
    fakeApi({
      [SEARCH]: { venues: [SAVED_VENUE] },
      [VENUE_PHOTOS]: savedPhotosAt([[0, true], [2, false]]),
      [READINESS]: { ready: true },
      [CREATE]: ({ body }) => createdGame(body, { venue: SAVED_VENUE }),
      [UPLOAD_URL]: ({ path, body }) => {
        const ticket = uploadTicket(body, { venueId: path.split('/')[3], imageId: id(500) })
        tickets.push(ticket)
        return ticket
      },
      [COMPLETE]: () => completedImage(tickets[0]),
    })
    fakeStorage()
    const user = userEvent.setup()
    await openLocationStepWithoutVenue(user)
    await selectSavedVenue(user)
    await screen.findByRole('group', { name: 'Saved venue photos' })
    const added = photo('stands.jpg')

    await addPhotos(user, [added])
    await createGame(user)

    await screen.findByRole('heading', { name: 'Official Games' })
    expect(requestsTo(UPLOAD_URL).map(({ path, body }) => [path, body])).toEqual([[
      `/admin/venues/${SAVED_VENUE.id}/images/upload-url`,
      {
        file_name: 'stands.jpg',
        content_type: 'image/jpeg',
        size_bytes: added.size,
        image_role: 'gallery',
        is_primary: false,
        sort_order: 1,
      },
    ]])
  })

  it('F29-20: photos added before selecting a saved venue with fewer free places are reported on continuing', async () => {
    fakeApi({ [SEARCH]: { venues: [SAVED_VENUE] }, [VENUE_PHOTOS]: savedPhotosAt([[0, true], [1, false]]) })
    const user = userEvent.setup()
    await openLocationStepWithoutVenue(user)
    await addPhotos(user, [photo('stands.jpg'), photo('lot.jpg')])
    await selectSavedVenue(user)
    await screen.findByRole('group', { name: 'Saved venue photos' })

    await user.click(nextButton())

    expect(screen.getByRole('alert')).toHaveTextContent('This venue has room for 1 more photo. Remove 1.')
    expect(screen.getByRole('heading', { name: 'Where will you play?' })).toBeInTheDocument()
  })

  it("F29, Section 3.2: when a selected venue's photos cannot be loaded, the page says so and offers no photos to add", async () => {
    fakeApi({ [SEARCH]: { venues: [SAVED_VENUE] }, [VENUE_PHOTOS]: storageUnavailableError() })
    const user = userEvent.setup()
    await openLocationStepWithoutVenue(user)

    await selectSavedVenue(user)

    expect(await screen.findByRole('alert')).toHaveTextContent(
      "This venue's photos could not be loaded. Image storage configuration is unavailable.",
    )
    expect(screen.getByRole('button', { name: 'Add photos' })).toBeDisabled()
  })

  it("F29-20: a saved venue's unfinished upload is shown as unfinished and counts toward the three", async () => {
    const finished = savedVenueImage(SAVED_VENUE.id, { number: 0, sortOrder: 0, isPrimary: true })
    const unfinished = unfinishedVenueImage(SAVED_VENUE.id, { number: 1, sortOrder: 1, isPrimary: false })
    fakeApi({ [SEARCH]: { venues: [SAVED_VENUE] }, [VENUE_PHOTOS]: [finished, unfinished] })
    const user = userEvent.setup()
    await openLocationStepWithoutVenue(user)

    await selectSavedVenue(user)

    const shown = await screen.findByRole('group', { name: 'Saved venue photos' })
    expect(within(shown).getAllByRole('figure').map((figure) => figure.textContent))
      .toEqual(['Primary', 'Upload not finishedPhoto 2'])
    expect(screen.getByText('2/3 photos')).toBeInTheDocument()
  })

  it('F29-20: a photo with no place left is shown as having no room, never as the primary photo, and the count stays at three', async () => {
    // An earlier game's first upload never finished, so the venue has no
    // primary photo, and all three places are held.
    fakeApi({
      [SEARCH]: { venues: [SAVED_VENUE] },
      [VENUE_PHOTOS]: [
        unfinishedVenueImage(SAVED_VENUE.id, { number: 0, sortOrder: 0, isPrimary: true }),
        savedVenueImage(SAVED_VENUE.id, { number: 1, sortOrder: 1, isPrimary: false }),
        savedVenueImage(SAVED_VENUE.id, { number: 2, sortOrder: 2, isPrimary: false }),
      ],
    })
    const user = userEvent.setup()
    await openLocationStepWithoutVenue(user)
    await addPhotos(user, [photo('stands.jpg')])

    await selectSavedVenue(user)
    await screen.findByRole('group', { name: 'Saved venue photos' })

    const added = screen.getByRole('group', { name: 'Selected venue photos' })
    expect(within(added).getAllByRole('figure').map((figure) => figure.textContent)).toEqual(['No room'])
    expect(within(added).getByRole('button', { name: 'Remove photo with no room' })).toBeInTheDocument()
    expect(screen.getByText('3/3 photos')).toBeInTheDocument()
  })

  it('F29-21: when the entered venue matches a saved venue with photos, the photos take its free places and a photo with no place left is reported as not added', async () => {
    const tickets = []
    // The backend reuses a saved venue only when the entered name and full
    // address match it.
    const matched = { ...SAVED_VENUE, address_line_1: '1501 W Randolph St' }
    fakeApi({
      [READINESS]: { ready: true },
      [CREATE]: ({ body }) => createdGame(body, { venue: matched }),
      [VENUE_PHOTOS]: savedPhotosAt([[0, true], [1, false]]),
      [UPLOAD_URL]: ({ path, body }) => {
        const ticket = uploadTicket(body, { venueId: path.split('/')[3], imageId: id(500) })
        tickets.push(ticket)
        return ticket
      },
      [COMPLETE]: () => completedImage(tickets[0]),
    })
    fakeStorage()
    const user = userEvent.setup()
    await openLocationStep(user)
    const fits = photo('stands.jpg')

    await addPhotos(user, [fits, photo('lot.jpg')])
    await createGame(user)

    const notice = await screen.findByText(/The official game was created/)
    expect(notice).toHaveTextContent(
      'The official game was created, but a venue photo could not be uploaded. The venue already has 3 photos, so 1 photo was not added.',
    )
    expect(requestsTo(VENUE_PHOTOS).map(({ path }) => path))
      .toEqual([`/admin/venues/${matched.id}/images`])
    expect(requestsTo(UPLOAD_URL).map(({ path, body }) => [path, body])).toEqual([[
      `/admin/venues/${matched.id}/images/upload-url`,
      {
        file_name: 'stands.jpg',
        content_type: 'image/jpeg',
        size_bytes: fits.size,
        image_role: 'gallery',
        is_primary: false,
        sort_order: 2,
      },
    ]])
    expect(screen.getByRole('link', { name: 'Open game' }))
      .toHaveAttribute('href', `/admin/official-games/${id(1)}`)
  })
})
