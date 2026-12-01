import { act, screen, waitFor, within } from '@testing-library/react';
import { expect, it, vi } from 'vitest';
import { post, NOW, PATH, CHAT, OWNER, GET_CHAT, DETAIL, OPEN_CHAT, MESSAGES, SEND, READ, state, request, message, chat, error, deferred, settle, signIn, owner, fakeApi, renderDetail, loaded, openChat, user, count } from './detailTestKit.jsx';
it.each(['owner', 'confirmed'])('F22-9: %s opens chat and sees recent messages', async kind => {
  if (kind === 'owner') owner();else state.mine = [request('confirmed')];
  state.messages = [message()];
  const u = user();
  renderDetail();
  const modal = await openChat(u);
  expect(within(modal).getByText('Meet by the gate')).toBeInTheDocument();
});
it('F22-9: successful empty chat shows its empty message', async () => {
  owner();
  const u = user();
  renderDetail();
  await openChat(u);
  expect(screen.getByText('No messages yet.')).toBeInTheDocument();
});
it('F22-9: older-message loading retains the whole duplicate-free thread', async () => {
  owner();
  const recent = Array.from({
    length: 50
  }, (_, i) => message(`Recent ${i}`));
  const older = message('Older message', {
    created_at: '2026-06-14T17:00:00Z'
  });
  fakeApi({
    [MESSAGES]: path => new URL(path, 'http://test.local').searchParams.size > 1 ? [older] : recent
  });
  const u = user();
  renderDetail();
  await openChat(u);
  await u.click(screen.getByRole('button', {
    name: 'Load older'
  }));
  expect(await screen.findByText('Older message')).toBeInTheDocument();
  expect(screen.getAllByText('Recent 0')).toHaveLength(1);
  expect(screen.getByText('Recent 49')).toBeInTheDocument();
});
it('F22-9: a sent message appears and clears composer only after success', async () => {
  owner();
  const pending = deferred();
  fakeApi({
    [SEND]: pending.promise
  });
  const u = user();
  renderDetail();
  await openChat(u);
  await u.type(screen.getByRole('textbox', {
    name: 'Message'
  }), 'Ready to play');
  await u.click(screen.getByRole('button', {
    name: 'Send'
  }));
  expect(screen.getByRole('textbox', {
    name: 'Message'
  })).toHaveValue('Ready to play');
  expect(screen.queryByText('Ready to play', {
    selector: 'p'
  })).not.toBeInTheDocument();
  await settle(pending, message('Ready to play', {
    sender_user_id: OWNER
  }));
  expect(await screen.findByText('Ready to play', {
    selector: 'p'
  })).toBeInTheDocument();
  expect(screen.getByRole('textbox', {
    name: 'Message'
  })).toHaveValue('');
});
it('F22-9: sending retains older history already loaded', async () => {
  owner();
  const recent = Array.from({
    length: 50
  }, (_, i) => message(`Recent ${i}`));
  const older = message('Older history', {
    created_at: '2026-06-14T17:00:00Z'
  });
  fakeApi({
    [MESSAGES]: path => new URL(path, 'http://test.local').searchParams.size > 1 ? [older] : recent
  });
  const u = user();
  renderDetail();
  await openChat(u);
  await u.click(screen.getByRole('button', {
    name: 'Load older'
  }));
  await screen.findByText('Older history');
  await u.type(screen.getByRole('textbox', {
    name: 'Message'
  }), 'Ready');
  await u.click(screen.getByRole('button', {
    name: 'Send'
  }));
  await screen.findByText('Ready', {
    selector: 'p'
  });
  expect(screen.getByText('Older history')).toBeInTheDocument();
  expect(screen.getByText('Recent 0')).toBeInTheDocument();
});
it('F22-9: unread clears only after successful explicit read', async () => {
  owner();
  state.chat = chat({
    unread_count: 2
  });
  const pending = deferred();
  fakeApi({
    [READ]: pending.promise
  });
  const u = user();
  renderDetail();
  await loaded();
  await screen.findByText('New');
  await u.click(screen.getByRole('button', {
    name: 'Open Chat'
  }));
  expect(screen.getByText('New')).toBeInTheDocument();
  await settle(pending, {
    chat_id: CHAT,
    user_id: OWNER,
    last_read_at: NOW,
    last_read_message_id: null,
    unread_count: 0
  });
  await waitFor(() => expect(screen.queryByText('New')).not.toBeInTheDocument());
  expect(count(READ)).toBe(1);
});
it.each(['pending', 'sub_waitlist', 'declined', 'canceled_by_player', 'canceled_by_owner', 'expired', 'no_show_reported', 'closed_by_admin'])('F22-15: %s cannot open chat', async status => {
  state.mine = [request(status)];
  renderDetail();
  await loaded();
  expect(screen.getByRole('button', {
    name: 'Open Chat'
  })).toBeDisabled();
  expect(count(OPEN_CHAT) + count(MESSAGES)).toBe(0);
});
it.each(['summer', 'spring-forward', 'fall-back'])('F22-16: open chat closes after 24 elapsed hours (%s)', async season => {
  const previousZone = process.env.TZ;
  process.env.TZ = 'America/Chicago';
  try {
    owner();
    const ends = season === 'spring-forward' ? '2026-03-08T07:30:00Z' : season === 'fall-back' ? '2026-11-01T06:30:00Z' : '2026-06-18T01:00:00Z';
    const starts = new Date(Date.parse(ends) - 2 * 60 * 60 * 1000).toISOString();
    const created = new Date(Date.parse(starts) - 24 * 60 * 60 * 1000).toISOString();
    state.post = post({
      post_status: 'expired',
      starts_at: starts,
      ends_at: ends,
      expires_at: starts,
      created_at: created,
      updated_at: created
    });
    state.post.positions = state.post.positions.map(position => ({
      ...position,
      created_at: created,
      updated_at: created
    }));
    state.chat = chat({
      created_at: created,
      updated_at: created
    });
    vi.setSystemTime(new Date(Date.parse(ends) + 23.5 * 60 * 60 * 1000));
    vi.useFakeTimers();
    const u = user();
    renderDetail();
    await act(async () => {
      await vi.advanceTimersByTimeAsync(1);
    });
    expect(screen.getByText('Harrison Park')).toBeInTheDocument();
    expect(screen.getByRole('button', {
      name: 'Open Chat'
    })).toBeEnabled();
    const clicking = u.click(screen.getByRole('button', {
      name: 'Open Chat'
    }));
    await act(async () => {
      await vi.advanceTimersByTimeAsync(1);
    });
    await clicking;
    await act(async () => {
      await vi.advanceTimersByTimeAsync(1);
    });
    expect(screen.getByRole('dialog', {
      name: 'Sub Chat'
    })).toBeInTheDocument();
    await act(async () => {
      await vi.advanceTimersByTimeAsync(Date.parse(ends) + 24 * 60 * 60 * 1000 - 1 - Date.now());
    });
    expect(screen.getByRole('dialog', {
      name: 'Sub Chat'
    })).toBeInTheDocument();
    await act(async () => {
      await vi.advanceTimersByTimeAsync(2);
    });
    await act(async () => {
      await vi.advanceTimersByTimeAsync(1);
    });
    vi.useRealTimers();
    expect(screen.queryByRole('dialog', {
      name: 'Sub Chat'
    })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', {
      name: 'Open Chat'
    })).not.toBeInTheDocument();
  } finally {
    process.env.TZ = previousZone;
  }
});
it('F22-17: blank or overlong text cannot be sent', async () => {
  owner();
  const u = user();
  renderDetail();
  await openChat(u);
  expect(screen.getByRole('button', {
    name: 'Send'
  })).toBeDisabled();
  await u.type(screen.getByRole('textbox', {
    name: 'Message'
  }), '   ');
  expect(screen.getByRole('button', {
    name: 'Send'
  })).toBeDisabled();
  await u.clear(screen.getByRole('textbox', {
    name: 'Message'
  }));
  await u.paste('a'.repeat(301));
  expect(screen.getByRole('textbox', {
    name: 'Message'
  }).value.length).toBeLessThanOrEqual(300);
  expect(count(SEND)).toBe(0);
});
it.each([[429, 'You can send up to 5 chat messages per minute. Try again shortly.'], [400, 'This Need a Sub chat has reached its message limit.']])('F22-17: send limit %s preserves draft without a sent message', async (status, text) => {
  owner();
  fakeApi({
    [SEND]: error(text, status)
  });
  const u = user();
  renderDetail();
  await openChat(u);
  await u.type(screen.getByRole('textbox', {
    name: 'Message'
  }), 'Unsent plan');
  await u.click(screen.getByRole('button', {
    name: 'Send'
  }));
  expect(await screen.findByRole('alert')).toHaveTextContent(/messages|limit/);
  expect(screen.getByRole('textbox', {
    name: 'Message'
  })).toHaveValue('Unsent plan');
  expect(screen.queryByText('Unsent plan', {
    selector: 'p'
  })).not.toBeInTheDocument();
});
it('F22-18: failed initial history is an error with Retry rather than empty chat', async () => {
  owner();
  fakeApi({
    [MESSAGES]: error('Unable to load messages.')
  });
  const u = user();
  renderDetail();
  await openChat(u);
  expect(await screen.findByRole('alert')).toHaveTextContent('Unable to load messages.');
  expect(screen.queryByText('No messages yet.')).not.toBeInTheDocument();
  state.answers = {};
  await u.click(screen.getByRole('button', {
    name: 'Retry messages'
  }));
  expect(await screen.findByText('No messages yet.')).toBeInTheDocument();
});
it('F22-18: failed older history retains current thread and permits retry', async () => {
  owner();
  const recent = Array.from({
    length: 50
  }, (_, i) => message(`Recent ${i}`));
  fakeApi({
    [MESSAGES]: path => new URL(path, 'http://test.local').searchParams.size > 1 ? error('Unable to load older messages.') : recent
  });
  const u = user();
  renderDetail();
  await openChat(u);
  await u.click(screen.getByRole('button', {
    name: 'Load older'
  }));
  expect(await screen.findByRole('alert')).toHaveTextContent('Unable to load older messages.');
  expect(screen.getByText('Recent 0')).toBeInTheDocument();
  expect(screen.getByRole('button', {
    name: 'Load older'
  })).toBeEnabled();
});
it('F22-9, F22-18: failed read save retains unread indication', async () => {
  owner();
  state.chat = chat({
    unread_count: 2
  });
  fakeApi({
    [READ]: error('Unable to mark chat read.')
  });
  const u = user();
  renderDetail();
  await loaded();
  await screen.findByText('New');
  await u.click(screen.getByRole('button', {
    name: 'Open Chat'
  }));
  expect((await screen.findAllByRole('alert'))[0]).toHaveTextContent('Unable to mark chat read.');
  expect(screen.getByText('New')).toBeInTheDocument();
});

