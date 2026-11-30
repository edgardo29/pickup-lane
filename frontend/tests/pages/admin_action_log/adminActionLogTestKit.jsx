// Helpers for Admin Action Log tests: fake API answers and the page in a router.
//
// Each test file must also mock the API client and sign-in:
//   vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
//     ...(await importOriginal()), apiRequest: vi.fn(),
//   }))
//   vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))

import { render, screen, within } from '@testing-library/react'
import { createMemoryRouter, RouterProvider, useLocation } from 'react-router-dom'
import { afterEach, vi } from 'vitest'
import { ApiRequestError, apiRequest } from '../../../src/lib/apiClient.js'
import { useAuth } from '../../../src/hooks/useAuth.js'
import AdminAuditLogPage from '../../../src/pages/admin/audit/AdminAuditLogPage.jsx'
import { checkBackendAnswer } from '../../backendFields.js'
import backendFields from './backend_fields.json'

function endpointFor(path, method = 'GET') {
  const { pathname } = new URL(path, 'http://test.local')
  if (pathname === '/admin/actions/log' || pathname === '/admin/actions/admins') {
    return `${method} ${pathname}`
  }
  if (/^\/admin\/actions\/[^/]+$/.test(pathname)) {
    return `${method} /admin/actions/{admin_action_id}`
  }
  return `${method} ${pathname}`
}

// After each test, check every answer the faked API gave the page against the
// fields the backend really sends. Failed answers (simulated errors) and
// answers still waiting when the test ended are skipped. Don't change an
// answer after the page has received it: this check reads the same object.
afterEach(() => {
  const mockedRequest = vi.mocked(apiRequest)
  mockedRequest.mock.calls.forEach(([path, options], index) => {
    const result = mockedRequest.mock.settledResults[index]
    if (result?.type === 'fulfilled') {
      checkBackendAnswer(
        backendFields,
        endpointFor(path, options?.method || 'GET'),
        result.value,
      )
    }
  })
})

// IDs are UUIDs, as the backend sends them: id(1) is
// 00000000-0000-4000-8000-000000000001.
export function id(number) {
  return `00000000-0000-4000-8000-${String(number).padStart(12, '0')}`
}

export const CREATED_AT = '2026-06-15T17:00:00Z'

export const ACTION_TYPE_OPTIONS = [
  { action_type: 'cancel_game', label: 'Official game cancelled' },
  { action_type: 'publish_platform_notice', label: 'Platform notice published' },
]

// One row of GET /admin/actions/log.
export function logItem(number, overrides = {}) {
  return {
    id: id(number),
    action_label: 'Official game cancelled',
    admin_label: 'Avery Staff',
    target_label: `Field ${number}`,
    reason_preview: null,
    created_at: CREATED_AT,
    ...overrides,
  }
}

// GET /admin/actions/log: one batch of rows.
export function logPage(actions = [], overrides = {}) {
  return {
    actions,
    action_type_options: ACTION_TYPE_OPTIONS,
    limit: 50,
    next_cursor: null,
    has_more: false,
    ...overrides,
  }
}

// GET /admin/actions/{admin_action_id}.
export function actionDetail(number, overrides = {}) {
  return {
    id: id(number),
    action_type: 'cancel_game',
    action_label: 'Official game cancelled',
    admin_label: 'Avery Staff',
    admin_email: null,
    created_at: CREATED_AT,
    reason: null,
    // An official game that exists always has its admin page.
    primary_target: {
      target_type_label: 'Official game',
      label: `Field ${number}`,
      destination_path: `/admin/official-games/${id(70 + number)}`,
    },
    ...overrides,
  }
}

// One result of GET /admin/actions/admins.
export function adminOption(number, overrides = {}) {
  return {
    id: id(number),
    label: 'Jordan Reyes',
    email: 'jreyes@example.test',
    is_former: false,
    ...overrides,
  }
}

// The backend's error answers: the detail becomes the message, and each
// status has its own code.
const STATUS_CODES = { 404: 'API.NOT_FOUND', 500: 'API.UNEXPECTED' }
export function apiError(detail, status) {
  return new ApiRequestError(detail, { code: STATUS_CODES[status], detail, status })
}
export const UNEXPECTED = 'Something went wrong. Please try again.'

export function deferred() {
  let resolve
  const promise = new Promise((onResolve) => {
    resolve = onResolve
  })
  return { promise, resolve }
}

// Answers each endpoint from `answers`: a value, an error, a promise, or a
// function of the request URL returning one of those.
export function fakeApi(answers = {}) {
  vi.mocked(apiRequest).mockImplementation((path, options = {}) => {
    const endpoint = endpointFor(path, options.method || 'GET')
    const url = new URL(path, 'http://test.local')
    const fallback = { 'GET /admin/actions/log': logPage() }[endpoint]
    const answer = endpoint in answers ? answers[endpoint] : fallback
    const result = typeof answer === 'function' ? answer(url) : answer
    if (result instanceof Error) return Promise.reject(result)
    if (result?.then) return result
    if (result === undefined) throw new Error(`No fake answer for ${endpoint}`)
    return Promise.resolve(result)
  })
}

// The query of every request the page made to one endpoint, in order.
export function requests(endpoint) {
  return vi.mocked(apiRequest).mock.calls
    .filter(([path, options]) => endpointFor(path, options?.method || 'GET') === endpoint)
    .map(([path]) => Object.fromEntries(new URL(path, 'http://test.local').searchParams))
}

export function signIn() {
  vi.mocked(useAuth).mockReturnValue({
    currentUser: { uid: 'firebase-admin', getIdToken: vi.fn().mockResolvedValue('test-token') },
  })
}

function AdminPage() {
  const location = useLocation()
  return <h1>Admin page {location.pathname}</h1>
}

export function renderLog() {
  const router = createMemoryRouter([
    { path: '/admin/actions', element: <AdminAuditLogPage /> },
    { path: '*', element: <AdminPage /> },
  ], { initialEntries: ['/admin/actions'] })
  return { ...render(<RouterProvider router={router} />), router }
}

// The action rows, top to bottom; none while the list is not shown.
export function rows() {
  const list = screen.queryByRole('list', { name: 'Admin actions' })
  return list ? within(list).getAllByRole('button') : []
}
