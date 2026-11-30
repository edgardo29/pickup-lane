import { act, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import {
  adminOption, deferred, fakeApi, id, logItem, logPage, renderLog, requests, rows,
  signIn,
} from './adminActionLogTestKit.jsx'

vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
  ...(await importOriginal()), apiRequest: vi.fn(),
}))
vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))

beforeEach(() => signIn())

const LOG = 'GET /admin/actions/log'
const ADMINS = 'GET /admin/actions/admins'

function rowTexts() {
  return rows().map((row) => row.textContent)
}

// All admins' actions, or only the chosen admin's.
function logByAdmin(url) {
  return url.searchParams.get('admin_user_id') === id(50)
    ? logPage([logItem(2, { admin_label: 'Jordan Reyes' })])
    : logPage([logItem(1), logItem(2, { admin_label: 'Jordan Reyes' })])
}

async function chooseAdmin(user, text = 'Jordan Reyes') {
  await user.type(screen.getByLabelText('Admin'), 'Jor')
  await user.click(await screen.findByRole('button', { name: new RegExp(`^${text}`) }))
}

describe('Admin Action Log filters', () => {
  it("F27-3: selecting a searched admin shows only that admin's actions, restarting from the first batch", async () => {
    const user = userEvent.setup()
    fakeApi({ [LOG]: logByAdmin, [ADMINS]: { admins: [adminOption(50)] } })
    renderLog()
    await waitFor(() => expect(rows()).toHaveLength(2))

    await chooseAdmin(user)

    await waitFor(() => expect(rows()).toHaveLength(1))
    expect(rowTexts()).toEqual([expect.stringContaining('Field 2')])
    expect(requests(LOG).at(-1)).toEqual({ admin_user_id: id(50) })
  })

  it('F27-4: clearing the selected admin shows actions from all admins again', async () => {
    const user = userEvent.setup()
    fakeApi({ [LOG]: logByAdmin, [ADMINS]: { admins: [adminOption(50)] } })
    renderLog()
    await waitFor(() => expect(rows()).toHaveLength(2))
    await chooseAdmin(user)
    await waitFor(() => expect(rows()).toHaveLength(1))

    await user.click(screen.getByRole('button', { name: 'Clear selected admin' }))

    await waitFor(() => expect(rows()).toHaveLength(2))
    expect(requests(LOG).at(-1)).toEqual({})
    expect(screen.getByLabelText('Admin')).toHaveValue('')
  })

  it('F27-5: choosing an action type reloads the list for that action type from the first batch', async () => {
    const user = userEvent.setup()
    fakeApi({
      [LOG]: (url) => (url.searchParams.get('action_type') === 'publish_platform_notice'
        ? logPage([logItem(3, { action_label: 'Platform notice published' })])
        : logPage([logItem(1), logItem(2)], { next_cursor: 'next-batch', has_more: true })),
    })
    renderLog()
    await waitFor(() => expect(rows()).toHaveLength(2))

    await user.selectOptions(
      screen.getByRole('combobox', { name: 'Action type' }),
      'Platform notice published',
    )

    await waitFor(() => expect(rows()).toHaveLength(1))
    expect(rowTexts()).toEqual([expect.stringContaining('Platform notice published')])
    expect(requests(LOG).at(-1)).toEqual({ action_type: 'publish_platform_notice' })
  })

  it('F27-10: fewer than three characters run no admin search', async () => {
    vi.useFakeTimers({ shouldAdvanceTime: true })
    const user = userEvent.setup({ advanceTimers: vi.advanceTimersByTime })
    fakeApi({ [ADMINS]: { admins: [adminOption(50)] } })
    renderLog()

    await user.type(screen.getByLabelText('Admin'), 'Jo')
    await act(async () => {
      vi.advanceTimersByTime(1000)
    })

    expect(requests(ADMINS)).toEqual([])
    expect(screen.queryByRole('button', { name: /^Jordan Reyes/ })).not.toBeInTheDocument()
  })

  it('F27-11: "No matching admins found" appears and the filter is unchanged', async () => {
    const user = userEvent.setup()
    fakeApi({ [LOG]: logPage([logItem(1), logItem(2)]), [ADMINS]: { admins: [] } })
    renderLog()
    await waitFor(() => expect(rows()).toHaveLength(2))

    await user.type(screen.getByLabelText('Admin'), 'Quincy')

    expect(await screen.findByText('No matching admins found.')).toBeInTheDocument()
    expect(requests(ADMINS)).toEqual([{ query: 'Quincy' }])
    expect(requests(LOG)).toEqual([{}])
    expect(rows()).toHaveLength(2)
  })

  it('F27-15: a late response for the earlier filter does not change the list', async () => {
    const user = userEvent.setup()
    const lateCancelled = deferred()
    fakeApi({
      [LOG]: (url) => {
        const actionType = url.searchParams.get('action_type')
        if (actionType === 'cancel_game') return lateCancelled.promise
        if (actionType === 'publish_platform_notice') {
          return logPage([logItem(3, { action_label: 'Platform notice published' })])
        }
        return logPage([logItem(1)])
      },
    })
    renderLog()
    await waitFor(() => expect(rows()).toHaveLength(1))
    const actionType = screen.getByRole('combobox', { name: 'Action type' })

    await user.selectOptions(actionType, 'Official game cancelled')
    await user.selectOptions(actionType, 'Platform notice published')
    await waitFor(() => expect(rowTexts()).toEqual([expect.stringContaining('Platform notice published')]))
    await act(async () => {
      lateCancelled.resolve(logPage([logItem(9, { target_label: 'Late answer' })]))
    })

    expect(rowTexts()).toEqual([expect.stringContaining('Platform notice published')])
    expect(screen.queryByText(/Late answer/)).not.toBeInTheDocument()
  })

  it('F27-18: an admin option without an email shows no raw identifier', async () => {
    const user = userEvent.setup()
    fakeApi({ [ADMINS]: { admins: [adminOption(50, { email: null })] } })
    renderLog()

    await user.type(screen.getByLabelText('Admin'), 'Jor')
    const option = await screen.findByRole('button', { name: /^Jordan Reyes/ })
    expect(option).toHaveTextContent(/^Jordan Reyes$/)
    await user.click(option)

    expect(screen.getByRole('button', { name: 'Clear selected admin' })).toBeInTheDocument()
    expect(screen.getByText('Jordan Reyes')).toBeInTheDocument()
    expect(document.body).not.toHaveTextContent(id(50))
  })

  it('F27-18: an administrator whose name is its email shows the email once', async () => {
    const user = userEvent.setup()
    fakeApi({
      [ADMINS]: { admins: [adminOption(50, { label: 'ops@example.test', email: 'ops@example.test' })] },
    })
    renderLog()

    await user.type(screen.getByLabelText('Admin'), 'ops')
    const option = await screen.findByRole('button', { name: /^ops@example\.test/ })
    expect(option).toHaveTextContent(/^ops@example\.test$/)
    await user.click(option)

    expect(screen.getByRole('button', { name: 'Clear selected admin' })).toBeInTheDocument()
    expect(screen.getAllByText(/ops@example\.test/)).toHaveLength(1)
  })

  it('F27-19: a former administrator is labeled as former in the search and once selected', async () => {
    const user = userEvent.setup()
    fakeApi({
      [ADMINS]: { admins: [adminOption(50, { label: 'Riley Moss', email: 'riley@example.test', is_former: true })] },
    })
    renderLog()

    await user.type(screen.getByLabelText('Admin'), 'Ril')
    const option = await screen.findByRole('button', { name: /^Riley Moss/ })
    expect(option).toHaveTextContent('riley@example.test · Former admin')
    await user.click(option)

    expect(screen.getByRole('button', { name: 'Clear selected admin' })).toBeInTheDocument()
    expect(screen.getByText('Riley Moss')).toBeInTheDocument()
    expect(screen.getByText('riley@example.test · Former admin')).toBeInTheDocument()
  })
})
