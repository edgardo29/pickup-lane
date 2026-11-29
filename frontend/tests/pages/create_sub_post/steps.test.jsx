import { screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import {
  NOW, fakePageApi, fillGameStep, fillLocationStep, fillSubsStep, openCreatePanel, signIn,
} from './createSubPostTestKit.jsx'

vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
  ...(await importOriginal()),
  apiRequest: vi.fn(),
}))
vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))
vi.mock('../../../src/components/app/AppNav.jsx', () => ({ default: () => null }))

beforeEach(() => {
  vi.useFakeTimers({ toFake: ['Date'] })
  vi.setSystemTime(new Date(NOW))
  signIn()
  fakePageApi()
})

afterEach(() => {
  vi.useRealTimers()
})

describe('Create Sub Post steps and review', () => {
  it('F21-1: Create Post opens the five-step form and preview at the same URL', async () => {
    const user = userEvent.setup()

    const router = await openCreatePanel(user)

    const steps = screen.getByRole('list', { name: 'Create Sub Post progress' })
    expect(within(steps).getAllByRole('listitem').map((item) => item.textContent)).toEqual([
      expect.stringContaining('Game'),
      expect.stringContaining('Subs'),
      expect.stringContaining('Location'),
      expect.stringContaining('Notes'),
      expect.stringContaining('Review'),
    ])
    expect(screen.getByRole('complementary', { name: 'Sub post preview' })).toHaveTextContent('Live preview')
    expect(router.state.location.pathname).toBe('/need-a-sub')
  })

  it('F21-2: review shows the game, venue, each need with its count, the total, and the venue price and notes', async () => {
    const user = userEvent.setup()
    await openCreatePanel(user)
    await fillGameStep(user)
    await screen.findByRole('heading', { name: 'Who do you need?' })
    await user.selectOptions(screen.getByRole('combobox', { name: 'Player group' }), 'men')
    await user.selectOptions(screen.getByRole('combobox', { name: 'Spots' }), '2')
    await user.click(screen.getByRole('button', { name: 'Add sub requirement' }))
    await user.selectOptions(screen.getAllByRole('combobox', { name: 'Position' })[1], 'goalkeeper')
    await user.selectOptions(screen.getAllByRole('combobox', { name: 'Player group' })[1], 'women')
    await user.click(screen.getByRole('button', { name: /^Next: Location/ }))
    await fillLocationStep(user)
    await user.type(await screen.findByRole('textbox', { name: 'Price due at venue (optional)' }), '8')
    await user.type(screen.getByRole('textbox', { name: /^Notes \(optional\)/ }), 'Bring a dark shirt.')
    await user.click(screen.getByRole('button', { name: /^Next: Review/ }))

    const review = await screen.findByRole('region', { name: 'Sub post review' })
    expect(review).toHaveTextContent('7v7')
    expect(review).toHaveTextContent('Coed')
    expect(review).toHaveTextContent('Intermediate')
    expect(review).toHaveTextContent('Outdoor')
    expect(review).toHaveTextContent('Thu, Jun 18, 2026')
    expect(review).toHaveTextContent('7:00 PM - 9:00 PM')
    expect(review).toHaveTextContent('Harrison Park')
    expect(review).toHaveTextContent('1824 S Wood St · Chicago, IL, 60608')
    expect(review).toHaveTextContent(/Field Players\s*Men\s*2 subs/)
    expect(review).toHaveTextContent(/Goalkeepers\s*Women\s*1 sub/)
    expect(review).toHaveTextContent('Total needed3 subs')
    expect(review).toHaveTextContent('$8')
    expect(review).toHaveTextContent('Bring a dark shirt.')
  })

  it('F21-2: the Subs step shows the total subs needed as rows change', async () => {
    const user = userEvent.setup()
    await openCreatePanel(user)
    await fillGameStep(user)
    await screen.findByRole('heading', { name: 'Who do you need?' })
    expect(screen.getByText(/1 of 11 sub spot requested/)).toBeInTheDocument()

    await user.selectOptions(screen.getByRole('combobox', { name: 'Player group' }), 'men')
    await user.selectOptions(screen.getByRole('combobox', { name: 'Spots' }), '3')
    await user.click(screen.getByRole('button', { name: 'Add sub requirement' }))

    expect(screen.getByText(/4 of 11 sub spots requested/)).toHaveTextContent('7 remaining')
  })

  it('F21-2: Back moves through the steps and keeps the entered values', async () => {
    const user = userEvent.setup()
    await openCreatePanel(user)
    await fillGameStep(user)
    await fillSubsStep(user)
    await fillLocationStep(user)
    await screen.findByRole('heading', { name: 'Anything else subs should know?' })

    await user.click(screen.getByRole('button', { name: 'Back' }))
    expect(screen.getByRole('textbox', { name: 'Venue name' })).toHaveValue('Harrison Park')
    await user.click(screen.getByRole('button', { name: 'Back' }))
    expect(screen.getByRole('combobox', { name: 'Player group' })).toHaveValue('open')
    await user.click(screen.getByRole('button', { name: 'Back' }))

    expect(screen.getByRole('combobox', { name: 'Format' })).toHaveValue('7v7')
    expect(screen.getByRole('combobox', { name: 'Skill level' })).toHaveValue('intermediate')
  })
})
