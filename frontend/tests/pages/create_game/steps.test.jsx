import { fireEvent, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import {
  fakePageApi, fillGameStep, fillLocationStep, PUBLISH, reachReview, renderCreateGame,
  requestCount, signIn,
} from './createGameTestKit.jsx'

vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
  ...(await importOriginal()),
  apiRequest: vi.fn(),
}))
vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))
vi.mock('../../../src/components/app/AppNav.jsx', () => ({ default: () => null }))
vi.mock('../../../src/components/BrowseAppNav.jsx', () => ({ default: () => null }))
vi.mock('../../../src/lib/stripe.js', () => ({ stripePromise: Promise.resolve(null) }))

beforeEach(() => {
  signIn()
  fakePageApi()
})

afterEach(() => {
  vi.useRealTimers()
})

describe('Create Game steps and review', () => {
  it('F14-1: the four-step form loads with its steps and a live preview', async () => {
    renderCreateGame()

    const steps = await screen.findByRole('list', { name: 'Create game progress' })
    expect(within(steps).getAllByRole('listitem').map((item) => item.textContent)).toEqual([
      expect.stringContaining('Game'),
      expect.stringContaining('Location'),
      expect.stringContaining('Notes'),
      expect.stringContaining('Review'),
    ])
    expect(screen.getByRole('heading', { name: "Let's start with the game" })).toBeInTheDocument()
    expect(screen.getByRole('complementary', { name: 'Game preview' })).toHaveTextContent('Live preview')
  })

  it('F14-17: the form has no title field, and the preview is headed by the venue name', async () => {
    const user = userEvent.setup()
    renderCreateGame()
    await fillGameStep(user)

    await user.type(await screen.findByRole('textbox', { name: 'Venue name' }), 'Harrison Park')

    expect(screen.queryByRole('textbox', { name: /title/i })).not.toBeInTheDocument()
    const preview = screen.getByRole('complementary', { name: 'Game preview' })
    // The preview's heading comes first, before the venue in its Location list.
    expect(preview).toHaveTextContent(/^Live preview\s*Harrison Park/)
  })

  it('F14-2: review of a free game shows the setup, venue, notes and rules, a Free price, and no required payment method', async () => {
    const user = userEvent.setup()
    renderCreateGame()
    await fillGameStep(user)
    await fillLocationStep(user)
    await user.type(screen.getByRole('textbox', { name: /^Game notes \(optional\)/ }), 'Meet at the north field.')
    await user.type(screen.getByRole('textbox', { name: /^Host rules \(optional\)/ }), 'Bring two shirts.')
    await user.click(screen.getByRole('button', { name: /^Next: Review/ }))

    await screen.findByRole('heading', { name: 'Review your game' })
    const panel = screen.getByRole('region', { name: 'Game review' })
    expect(panel).toHaveTextContent('7v7')
    expect(panel).toHaveTextContent('Coed')
    expect(panel).toHaveTextContent('Intermediate')
    expect(panel).toHaveTextContent('Outdoor')
    expect(panel).toHaveTextContent('14 players')
    expect(panel).toHaveTextContent('Harrison Park')
    expect(panel).toHaveTextContent('1824 S Wood St · Chicago, IL 60608')
    expect(panel).toHaveTextContent('Meet at the north field.')
    expect(panel).toHaveTextContent('Bring two shirts.')
    expect(panel).toHaveTextContent('$0.00')
    expect(panel).toHaveTextContent('No player payment needed.')
  })

  it('F14-3: review of a paid game shows the player price and up to two host payment methods', async () => {
    const user = userEvent.setup()
    renderCreateGame()
    await fillGameStep(user, { price: 8 })
    await fillLocationStep(user)
    await user.type(screen.getByRole('textbox', { name: 'Venmo details' }), '@harrison-host')
    await user.click(screen.getByRole('button', { name: 'Add payment method' }))
    await user.type(screen.getByRole('textbox', { name: 'Zelle details' }), 'host@example.test')
    await user.click(screen.getByRole('button', { name: /^Next: Review/ }))

    await screen.findByRole('heading', { name: 'Review your game' })
    const panel = screen.getByRole('region', { name: 'Game review' })
    expect(panel).toHaveTextContent('$8.00')
    expect(panel).toHaveTextContent('Venmo: @harrison-host')
    expect(panel).toHaveTextContent('Zelle: host@example.test')
  })

  it('F14-3: publishing a paid game without a complete host payment method returns to the notes step with an error', async () => {
    const user = userEvent.setup()
    renderCreateGame()
    await fillGameStep(user, { price: 8 })
    await fillLocationStep(user)

    await user.click(screen.getByRole('button', { name: /^Next: Review/ }))

    expect(screen.getByRole('alert')).toHaveTextContent('Add payment method details before continuing.')
    expect(screen.getByRole('heading', { name: 'Notes and Payment' })).toBeInTheDocument()
    expect(requestCount(PUBLISH)).toBe(0)
  })

  it('F14-3: a third host payment method cannot be added', async () => {
    const user = userEvent.setup()
    renderCreateGame()
    await fillGameStep(user, { price: 8 })
    await fillLocationStep(user)
    await user.type(screen.getByRole('textbox', { name: 'Venmo details' }), '@harrison-host')

    await user.click(screen.getByRole('button', { name: 'Add payment method' }))

    expect(screen.getAllByRole('combobox', { name: /^Payment method \d$/ })).toHaveLength(2)
    expect(screen.getByRole('button', { name: 'Add payment method' })).toBeDisabled()
  })

  it('F14-5: values stay available while moving back through the steps', async () => {
    const user = userEvent.setup()
    renderCreateGame()
    await reachReview(user)

    await user.click(screen.getByRole('button', { name: 'Back' }))
    await user.click(screen.getByRole('button', { name: 'Back' }))
    expect(screen.getByRole('textbox', { name: 'Venue name' })).toHaveValue('Harrison Park')
    await user.click(screen.getByRole('button', { name: 'Back' }))

    expect(screen.getByRole('combobox', { name: 'Format' })).toHaveValue('7v7')
    expect(screen.getByRole('combobox', { name: 'Skill level' })).toHaveValue('intermediate')
  })

  it('F14-7: missing game setup fields keep the host on the game step with an error', async () => {
    const user = userEvent.setup()
    renderCreateGame()

    await user.click(await screen.findByRole('button', { name: /^Next: Location/ }))

    expect(screen.getByRole('alert')).toHaveTextContent(
      'Add format, player group, skill level, indoor/outdoor, and total spots.',
    )
    expect(screen.getByRole('heading', { name: "Let's start with the game" })).toBeInTheDocument()
  })

  it('F14-7: an end time at or before the start time keeps the host on the game step with an error', async () => {
    const user = userEvent.setup()
    renderCreateGame()
    await user.selectOptions(await screen.findByRole('combobox', { name: 'End time' }), '18:00')

    await fillGameStep(user)

    expect(screen.getByRole('alert')).toHaveTextContent('End time must be after the start time.')
    expect(screen.getByRole('heading', { name: "Let's start with the game" })).toBeInTheDocument()
  })

  it('F14-7: missing location fields keep the host on the location step with an error', async () => {
    const user = userEvent.setup()
    renderCreateGame()
    await fillGameStep(user)

    await user.click(await screen.findByRole('button', { name: /^Next: Notes/ }))

    expect(screen.getByRole('alert')).toHaveTextContent(
      'Add venue name, street address, city, state, and ZIP code.',
    )
    expect(screen.getByRole('heading', { name: 'Where will you play?' })).toBeInTheDocument()
  })

  it('F14-13: the date picker allows a date 21 days ahead in the game calendar and not 22', async () => {
    vi.useFakeTimers({ toFake: ['Date'] })
    // Noon on June 15, 2030 in Chicago.
    vi.setSystemTime(new Date('2030-06-15T17:00:00Z'))
    const user = userEvent.setup()
    renderCreateGame()
    const date = await screen.findByLabelText('Date')

    expect(date).toHaveAttribute('max', '2030-07-06')
    fireEvent.change(date, { target: { value: '2030-07-07' } })
    await fillGameStep(user)

    expect(screen.getByRole('alert')).toHaveTextContent('Choose a date no more than 21 days ahead.')
  })
})
