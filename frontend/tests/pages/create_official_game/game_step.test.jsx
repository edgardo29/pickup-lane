import { screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { fakeApi, fillGameStep, nextButton, renderPage, signIn } from './createOfficialGameTestKit.jsx'

vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
  ...(await importOriginal()), apiRequest: vi.fn(),
}))
vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))

const deviceTimeZone = process.env.TZ

beforeEach(() => {
  signIn()
  fakeApi({})
})

afterEach(() => {
  process.env.TZ = deviceTimeZone
})

// Pin the clock to `instant`, leaving timers real so typing still works.
function setNow(instant) {
  vi.useFakeTimers({ toFake: ['Date'] })
  vi.setSystemTime(new Date(instant))
}

function expectStillOnGameStep() {
  expect(screen.getByRole('heading', { name: "Let's start with the game" })).toBeInTheDocument()
  expect(screen.queryByRole('heading', { name: 'Where will you play?' })).not.toBeInTheDocument()
}

describe('Create Official Game game step', () => {
  it('F29-7: continuing with required fields missing names them and does not advance', async () => {
    const user = userEvent.setup()
    renderPage()

    await user.click(nextButton())

    expect(screen.getByRole('alert')).toHaveTextContent(
      'Add format, player group, skill level, indoor/outdoor, and total spots.',
    )
    expectStillOnGameStep()
  })

  it('F29-8: a past start is reported and the step does not advance', async () => {
    // 3:00 PM in Chicago on June 15, 2030.
    setNow('2030-06-15T20:00:00Z')
    const user = userEvent.setup()
    renderPage()

    await fillGameStep(user, { date: '2030-06-15', startTime: '13:00', endTime: '14:00' })
    await user.click(nextButton())

    expect(screen.getByRole('alert')).toHaveTextContent('Start time must be in the future.')
    expectStillOnGameStep()
  })

  it('F29-8: an end before the start is reported and the step does not advance', async () => {
    const user = userEvent.setup()
    renderPage()

    await fillGameStep(user, { startTime: '20:00', endTime: '19:00' })
    await user.click(nextButton())

    expect(screen.getByRole('alert')).toHaveTextContent('End time must be after the start time.')
    expectStillOnGameStep()
  })

  it('F29-9: the form never offers fewer total spots than the format needs, and raises the spots when a larger format is chosen', async () => {
    const user = userEvent.setup()
    renderPage()
    const totalSpots = screen.getByRole('combobox', { name: 'Total spots' })
    const offered = () => within(totalSpots).getAllByRole('option')
      .map((option) => option.value).filter(Boolean).map(Number)

    await user.selectOptions(screen.getByRole('combobox', { name: 'Format' }), '6v6')
    expect(Math.min(...offered())).toBe(12)
    await user.selectOptions(totalSpots, '12')

    await user.selectOptions(screen.getByRole('combobox', { name: 'Format' }), '8v8')

    expect(Math.min(...offered())).toBe(16)
    expect(totalSpots).toHaveValue('16')
  })

  it('F29-9: the price cannot be made negative', async () => {
    const user = userEvent.setup()
    renderPage()
    const price = screen.getByRole('textbox', { name: 'Price per player' })

    await user.clear(price)
    await user.type(price, '-12')

    expect(price).toHaveValue('12')
  })

  it("F29-13: a time that does not exist in the game's timezone is rejected before submission", async () => {
    // Chicago skips 2:00-2:59 AM on March 10, 2030.
    setNow('2030-03-01T18:00:00Z')
    const user = userEvent.setup()
    renderPage()

    await fillGameStep(user, { date: '2030-03-10', startTime: '02:30', endTime: '04:00' })
    await user.click(nextButton())

    expect(screen.getByRole('alert')).toHaveTextContent(
      'This local time does not exist in the selected timezone.',
    )
    expectStillOnGameStep()
  })

  it.each([
    ['30 days ahead can continue', '2030-07-15', true],
    ['31 days ahead is reported and does not advance', '2030-07-16', false],
  ])("F29-15: a start %s in the game's calendar", async (_, date, advances) => {
    // Noon on June 15, 2030 in Chicago.
    setNow('2030-06-15T17:00:00Z')
    const user = userEvent.setup()
    renderPage()

    await fillGameStep(user, { date })
    await user.click(nextButton())

    if (advances) {
      expect(screen.getByRole('heading', { name: 'Where will you play?' })).toBeInTheDocument()
    } else {
      expect(screen.getByRole('alert')).toHaveTextContent(
        'Choose a date no more than 30 days ahead.',
      )
      expectStillOnGameStep()
    }
  })

  it("F29, Section 4.2: on a device in another timezone, the date picker's today and 30-day limit follow the game's calendar", async () => {
    // 11:30 PM on June 15 in Chicago, already 1:30 PM on June 16 in Tokyo.
    process.env.TZ = 'Asia/Tokyo'
    setNow('2030-06-16T04:30:00Z')
    renderPage()

    const date = screen.getByLabelText('Date')

    expect(date).toHaveAttribute('min', '2030-06-15')
    expect(date).toHaveAttribute('max', '2030-07-15')
  })
})

