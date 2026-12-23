import { screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, expect, it, vi } from 'vitest'
import {
  DETAILS_GAME,
  DETAILS_ROSTER,
  LEAVE,
  detailsGame,
  fakeGameDetailsApi,
  hostGuestPlace,
  hostPlace,
  leftGame,
  leftPlaces,
  openGameDetails,
  requestsTo,
  signInAsHost,
} from './officialGameManageTestKit.jsx'

vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
  ...(await importOriginal()), apiRequest: vi.fn(),
}))
vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))
vi.mock('../../../src/pages/admin/shared/useAdminAccess.js', async (importOriginal) => ({
  ...(await importOriginal()), useAdminAccess: () => ({ hasAdminAccess: false }),
}))
vi.mock('../../../src/components/BrowseAppNav.jsx', () => ({ default: () => null }))

beforeEach(() => {
  signInAsHost()
})

const MONEY_BACK = 'How would you like your money back?'

async function openAttendance(user) {
  const router = await openGameDetails()
  await user.click(screen.getAllByRole('button', { name: 'Edit Attendance' })[0])
  return { router, dialog: screen.getByRole('dialog', { name: 'Edit attendance?' }) }
}

it('F30-19, F16-35: the official host sees Hosting with Edit Attendance, not the community host controls', async () => {
  fakeGameDetailsApi()

  await openGameDetails()

  expect(screen.queryAllByRole('link', { name: 'Edit Game' })).toHaveLength(0)
  expect(screen.queryAllByRole('button', { name: /^Manage Guests/ })).toHaveLength(0)
  expect(screen.queryAllByRole('button', { name: 'Cancel Game' })).toHaveLength(0)
  expect(screen.getAllByLabelText('Hosting status').length).toBeGreaterThan(0)
  expect(screen.getAllByRole('button', { name: 'Edit Attendance' })[0]).toBeEnabled()
})

it('F30-19, F16-35: the official host adds a guest through checkout like any player', async () => {
  const user = userEvent.setup()
  fakeGameDetailsApi()
  const { router, dialog } = await openAttendance(user)

  await user.click(within(dialog).getByRole('button', { name: 'Increase guests' }))
  await user.click(within(dialog).getByRole('button', { name: 'Continue to Checkout' }))

  expect(await screen.findByRole('heading', { name: 'Game Checkout' })).toBeInTheDocument()
  expect(router.state.location.search).toBe('?mode=add-guests&guest_count=1')
})

it('F30-19, F16-35: the official host with a paid guest leaving two days out chooses a refund or game credit', async () => {
  const user = userEvent.setup()
  let game = detailsGame({ places: 2, leavingReturnsMoney: true })
  let roster = [hostPlace(), hostGuestPlace()]
  fakeGameDetailsApi({
    [DETAILS_GAME]: () => game,
    [DETAILS_ROSTER]: () => roster,
    [LEAVE]: () => {
      game = detailsGame({ places: 0 })
      roster = leftPlaces(...roster)
      return leftGame({
        refundEligible: true,
        message: 'You left the game. $10.00 in game credit was added to your account.',
      })
    },
  })
  const { dialog } = await openAttendance(user)

  expect(within(dialog).getByRole('group', { name: MONEY_BACK })).toBeInTheDocument()
  await user.click(within(dialog).getByLabelText('Game credit'))
  await user.click(within(dialog).getByRole('button', { name: 'Leave Game' }))

  expect(requestsTo(LEAVE).map((request) => request.body)).toEqual([
    { relief_choice: 'game_credit' },
  ])
})

it('F30-58, F16-35: a solo host whose own spot staff credited leaves without a refund-or-credit choice', async () => {
  const user = userEvent.setup()
  let game = detailsGame({ leavingReturnsMoney: false })
  let roster = [hostPlace('registered_user')]
  fakeGameDetailsApi({
    [DETAILS_GAME]: () => game,
    [DETAILS_ROSTER]: () => roster,
    [LEAVE]: () => {
      game = detailsGame({ places: 0 })
      roster = leftPlaces(...roster)
      return leftGame({ refundEligible: false, message: 'You left the game.' })
    },
  })
  const { dialog } = await openAttendance(user)

  expect(within(dialog).queryByRole('group', { name: MONEY_BACK })).not.toBeInTheDocument()
  await user.click(within(dialog).getByRole('button', { name: 'Leave Game' }))

  expect(requestsTo(LEAVE).map((request) => request.body)).toEqual([{}])
  expect(await screen.findAllByText('You left the game.')).not.toHaveLength(0)
})
