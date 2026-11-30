import { screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import {
  actionDetail, apiError, fakeApi, id, logItem, logPage, renderLog, rows, signIn,
} from './adminActionLogTestKit.jsx'

vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
  ...(await importOriginal()), apiRequest: vi.fn(),
}))
vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))

beforeEach(() => signIn())

const LOG = 'GET /admin/actions/log'
const DETAIL = 'GET /admin/actions/{admin_action_id}'

function detailFor(details) {
  return (url) => details[url.pathname.split('/').at(-1)]
}

async function openRow(user, number) {
  await waitFor(() => expect(rows().length).toBeGreaterThan(0))
  const row = rows().find((button) => button.textContent.includes(`Field ${number}`))
  await user.click(row)
  return { row, dialog: await screen.findByRole('dialog') }
}

describe('Admin Action Log action detail', () => {
  it('F27-7: the read-only detail window shows only populated fields', async () => {
    const user = userEvent.setup()
    fakeApi({
      [LOG]: logPage([logItem(1)]),
      [DETAIL]: actionDetail(1, { admin_email: null, reason: null }),
    })
    renderLog()

    const { dialog } = await openRow(user, 1)

    expect(await within(dialog).findByText('Avery Staff')).toBeInTheDocument()
    expect(within(dialog).getByRole('heading', { level: 2 })).toHaveTextContent('Official game cancelled')
    expect(within(dialog).getByText('Admin')).toBeInTheDocument()
    expect(within(dialog).getByText('Created')).toBeInTheDocument()
    expect(within(dialog).queryByText('Admin email')).not.toBeInTheDocument()
    expect(within(dialog).queryByText('Reason')).not.toBeInTheDocument()
    expect(within(dialog).queryByText('None')).not.toBeInTheDocument()
    expect(within(dialog).getByText('Official game')).toBeInTheDocument()
    expect(within(dialog).getByText('Field 1')).toBeInTheDocument()
  })

  it('F27-7: the detail window offers Open admin page when the record has an admin page', async () => {
    const user = userEvent.setup()
    fakeApi({
      [LOG]: logPage([logItem(1)]),
      [DETAIL]: actionDetail(1, {
        primary_target: {
          target_type_label: 'Official game',
          label: 'Field 1',
          destination_path: `/admin/official-games/${id(70)}`,
        },
      }),
    })
    renderLog()
    const { dialog } = await openRow(user, 1)

    await user.click(await within(dialog).findByRole('link', { name: 'Open admin page' }))

    expect(await screen.findByRole('heading', { name: `Admin page /admin/official-games/${id(70)}` }))
      .toBeInTheDocument()
  })

  it('F27-7: the detail window offers no admin page link when the record has none', async () => {
    const user = userEvent.setup()
    // A venue photo staff removed: venue photos have no admin page.
    fakeApi({
      [LOG]: logPage([logItem(1, { action_label: 'Venue photo removed', target_label: 'Front entrance' })]),
      [DETAIL]: actionDetail(1, {
        action_type: 'remove_venue_image',
        action_label: 'Venue photo removed',
        primary_target: { target_type_label: 'Venue photo', label: 'Front entrance', destination_path: null },
      }),
    })
    renderLog()
    await waitFor(() => expect(rows()).toHaveLength(1))

    await user.click(rows()[0])

    const dialog = await screen.findByRole('dialog')
    expect(await within(dialog).findByText('Venue photo')).toBeInTheDocument()
    expect(within(dialog).getByText('Front entrance')).toBeInTheDocument()
    expect(within(dialog).queryByRole('link')).not.toBeInTheDocument()
  })

  it('F27-8: closing the detail window keeps the list at the same position, with focus back on the opened row', async () => {
    const user = userEvent.setup()
    fakeApi({
      [LOG]: logPage([logItem(1), logItem(2), logItem(3)]),
      [DETAIL]: actionDetail(2),
    })
    renderLog()
    const { row, dialog } = await openRow(user, 2)
    await within(dialog).findByText('Field 2')

    await user.click(within(dialog).getByRole('button', { name: 'Close action detail' }))

    expect(screen.queryByRole('dialog')).not.toBeInTheDocument()
    expect(rows().map((button) => button.textContent)).toEqual(
      ['Field 1', 'Field 2', 'Field 3'].map((text) => expect.stringContaining(text)),
    )
    expect(row).toHaveFocus()
  })

  it('F27-7: opening a row moves focus into the detail window', async () => {
    const user = userEvent.setup()
    fakeApi({ [LOG]: logPage([logItem(1)]), [DETAIL]: actionDetail(1) })
    renderLog()

    const { dialog } = await openRow(user, 1)

    expect(within(dialog).getByRole('button', { name: 'Close action detail' })).toHaveFocus()
  })

  it('F27-7: Tab keeps focus inside the detail window while it is open', async () => {
    const user = userEvent.setup()
    fakeApi({
      [LOG]: logPage([logItem(1), logItem(2)]),
      [DETAIL]: actionDetail(1, {
        primary_target: {
          target_type_label: 'Official game',
          label: 'Field 1',
          destination_path: `/admin/official-games/${id(70)}`,
        },
      }),
    })
    renderLog()
    const { dialog } = await openRow(user, 1)
    const close = within(dialog).getByRole('button', { name: 'Close action detail' })
    const link = await within(dialog).findByRole('link', { name: 'Open admin page' })

    await user.tab()
    expect(link).toHaveFocus()
    await user.tab()
    expect(close).toHaveFocus()
    await user.tab({ shift: true })
    expect(link).toHaveFocus()
  })

  it('F27-12: an action whose record was deleted still appears in the row and detail with its fallback label', async () => {
    const user = userEvent.setup()
    // A community game staff deleted: only its type and identifier remain.
    const fallback = `Game ${id(70)}`
    fakeApi({
      [LOG]: logPage([logItem(1, { action_label: 'Game deleted', target_label: fallback })]),
      [DETAIL]: actionDetail(1, {
        action_type: 'delete_game',
        action_label: 'Game deleted',
        primary_target: { target_type_label: 'Game', label: fallback, destination_path: null },
      }),
    })
    renderLog()
    await waitFor(() => expect(rows()).toHaveLength(1))
    expect(rows()[0]).toHaveTextContent(fallback)

    await user.click(rows()[0])

    const dialog = await screen.findByRole('dialog')
    expect(await within(dialog).findByText(fallback)).toBeInTheDocument()
    expect(within(dialog).queryByRole('link')).not.toBeInTheDocument()
  })

  it('F27-16: a failed detail request shows an error and no stale or partial detail', async () => {
    const user = userEvent.setup()
    fakeApi({
      [LOG]: logPage([logItem(1), logItem(2)]),
      [DETAIL]: detailFor({
        [id(1)]: actionDetail(1, { reason: 'First reason.' }),
        [id(2)]: apiError('Admin action not found.', 404),
      }),
    })
    renderLog()
    const first = await openRow(user, 1)
    await within(first.dialog).findByText('First reason.')
    await user.click(within(first.dialog).getByRole('button', { name: 'Close action detail' }))

    const { dialog } = await openRow(user, 2)

    expect(await within(dialog).findByRole('alert')).toHaveTextContent('Admin action not found.')
    expect(within(dialog).queryByText('Admin')).not.toBeInTheDocument()
    expect(within(dialog).queryByText('Created')).not.toBeInTheDocument()
    expect(within(dialog).queryByText('First reason.')).not.toBeInTheDocument()
    expect(within(dialog).queryByText('Field 1')).not.toBeInTheDocument()
  })

  it('F27 Section 4.5: the detail window offers no way to edit, delete, or add an entry', async () => {
    const user = userEvent.setup()
    fakeApi({
      [LOG]: logPage([logItem(1)]),
      [DETAIL]: actionDetail(1, { reason: 'Field closed.', admin_email: 'avery@example.test' }),
    })
    renderLog()

    const { dialog } = await openRow(user, 1)

    await within(dialog).findByText('Field closed.')
    expect(within(dialog).getAllByRole('button').map((button) => button.getAttribute('aria-label')))
      .toEqual(['Close action detail'])
    expect(within(dialog).getAllByRole('link').map((link) => link.textContent))
      .toEqual(['Open admin page'])
    expect(within(dialog).queryByRole('textbox')).not.toBeInTheDocument()
  })
})
