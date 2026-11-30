import { screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import {
  CREATED_AT, UNEXPECTED, apiError, fakeApi, logItem, logPage, renderLog, requests,
  rows, signIn,
} from './adminActionLogTestKit.jsx'

vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
  ...(await importOriginal()), apiRequest: vi.fn(),
}))
vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))

beforeEach(() => signIn())

const LOG = 'GET /admin/actions/log'

describe('Admin Action Log recent actions', () => {
  it('F27-1: recent admin actions load newest first without a row being selected', async () => {
    fakeApi({
      [LOG]: logPage([
        logItem(1, { created_at: '2026-06-15T17:00:00Z' }),
        logItem(2, { created_at: '2026-06-15T16:00:00Z' }),
        logItem(3, { created_at: '2026-06-15T15:00:00Z' }),
      ]),
    })

    renderLog()

    await waitFor(() => expect(rows()).toHaveLength(3))
    expect(rows().map((row) => row.textContent)).toEqual([
      expect.stringContaining('Field 1'),
      expect.stringContaining('Field 2'),
      expect.stringContaining('Field 3'),
    ])
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument()
  })

  it('F27-2: a row shows the readable action, admin, affected record, time, and its reason preview', async () => {
    fakeApi({
      [LOG]: logPage([
        logItem(1, {
          action_label: 'Official game cancelled',
          admin_label: 'Avery Staff',
          target_label: 'Sunday Pickup',
          reason_preview: 'Field closed for repairs.',
        }),
      ]),
    })
    const time = new Intl.DateTimeFormat(undefined, {
      month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit',
    }).format(new Date(CREATED_AT))

    renderLog()

    const [row] = await waitFor(() => {
      expect(rows()).toHaveLength(1)
      return rows()
    })
    expect(row).toHaveTextContent('Official game cancelled')
    expect(row).toHaveTextContent('Avery Staff - Sunday Pickup')
    expect(row).toHaveTextContent('Field closed for repairs.')
    expect(within(row).getByText(time)).toBeInTheDocument()
  })

  it('F27-2: a row without a reason shows no reason preview', async () => {
    fakeApi({ [LOG]: logPage([logItem(1, { reason_preview: null })]) })
    const time = new Intl.DateTimeFormat(undefined, {
      month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit',
    }).format(new Date(CREATED_AT))

    renderLog()

    const [row] = await waitFor(() => {
      expect(rows()).toHaveLength(1)
      return rows()
    })
    // The row holds only the action, admin and record, and time.
    expect(row.textContent).toBe(`Official game cancelledAvery Staff - Field 1${time}`)
  })

  it('F27-6: Load More appends the next actions in order', async () => {
    const user = userEvent.setup()
    fakeApi({
      [LOG]: (url) => (url.searchParams.get('cursor') === 'next-batch'
        ? logPage([logItem(3), logItem(4)])
        : logPage([logItem(1), logItem(2)], { next_cursor: 'next-batch', has_more: true })),
    })
    renderLog()
    await waitFor(() => expect(rows()).toHaveLength(2))

    await user.click(screen.getByRole('button', { name: 'Load More' }))

    await waitFor(() => expect(rows()).toHaveLength(4))
    expect(rows().map((row) => row.textContent)).toEqual(
      ['Field 1', 'Field 2', 'Field 3', 'Field 4'].map((text) => expect.stringContaining(text)),
    )
    expect(requests(LOG).at(-1)).toEqual({ cursor: 'next-batch' })
    expect(screen.queryByRole('button', { name: 'Load More' })).not.toBeInTheDocument()
  })

  it('F27-13: filters with no matching actions show "No admin actions found" and no Load More', async () => {
    fakeApi({ [LOG]: logPage([]) })

    renderLog()

    expect(await screen.findByText('No admin actions found')).toBeInTheDocument()
    expect(rows()).toHaveLength(0)
    expect(screen.queryByRole('button', { name: 'Load More' })).not.toBeInTheDocument()
  })

  it('F27-16: a failed list request shows an error and no actions', async () => {
    fakeApi({ [LOG]: apiError(UNEXPECTED, 500) })

    renderLog()

    expect(await screen.findByRole('alert')).toHaveTextContent(UNEXPECTED)
    expect(rows()).toHaveLength(0)
    expect(screen.queryByText('No admin actions found')).not.toBeInTheDocument()
  })

  it('F27 Section 4.4: the page offers no date filter, page-size choice, or total count', async () => {
    fakeApi({ [LOG]: logPage([logItem(1)]) })

    renderLog()

    await waitFor(() => expect(rows()).toHaveLength(1))
    expect(screen.getAllByRole('combobox'))
      .toEqual([screen.getByRole('combobox', { name: 'Action type' })])
    expect(screen.getAllByRole('textbox')).toEqual([screen.getByLabelText('Admin')])
    expect(screen.queryByLabelText(/date|from|to|page size/i)).not.toBeInTheDocument()
    expect(screen.queryByText(/total|page size|per page/i)).not.toBeInTheDocument()
  })
})
