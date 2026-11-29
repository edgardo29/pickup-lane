import { fireEvent, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import {
  NOW, fakePageApi, fillGameStep, fillSubsStep, openCreatePanel, signIn,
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

const GAME_STEP = "Let's start with the game"

function rowGroupOptions(index) {
  const select = screen.getAllByRole('combobox', { name: 'Player group' })[index]
  return within(select).getAllByRole('option')
}

describe('Create Sub Post validation', () => {
  it('F21-6: a start in the past keeps the owner on the Game step with an error', async () => {
    const user = userEvent.setup()
    await openCreatePanel(user)
    // 5:00 AM today; it is already noon in Chicago.
    fireEvent.change(screen.getByLabelText('Date'), { target: { value: '2026-06-15' } })
    await user.selectOptions(screen.getByRole('combobox', { name: 'Start time' }), '05:00')
    await user.selectOptions(screen.getByRole('combobox', { name: 'End time' }), '06:00')

    await fillGameStep(user)

    expect(screen.getByRole('alert')).toHaveTextContent('Choose a future date and time.')
    expect(screen.getByRole('heading', { name: GAME_STEP })).toBeInTheDocument()
  })

  it('F21-6: the date control explains the 14-day limit and allows the 14th day but not the 15th', async () => {
    const user = userEvent.setup()
    await openCreatePanel(user)
    const date = screen.getByLabelText('Date')
    expect(date).toHaveAccessibleDescription('Up to 14 days ahead')
    expect(date).toHaveAttribute('max', '2026-06-29')

    fireEvent.change(date, { target: { value: '2026-06-30' } })
    await fillGameStep(user)
    expect(screen.getByRole('alert')).toHaveTextContent('Choose a date no more than 14 days ahead.')
    expect(screen.getByRole('heading', { name: GAME_STEP })).toBeInTheDocument()
    fireEvent.change(screen.getByLabelText('Date'), { target: { value: '2026-06-29' } })
    await user.click(screen.getByRole('button', { name: /^Next: Subs/ }))

    expect(await screen.findByRole('heading', { name: 'Who do you need?' })).toBeInTheDocument()
  })

  it('F21-6: an end at or before the start keeps the owner on the Game step with an error', async () => {
    const user = userEvent.setup()
    await openCreatePanel(user)
    await user.selectOptions(screen.getByRole('combobox', { name: 'End time' }), '18:00')

    await fillGameStep(user)

    expect(screen.getByRole('alert')).toHaveTextContent('End time must be after start time.')
    expect(screen.getByRole('heading', { name: GAME_STEP })).toBeInTheDocument()
  })

  it('F21-6: missing location fields keep the owner on the Location step with an error', async () => {
    const user = userEvent.setup()
    await openCreatePanel(user)
    await fillGameStep(user)
    await fillSubsStep(user)
    await screen.findByRole('heading', { name: 'Where is the game?' })

    await user.click(screen.getByRole('button', { name: /^Next: Notes/ }))

    expect(screen.getByRole('alert')).toHaveTextContent(
      'Add venue name, street address, city, state, and ZIP code.',
    )
    expect(screen.getByRole('heading', { name: 'Where is the game?' })).toBeInTheDocument()
  })

  it('F21-7: no further row can be added at 11 subs or when no position and group pair is left', async () => {
    const user = userEvent.setup()
    await openCreatePanel(user)
    await fillGameStep(user)
    await screen.findByRole('heading', { name: 'Who do you need?' })
    const addRow = screen.getByRole('button', { name: 'Add sub requirement' })

    await user.selectOptions(screen.getByRole('combobox', { name: 'Player group' }), 'men')
    await user.selectOptions(screen.getByRole('combobox', { name: 'Spots' }), '11')
    expect(addRow).toBeDisabled()
    await user.selectOptions(screen.getByRole('combobox', { name: 'Spots' }), '1')
    for (const [index, label, group] of [[1, 'field_player', 'women'], [2, 'goalkeeper', 'men'], [3, 'goalkeeper', 'women']]) {
      await user.click(addRow)
      await user.selectOptions(screen.getAllByRole('combobox', { name: 'Position' })[index], label)
      await user.selectOptions(screen.getAllByRole('combobox', { name: 'Player group' })[index], group)
    }

    expect(addRow).toBeDisabled()
  })

  it('F21-7: Any cannot be chosen for a position that already has a Men row', async () => {
    const user = userEvent.setup()
    await openCreatePanel(user)
    await fillGameStep(user)
    await screen.findByRole('heading', { name: 'Who do you need?' })
    await user.selectOptions(screen.getByRole('combobox', { name: 'Player group' }), 'men')

    await user.click(screen.getByRole('button', { name: 'Add sub requirement' }))

    expect(screen.getAllByRole('combobox', { name: 'Position' })[1]).toHaveValue('field_player')
    expect(rowGroupOptions(1).find((option) => option.textContent === 'Any Player')).toBeDisabled()
  })

  it('F21-8: a sub group that does not fit the game player group cannot be chosen', async () => {
    const user = userEvent.setup()
    await openCreatePanel(user)

    await fillGameStep(user, { group: 'men' })
    await screen.findByRole('heading', { name: 'Who do you need?' })

    expect(rowGroupOptions(0).map((option) => option.textContent)).toEqual(['Select', 'Men'])
  })
})
