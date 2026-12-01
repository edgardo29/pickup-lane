import { act, render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { createMemoryRouter, RouterProvider, useLocation } from 'react-router-dom';
import { afterEach, beforeEach, expect, vi } from 'vitest';
import { useAuth } from '../../../src/hooks/useAuth.js';
import { apiRequest, ApiRequestError } from '../../../src/lib/apiClient.js';
import { AppRoutes } from '../../../src/routes/AppRoutes.jsx';
import { checkBackendAnswer } from '../../backendFields.js';
import fields from './backend_fields.json';
vi.mock('../../../src/hooks/useAuth.js', () => ({
  useAuth: vi.fn()
}));
vi.mock('../../../src/lib/firebase.js', () => ({
  auth: {
    currentUser: null
  },
  googleProvider: {},
  ensureAuthPersistence: vi.fn()
}));
vi.mock('../../../src/lib/apiClient.js', async original => ({
  ...(await original()),
  apiRequest: vi.fn()
}));
vi.mock('../../../src/components/app/AppNav.jsx', () => ({
  default: () => null
}));
export const http = apiRequest;
export const NOW = '2026-06-15T17:00:00Z';
export const POST = '00000000-0000-4000-8000-000000000001';
export const OWNER = '00000000-0000-4000-8000-000000000002';
export const PLAYER = '00000000-0000-4000-8000-000000000003';
export const CHAT = '00000000-0000-4000-8000-000000000004';
export const NEED = '00000000-0000-4000-8000-000000000005';
export const KEEPER = '00000000-0000-4000-8000-000000000006';
export const PATH = `/need-a-sub/posts/${POST}`;
export const DETAIL = 'GET /need-a-sub/posts/{sub_post_id}';
export const MINE = 'GET /need-a-sub/my-requests';
export const REQUESTS = 'GET /need-a-sub/posts/{sub_post_id}/requests';
export const CREATE = 'POST /need-a-sub/posts/{sub_post_id}/requests';
export const GET_CHAT = 'GET /need-a-sub/posts/{sub_post_id}/chat';
export const OPEN_CHAT = 'POST /need-a-sub/posts/{sub_post_id}/chat';
export const MESSAGES = 'GET /need-a-sub/posts/{sub_post_id}/chat/messages';
export const SEND = 'POST /need-a-sub/posts/{sub_post_id}/chat/messages';
export const READ = 'POST /need-a-sub/posts/{sub_post_id}/chat/read';
export const CANCEL_POST = 'PATCH /need-a-sub/posts/{sub_post_id}/cancel';
export const actionKey = action => `PATCH /need-a-sub/requests/{request_id}/${action}`;
export const state = {};
let auth;
let sequence = 20;
export function need(extra = {}) {
  return {
    id: NEED,
    sub_post_id: POST,
    position_label: 'field_player',
    player_group: 'open',
    spots_needed: 1,
    sort_order: 0,
    pending_count: 0,
    confirmed_count: 0,
    sub_waitlist_count: 0,
    created_at: NOW,
    updated_at: NOW,
    ...extra
  };
}
export function post(extra = {}) {
  const result = {
    id: POST,
    owner_user_id: OWNER,
    post_status: 'active',
    public_visibility_status: 'visible',
    sport_type: 'soccer',
    format_label: '7v7',
    environment_type: 'outdoor',
    skill_level: 'intermediate',
    game_player_group: 'coed',
    team_name: null,
    starts_at: '2026-06-17T23:00:00Z',
    ends_at: '2026-06-18T01:00:00Z',
    timezone: 'America/Chicago',
    location_name: 'Harrison Park',
    address_line_1: '1824 S Wood St',
    city: 'Chicago',
    state: 'IL',
    postal_code: '60608',
    country_code: 'US',
    neighborhood: null,
    subs_needed: 2,
    price_due_at_venue_cents: 800,
    currency: 'USD',
    payment_note: null,
    notes: 'Bring a dark shirt.',
    expires_at: '2026-06-17T23:00:00Z',
    filled_at: null,
    canceled_at: null,
    canceled_by_user_id: null,
    cancel_reason: null,
    removed_at: null,
    removed_by_user_id: null,
    remove_reason: null,
    created_at: NOW,
    updated_at: NOW,
    pending_count: 0,
    confirmed_count: 0,
    sub_waitlist_count: 0,
    positions: [need(), need({
      id: KEEPER,
      position_label: 'goalkeeper',
      sort_order: 1
    })],
    ...extra
  };
  if (extra.id && extra.id !== POST && !extra.positions) result.positions = result.positions.map((position, index) => ({
    ...position,
    sub_post_id: result.id,
    id: `00000000-0000-4000-8000-${String(900 + index).padStart(12, '0')}`
  }));
  return result;
}
export function request(status = 'pending', extra = {}) {
  const id = `00000000-0000-4000-8000-${String(sequence++).padStart(12, '0')}`;
  return {
    id,
    sub_post_id: POST,
    sub_post_position_id: NEED,
    requester_user_id: PLAYER,
    requester_display_name: 'Jordan Player',
    requester_initials: 'JP',
    request_status: status,
    confirmed_at: status === 'confirmed' ? NOW : null,
    declined_at: status === 'declined' ? NOW : null,
    sub_waitlisted_at: status === 'sub_waitlist' ? NOW : null,
    canceled_at: status.startsWith('canceled') ? NOW : null,
    expired_at: status === 'expired' ? NOW : null,
    no_show_reported_at: status === 'no_show_reported' ? NOW : null,
    waitlist_ahead_count: status === 'sub_waitlist' ? 0 : null,
    created_at: NOW,
    updated_at: NOW,
    ...extra
  };
}
export function chat(extra = {}) {
  return {
    id: CHAT,
    sub_post_id: POST,
    chat_status: 'active',
    created_at: NOW,
    updated_at: NOW,
    closed_at: null,
    message_count: 0,
    needs_review_count: 0,
    removed_count: 0,
    latest_message_id: null,
    latest_message_preview: null,
    latest_message_at: null,
    unread_count: 0,
    last_read_at: null,
    ...extra
  };
}
export function message(body = 'Meet by the gate', extra = {}) {
  return {
    id: `00000000-0000-4000-8000-${String(sequence++).padStart(12, '0')}`,
    chat_id: CHAT,
    sender_user_id: OWNER,
    sender_display_name_snapshot: 'Taylor Owner',
    sender_initials_snapshot: 'TO',
    sender_is_current_chat_member: true,
    sender_status_label: null,
    message_type: 'text',
    message_body: body,
    created_at: NOW,
    updated_at: NOW,
    ...extra
  };
}
export function error(text = 'Unable to load post.', status = 503) {
  return new ApiRequestError(text, {
    status,
    code: {
      400: 'API.BAD_REQUEST',
      401: 'AUTH.UNAUTHENTICATED',
      403: 'AUTH.FORBIDDEN',
      404: 'API.NOT_FOUND',
      409: 'API.CONFLICT',
      429: 'API.RATE_LIMITED',
      503: 'API.SERVICE_UNAVAILABLE'
    }[status] || 'API.UNEXPECTED'
  });
}
export function deferred() {
  let resolve, reject;
  const promise = new Promise((yes, no) => {
    resolve = yes;
    reject = no;
  });
  return {
    promise,
    resolve,
    reject
  };
}
export async function settle(d, value, reject = false) {
  await act(async () => d[reject ? 'reject' : 'resolve'](value));
}
export function signIn(extra = {}) {
  auth = {
    appUser: {
      id: PLAYER,
      first_name: 'Jordan',
      last_name: 'Player',
      email: 'player@example.test',
      role: 'player',
      account_status: 'active',
      hosting_status: 'not_eligible',
      date_of_birth: '1990-01-01',
      email_verified_at: NOW,
      ...extra
    },
    currentUser: {
      uid: extra.id || PLAYER,
      getIdToken: vi.fn().mockResolvedValue(`synthetic-${extra.id || PLAYER}`)
    },
    isLoading: false
  };
  vi.mocked(useAuth).mockImplementation(() => auth);
  return auth;
}
export function signOut() {
  auth = {
    appUser: null,
    currentUser: null,
    isLoading: false
  };
  vi.mocked(useAuth).mockImplementation(() => auth);
}
export function owner(extra = {}) {
  return signIn({
    id: OWNER,
    first_name: 'Taylor',
    last_name: 'Owner',
    email: 'owner@example.test',
    ...extra
  });
}
export function count(key) {
  return vi.mocked(apiRequest).mock.calls.filter(([p, o]) => endpoint(p, o) === key).length;
}
export function endpoint(path, options = {}) {
  return `${options.method || 'GET'} ${new URL(path, 'http://test.local').pathname.replace(/\/posts\/[^/]+/, '/posts/{sub_post_id}').replace(/\/requests\/[^/]+/, '/requests/{request_id}')}`;
}
function recalculate() {
  const active = [...state.mine, ...state.requests].filter(r => ['pending', 'confirmed', 'sub_waitlist'].includes(r.request_status));
  state.post = {
    ...state.post,
    positions: state.post.positions.map(p => ({
      ...p,
      ...Object.fromEntries(['pending', 'confirmed', 'sub_waitlist'].map(s => [`${s}_count`, active.filter(r => r.sub_post_position_id === p.id && r.request_status === s).length]))
    })),
    ...Object.fromEntries(['pending', 'confirmed', 'sub_waitlist'].map(s => [`${s}_count`, active.filter(r => r.request_status === s).length]))
  };
}
export function fakeApi(answers = {}) {
  state.answers = answers;
  vi.mocked(apiRequest).mockImplementation((path, options = {}) => {
    const key = endpoint(path, options);
    let answer;
    if (Object.hasOwn(state.answers, key)) {
      answer = state.answers[key];
      if (typeof answer === 'function') answer = answer(path, options);
    } else if (key === DETAIL) {
      answer = state.post;
      if (!auth.currentUser) answer = Object.fromEntries(Object.entries(state.post).filter(([name]) => !['owner_user_id', 'address_line_1', 'postal_code', 'country_code', 'notes', 'team_name', 'payment_note', 'filled_at', 'canceled_at', 'canceled_by_user_id', 'cancel_reason', 'removed_at', 'removed_by_user_id', 'remove_reason'].includes(name)));
    } else if (key === MINE) answer = state.mine;else if (key === REQUESTS) answer = state.requests.filter(row => ['pending', 'confirmed', 'sub_waitlist'].includes(row.request_status));else if (key === GET_CHAT || key === OPEN_CHAT) answer = state.chat;else if (key === MESSAGES) answer = state.messages;else if (key === READ) {
      state.chat = {
        ...state.chat,
        unread_count: 0,
        last_read_at: NOW
      };
      answer = {
        chat_id: state.chat.id,
        user_id: auth.appUser.id,
        last_read_at: NOW,
        last_read_message_id: state.messages.at(-1)?.id || null,
        unread_count: 0
      };
    } else if (key === CREATE) {
      const selected = state.post.positions.find(p => p.id === JSON.parse(options.body).sub_post_position_id);
      const status = selected.pending_count + selected.confirmed_count >= selected.spots_needed ? 'sub_waitlist' : 'pending';
      const row = request(status, {
        sub_post_position_id: selected.id
      });
      state.mine = [row];
      recalculate();
      answer = {
        ...row,
        requester_display_name: null,
        requester_initials: null,
        waitlist_ahead_count: null
      };
    } else if (key.startsWith('PATCH /need-a-sub/requests/')) {
      const id = path.split('/')[3];
      const action = path.split('/').at(-1);
      const found = [...state.mine, ...state.requests].find(r => r.id === id);
      const status = {
        accept: 'confirmed',
        decline: 'declined',
        cancel: 'canceled_by_player',
        'cancel-by-owner': 'canceled_by_owner'
      }[action];
      answer = request(status, {
        ...found,
        request_status: status,
        confirmed_at: status === 'confirmed' ? NOW : found?.confirmed_at || null,
        declined_at: status === 'declined' ? NOW : null,
        canceled_at: status.startsWith('canceled') ? NOW : null
      });
      state.mine = state.mine.map(r => r.id === id ? answer : r);
      state.requests = state.requests.map(r => r.id === id ? answer : r);
      recalculate();
      answer = {
        ...answer,
        requester_display_name: null,
        requester_initials: null,
        waitlist_ahead_count: null
      };
    } else if (key === CANCEL_POST) {
      state.post = {
        ...state.post,
        post_status: 'cancelled',
        canceled_at: NOW,
        canceled_by_user_id: OWNER
      };
      answer = state.post;
    } else if (key === SEND) {
      answer = message(JSON.parse(options.body).message_body, {
        sender_user_id: auth.appUser.id,
        chat_id: JSON.parse(options.body).chat_id
      });
      state.messages = [...state.messages, answer];
    } else throw new Error(`No F22 fake for ${key}`);
    if (answer instanceof Error) return Promise.reject(answer);
    return Promise.resolve(answer);
  });
}
function SignInDestination() {
  const location = useLocation();
  return <h1>Sign In, then {location.state?.from}</h1>;
}
export function renderDetail(entry = PATH) {
  const router = createMemoryRouter([{
    path: '/need-a-sub',
    element: <h1>Need a Sub</h1>
  }, {
    path: '/games/browse',
    element: <h1>Browse Games</h1>
  }, {
    path: '/sign-in',
    element: <SignInDestination />
  }, {
    path: '/need-a-sub/posts/:postId/edit',
    element: <h1>Edit Sub Post</h1>
  }, {
    path: '*',
    element: <AppRoutes />
  }], {
    initialEntries: [entry]
  });
  const rendered = render(<RouterProvider router={router} />);
  return {
    router,
    ...rendered
  };
}
export async function loaded() {
  return screen.findByText('Harrison Park');
}
export async function openChat(user) {
  await loaded();
  await waitFor(() => expect(screen.getByRole('button', {
    name: 'Open Chat'
  })).toBeEnabled());
  await user.click(screen.getByRole('button', {
    name: 'Open Chat'
  }));
  return screen.findByRole('dialog', {
    name: 'Sub Chat'
  });
}
export async function manage(user) {
  await loaded();
  await user.click(screen.getByRole('button', {
    name: 'Manage Requests'
  }));
  return screen.findByRole('dialog', {
    name: 'Manage Requests'
  });
}
export const user = () => userEvent.setup({
  advanceTimers: vi.advanceTimersByTime
});
beforeEach(() => {
  sequence = 20;
  vi.useFakeTimers({
    toFake: ['Date']
  });
  vi.setSystemTime(new Date(NOW));
  signIn();
  Object.assign(state, {
    post: post(),
    mine: [],
    requests: [],
    chat: chat(),
    messages: []
  });
  fakeApi();
});
afterEach(() => {
  vi.mocked(apiRequest).mock.calls.forEach(([path, options], i) => {
    const result = vi.mocked(apiRequest).mock.settledResults[i];
    if (result?.type === 'fulfilled') checkBackendAnswer(fields, endpoint(path, options), result.value);
  });
  vi.useRealTimers();
  vi.unstubAllGlobals();
});
