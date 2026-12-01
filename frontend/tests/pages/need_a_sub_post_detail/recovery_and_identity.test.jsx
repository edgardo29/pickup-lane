import { act, screen, waitFor, within } from '@testing-library/react';
import { expect, it } from 'vitest';
import { NOW, POST, CHAT, OWNER, PATH, DETAIL, MINE, REQUESTS, CREATE, GET_CHAT, OPEN_CHAT, MESSAGES, SEND, READ, CANCEL_POST, actionKey, state, post, request, message, chat, error, deferred, settle, signIn, owner, fakeApi, renderDetail, loaded, openChat, manage, user, count } from './detailTestKit.jsx';
it('F22-20: viewer request failure withholds a new request and offers Retry', async () => {
  fakeApi({
    [MINE]: error('Unable to load your request.')
  });
  renderDetail();
  await loaded();
  expect(await screen.findByRole('alert')).toHaveTextContent('Unable to load your request.');
  expect(screen.getByRole('button', {
    name: 'Retry requests'
  })).toBeEnabled();
  expect(screen.queryByRole('button', {
    name: 'Request Spot'
  })).not.toBeInTheDocument();
});
it('F22-20: owner request failure is not shown as zero counts', async () => {
  owner();
  fakeApi({
    [REQUESTS]: error('Unable to load requests.')
  });
  renderDetail();
  await loaded();
  expect(await screen.findByRole('alert')).toHaveTextContent('Unable to load requests.');
  expect(screen.queryByLabelText('Request summary')).not.toBeInTheDocument();
  expect(screen.getByRole('button', {
    name: 'Retry requests'
  })).toBeEnabled();
});
it.each(['owner', 'player'])('F22-20: %s Retry restores real requests without replacing detail', async kind => {
  if (kind === 'owner') owner();
  const key = kind === 'owner' ? REQUESTS : MINE;
  fakeApi({
    [key]: error('Unable to load requests.')
  });
  const u = user();
  renderDetail();
  await loaded();
  await screen.findByRole('button', {
    name: 'Retry requests'
  });
  const details = screen.getByText('Harrison Park');
  delete state.answers[key];
  if (kind === 'owner') state.requests = [request()];else state.mine = [request('confirmed')];
  await u.click(screen.getByRole('button', {
    name: 'Retry requests'
  }));
  if (kind === 'owner') expect(await screen.findByLabelText('Request summary')).toHaveTextContent(/1pending/);else await screen.findByText('Spot Confirmed');
  expect(screen.getByText('Harrison Park')).toBe(details);
});
it.each(['post', 'account'])('F22-18: changing %s ignores obsolete private detail', async change => {
  const pending = deferred();
  const otherId = '00000000-0000-4000-8000-000000000099';
  const nextId = change === 'post' ? otherId : POST;
  const other = post({
    id: nextId,
    location_name: 'New Field'
  });
  fakeApi({
    [DETAIL]: (path, options) => change === 'post' ? path === PATH ? pending.promise : other : options.headers.Authorization.endsWith(otherId) ? other : pending.promise
  });
  const {
    router
  } = renderDetail();
  await waitFor(() => expect(count(DETAIL)).toBe(1));
  if (change === 'account') signIn({
    id: otherId
  });
  await act(() => router.navigate(`/need-a-sub/posts/${nextId}`));
  await screen.findByText('New Field');
  await settle(pending, post());
  expect(screen.getByText('New Field')).toBeInTheDocument();
  expect(screen.queryByText('Harrison Park')).not.toBeInTheDocument();
});
it.each(['request', 'owner', 'cancel-post'])('F22-18: late %s success cannot affect a different post', async kind => {
  const pending = deferred();
  const u = user();
  let key = CREATE;
  if (kind !== 'request') owner();
  if (kind === 'owner') {
    state.requests = [request()];
    key = actionKey('accept');
  }
  if (kind === 'cancel-post') key = CANCEL_POST;
  fakeApi({
    [key]: pending.promise
  });
  const {
    router
  } = renderDetail();
  await loaded();
  if (kind === 'owner') {
    await manage(u);
    await u.click(screen.getByRole('button', {
      name: 'Accept'
    }));
  } else if (kind === 'cancel-post') {
    await u.click(screen.getByRole('button', {
      name: 'Cancel Post'
    }));
    await u.click(within(screen.getByRole('dialog')).getByRole('button', {
      name: 'Cancel Post'
    }));
  } else await u.click(screen.getByRole('button', {
    name: 'Request Spot'
  }));
  state.post = post({
    id: '00000000-0000-4000-8000-000000000099',
    location_name: 'New Field'
  });
  state.requests = [];
  const target = `/need-a-sub/posts/${state.post.id}`;
  await act(() => router.navigate(target));
  await screen.findByText('New Field');
  const before = count(DETAIL);
  await settle(pending, kind === 'cancel-post' ? post({
    post_status: 'cancelled',
    canceled_at: NOW,
    canceled_by_user_id: OWNER
  }) : request(kind === 'owner' ? 'confirmed' : 'pending'));
  expect(router.state.location.pathname).toBe(target);
  expect(count(DETAIL)).toBe(before);
  expect(screen.queryByText('Request sent')).not.toBeInTheDocument();
});
it.each(['open', 'messages', 'older', 'send', 'read'])('F22-9, F22-18: late chat %s cannot affect a different post', async stage => {
  owner();
  const pending = deferred();
  const u = user();
  const oldPath = PATH;
  const other = '00000000-0000-4000-8000-000000000099';
  const otherChat = '00000000-0000-4000-8000-000000000098';
  const recent = Array.from({
    length: 50
  }, (_, i) => message(`Old thread ${i}`));
  fakeApi({
    [GET_CHAT]: path => stage === 'open' && path === oldPath + '/chat' ? error('Need a Sub chat not found.', 404) : state.chat,
    [OPEN_CHAT]: path => path === oldPath + '/chat' ? pending.promise : state.chat,
    [MESSAGES]: path => {
      if (path.startsWith(oldPath + '/')) {
        const older = new URL(path, 'http://test.local').searchParams.size > 1;
        if (stage === 'messages' || stage === 'older' && older) return pending.promise;
        return stage === 'older' ? recent : stage === 'open' ? [message('Private old message')] : [];
      }
      return [];
    },
    [SEND]: pending.promise,
    [READ]: path => stage === 'read' ? path.startsWith(oldPath + '/') ? pending.promise : error('Unable to mark chat read.') : {
      chat_id: state.chat.id,
      user_id: OWNER,
      last_read_at: NOW,
      last_read_message_id: null,
      unread_count: 0
    }
  });
  const {
    router
  } = renderDetail();
  await loaded();
  await waitFor(() => expect(screen.getByRole('button', {
    name: 'Open Chat'
  })).toBeEnabled());
  await u.click(screen.getByRole('button', {
    name: 'Open Chat'
  }));
  if (stage === 'older') {
    await screen.findByText('Old thread 0');
    await u.click(screen.getByRole('button', {
      name: 'Load older'
    }));
  }
  if (stage === 'send') {
    await screen.findByRole('dialog');
    await u.type(screen.getByRole('textbox', {
      name: 'Message'
    }), 'Private old message');
    await u.click(screen.getByRole('button', {
      name: 'Send'
    }));
  }
  state.post = post({
    id: other,
    location_name: 'New Field'
  });
  state.chat = chat({
    id: otherChat,
    sub_post_id: other,
    unread_count: 3
  });
  state.messages = [];
  await act(() => router.navigate(`/need-a-sub/posts/${other}`));
  await screen.findByText('New Field');
  await u.click(screen.getByRole('button', {
    name: 'Open Chat'
  }));
  await screen.findByText('No messages yet.');
  if (stage === 'read') await screen.findByRole('alert');
  await settle(pending, stage === 'open' ? chat() : stage === 'read' ? {
    chat_id: CHAT,
    user_id: OWNER,
    last_read_at: NOW,
    last_read_message_id: null,
    unread_count: 0
  } : stage === 'send' ? message('Private old message') : [message('Private old message')]);
  await act(async () => {});
  expect(router.state.location.pathname).toBe(`/need-a-sub/posts/${other}`);
  expect(screen.queryByText('Private old message', {
    selector: 'p'
  })).not.toBeInTheDocument();
  if (stage === 'read') expect(screen.getByText('New')).toBeInTheDocument();
});
it.each(['request', 'owner', 'send', 'cancel-post', 'open', 'older'])('F22-18: pending %s cannot submit twice', async kind => {
  const pending = deferred();
  const u = user();
  let key = CREATE;
  if (kind !== 'request') owner();
  if (kind === 'owner') {
    state.requests = [request()];
    key = actionKey('accept');
  }
  if (kind === 'send') key = SEND;
  if (kind === 'cancel-post') key = CANCEL_POST;
  if (kind === 'open') key = MESSAGES;
  if (kind === 'older') key = MESSAGES;
  const recent = Array.from({
    length: 50
  }, (_, i) => message(`Recent ${i}`));
  fakeApi({
    [key]: kind === 'older' ? path => new URL(path, 'http://test.local').searchParams.size > 1 ? pending.promise : recent : pending.promise
  });
  renderDetail();
  await loaded();
  if (kind === 'owner') await manage(u);
  if (kind === 'cancel-post') await u.click(screen.getByRole('button', {
    name: 'Cancel Post'
  }));
  if (kind === 'send' || kind === 'older') {
    await openChat(u);
    if (kind === 'send') await u.type(screen.getByRole('textbox', {
      name: 'Message'
    }), 'Pending send');
  }
  const name = {
    request: 'Request Spot',
    owner: 'Accept',
    send: 'Send',
    'cancel-post': 'Cancel Post',
    open: 'Open Chat',
    older: 'Load older'
  }[kind];
  const target = kind === 'cancel-post' ? within(screen.getByRole('dialog')).getByRole('button', {
    name
  }) : screen.getByRole('button', {
    name
  });
  const before = count(key);
  await u.dblClick(target);
  expect(count(key)).toBe(before + 1);
  await settle(pending, kind === 'send' ? message('Pending send') : kind === 'cancel-post' ? post({
    post_status: 'cancelled',
    canceled_at: NOW,
    canceled_by_user_id: OWNER
  }) : kind === 'open' || kind === 'older' ? [] : request(kind === 'owner' ? 'confirmed' : 'pending'));
});
it.each(['manage', 'cancel', 'chat'])('F22-8, F22-9: %s dialog contains focus and restores opener', async kind => {
  owner();
  const u = user();
  renderDetail();
  await loaded();
  const opener = screen.getByRole('button', {
    name: kind === 'manage' ? 'Manage Requests' : kind === 'cancel' ? 'Cancel Post' : 'Open Chat'
  });
  await u.click(opener);
  const modal = await screen.findByRole('dialog');
  expect(modal.contains(document.activeElement)).toBe(true);
  for (let i = 0; i < 12; i++) {
    await u.tab();
    expect(modal.contains(document.activeElement)).toBe(true);
  }
  await u.keyboard('{Escape}');
  expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
  expect(opener).toHaveFocus();
});
it('F22-8: pending owner review cannot be dismissed ambiguously', async () => {
  owner();
  state.requests = [request()];
  const pending = deferred();
  fakeApi({
    [actionKey('accept')]: pending.promise
  });
  const u = user();
  renderDetail();
  await manage(u);
  await u.click(screen.getByRole('button', {
    name: 'Accept'
  }));
  await u.keyboard('{Escape}');
  expect(screen.getByRole('dialog', {
    name: 'Manage Requests'
  })).toBeInTheDocument();
  expect(screen.getByRole('button', {
    name: 'Close manage requests'
  })).toBeDisabled();
  await settle(pending, request('confirmed'));
});
it('F22-18: action feedback is announced and composer controls have names', async () => {
  owner();
  const u = user();
  renderDetail();
  await openChat(u);
  expect(screen.getByRole('textbox', {
    name: 'Message'
  })).toBeInTheDocument();
  await u.type(screen.getByRole('textbox', {
    name: 'Message'
  }), 'Named message');
  fakeApi({
    [SEND]: error('Unable to send message.')
  });
  await u.click(screen.getByRole('button', {
    name: 'Send'
  }));
  expect(await screen.findByRole('alert')).toHaveTextContent('Unable to send message.');
});