it('F22-9: late summary cannot restore unread after a successful read', async () => {
  owner();
  const summary = deferred();
  fakeApi({ [GET_CHAT]: summary.promise });
  const u = user();
  renderDetail();
  await loaded();
  await waitFor(() => expect(count(GET_CHAT)).toBe(1));
  await openChat(u);
  await waitFor(() => expect(count(READ)).toBe(1));
  await screen.findByText('No messages yet.');
  await settle(summary, chat({ unread_count: 2 }));
  expect(screen.queryByText('New')).not.toBeInTheDocument();
});
it('F22-9: late initial history retains a message successfully sent while loading', async () => {
  owner();
  const history = deferred();
  fakeApi({ [MESSAGES]: history.promise });
  const u = user();
  renderDetail();
  await openChat(u);
  await u.type(screen.getByRole('textbox', { name: 'Message' }), 'Saved during loading');
  await u.click(screen.getByRole('button', { name: 'Send' }));
  await waitFor(() => expect(screen.getByRole('textbox', { name: 'Message' })).toHaveValue(''));
  await settle(history, [message('Earlier message')]);
  expect(await screen.findByText('Earlier message')).toBeInTheDocument();
  expect(screen.getAllByText('Saved during loading', { selector: 'p' })).toHaveLength(1);
});
it.each(['cancelled', 'removed', 'membership'])('F22-16: refreshed %s access closes an open chat', async reason => {
  state.mine = [request('confirmed')];
  const u = user();
  const view = renderDetail();
  await openChat(u);
  if (reason === 'membership') state.mine = [request('canceled_by_owner')];
  else fakeApi({ [DETAIL]: error('Need a Sub post not found.', 404) });
  // Firebase refreshes the same signed-in account; the page reloads its permitted data.
  signIn();
  await act(async () => { await view.router.navigate(PATH, { replace: true }); });
  await waitFor(() => expect(screen.queryByRole('dialog', { name: 'Sub Chat' })).not.toBeInTheDocument());
  if (reason === 'membership') await waitFor(() => expect(screen.getByRole('button', { name: 'Open Chat' })).toBeDisabled());
  else expect(await screen.findByText("This post isn't available right now.")).toBeInTheDocument();
});
