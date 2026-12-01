import { act, screen, waitFor, within } from '@testing-library/react';
import { expect, it, vi } from 'vitest';
import { NOW, OWNER, KEEPER, NEED, PATH, CREATE, OPEN_CHAT, SEND, CANCEL_POST, actionKey, state, post, need, request, error, deferred, settle, signIn, owner, openChat, fakeApi, renderDetail, loaded, manage, user, count } from './detailTestKit.jsx';
it('F22-3: a successful request shows pending rather than confirmed', async () => {
  const u = user();
  renderDetail();
  await loaded();
  await u.click(screen.getByRole('button', {
    name: 'Request Spot'
  }));
  expect(await screen.findByText('Request Pending')).toBeInTheDocument();
  expect(screen.getByRole('status')).toHaveTextContent('Request sent');
  expect(screen.queryByText('Spot Confirmed')).not.toBeInTheDocument();
});
it('F22-4: a waitlist request shows its need status and position', async () => {
  state.post = post({
    positions: [need({
      pending_count: 1
    })],
    subs_needed: 1
  });
  const u = user();
  renderDetail();
  await loaded();
  await u.click(screen.getByRole('button', {
    name: 'Join Waitlist'
  }));
  expect(await screen.findByText('Waitlisted')).toBeInTheDocument();
  expect(screen.getByText('You are next if a review spot opens.')).toBeInTheDocument();
});
it.each([['pending', 'Cancel Request'], ['confirmed', 'Cancel Spot'], ['sub_waitlist', 'Leave Waitlist']])('F22-5: %s shows its matching withdrawal action', async (status, label) => {
  state.mine = [request(status)];
  renderDetail();
  await loaded();
  expect(screen.getByRole('button', {
    name: label
  })).toBeEnabled();
  expect(screen.queryByRole('button', {
    name: /^Request Spot$|^Join Waitlist$/
  })).not.toBeInTheDocument();
});
it.each(['pending', 'confirmed', 'sub_waitlist'])('F22-6: withdrawing %s refreshes request status', async status => {
  state.mine = [request(status)];
  const u = user();
  renderDetail();
  await loaded();
  await u.click(screen.getByRole('button', {
    name: status === 'sub_waitlist' ? 'Leave Waitlist' : status === 'confirmed' ? 'Cancel Spot' : 'Cancel Request'
  }));
  expect(await screen.findByRole('button', {
    name: 'Request Spot'
  })).toBeEnabled();
  expect(count(actionKey('cancel'))).toBe(1);
});
it('F22-7: owner sees request counts and cannot request own post', async () => {
  owner();
  state.requests = [request(), request('confirmed', {
    sub_post_position_id: KEEPER
  }), request('sub_waitlist')];
  renderDetail();
  await loaded();
  const summary = screen.getByLabelText('Request summary');
  expect(summary).toHaveTextContent(/1pending.*1confirmed.*1waitlisted/);
  expect(screen.queryByRole('button', {
    name: 'Request Spot'
  })).not.toBeInTheDocument();
});
it('F22-7: owner Edit Post leads to the matching post', async () => {
  owner();
  const u = user();
  const {
    router
  } = renderDetail();
  await loaded();
  await u.click(screen.getByRole('link', {
    name: 'Edit Post'
  }));
  expect(router.state.location.pathname).toBe(PATH + '/edit');
});
it.each([['pending', 'Pending'], ['confirmed', 'Confirmed'], ['sub_waitlist', 'Waitlist']])('F22-8: request management filters by need and status (%s)', async (status, label) => {
  owner();
  state.requests = ['pending', 'confirmed', 'sub_waitlist'].flatMap(value => [
    request(value, { requester_display_name: `Field ${value}` }),
    request(value, { sub_post_position_id: KEEPER, requester_display_name: `Keeper ${value}` }),
  ]);
  const u = user();
  renderDetail();
  const modal = await manage(u);
  await u.click(within(modal).getByRole('tab', { name: new RegExp(label) }));
  for (const [id, prefix] of [[NEED, 'Field'], [KEEPER, 'Keeper']]) {
    await u.selectOptions(within(modal).getByRole('combobox', { name: 'Spot type' }), id);
    expect(within(modal).getByText(`${prefix} ${status}`)).toBeInTheDocument();
    for (const row of state.requests) {
      if (row.sub_post_position_id !== id || row.request_status !== status)
        expect(within(modal).queryByText(row.requester_display_name)).not.toBeInTheDocument();
    }
  }
});
it('F22-8: accepting a pending request refreshes it as confirmed', async () => {
  owner();
  state.requests = [request()];
  const u = user();
  renderDetail();
  await manage(u);
  await u.click(screen.getByRole('button', {
    name: 'Accept'
  }));
  await waitFor(() => expect(count(actionKey('accept'))).toBe(1));
  await waitFor(() => expect(screen.queryByRole('button', {
    name: 'Accept'
  })).not.toBeInTheDocument());
  await u.click(screen.getByRole('tab', {
    name: /Confirmed/
  }));
  expect(screen.getByText('Jordan Player')).toBeInTheDocument();
  expect(within(screen.getByRole('dialog')).getByText('Request accepted').closest('[aria-live]')).toHaveAttribute('aria-live', 'polite');
});
it.each(['pending', 'sub_waitlist'])('F22-8: declining %s removes it from the queue', async status => {
  owner();
  state.requests = [request(status)];
  const u = user();
  renderDetail();
  await manage(u);
  if (status === 'sub_waitlist') await u.click(screen.getByRole('tab', {
    name: /Waitlist/
  }));
  await u.click(screen.getByRole('button', {
    name: 'Decline'
  }));
  await waitFor(() => expect(screen.queryByText('Jordan Player')).not.toBeInTheDocument());
  expect(count(actionKey('decline'))).toBe(1);
});
it('F22-8: removal refreshes confirmed availability and list', async () => {
  owner();
  state.post = post({
    positions: [need({
      confirmed_count: 1
    })],
    subs_needed: 1
  });
  state.requests = [request('confirmed')];
  const u = user();
  renderDetail();
  await manage(u);
  await u.click(screen.getByRole('tab', {
    name: /Confirmed/
  }));
  await u.click(screen.getByRole('button', {
    name: 'Remove'
  }));
  await waitFor(() => expect(screen.queryByText('Jordan Player')).not.toBeInTheDocument());
  expect(screen.getByText('1 spot open')).toBeInTheDocument();
});
it('F22-7, F22-25: cancel post confirms before returning after success', async () => {
  owner();
  const pending = deferred();
  fakeApi({
    [CANCEL_POST]: pending.promise
  });
  const u = user();
  const {
    router
  } = renderDetail();
  await loaded();
  await u.click(screen.getByRole('button', {
    name: 'Cancel Post'
  }));
  const modal = screen.getByRole('dialog', {
    name: 'Cancel post?'
  });
  expect(count(CANCEL_POST)).toBe(0);
  await u.click(within(modal).getByRole('button', {
    name: 'Cancel Post'
  }));
  expect(router.state.location.pathname).toBe(PATH);
  await settle(pending, post({
    post_status: 'cancelled',
    canceled_at: NOW,
    canceled_by_user_id: OWNER
  }));
  await waitFor(() => expect(router.state.location.pathname).toBe('/need-a-sub'));
});
it('F22-7: dismissing cancel post sends no mutation', async () => {
  owner();
  const u = user();
  renderDetail();
  await loaded();
  await u.click(screen.getByRole('button', {
    name: 'Cancel Post'
  }));
  await u.click(within(screen.getByRole('dialog')).getByRole('button', {
    name: 'Back'
  }));
  expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
  expect(count(CANCEL_POST)).toBe(0);
});
it('F22-12: full waitlist prevents another waiting request', async () => {
  state.post = post({
    sub_waitlist_count: 25,
    positions: [need({
      pending_count: 1
    })]
  });
  renderDetail();
  await loaded();
  expect(screen.getByRole('button', {
    name: 'Waitlist Full'
  })).toBeDisabled();
  expect(count(CREATE)).toBe(0);
});
it('F22-13: stale request rejection displays error without false status', async () => {
  fakeApi({
    [CREATE]: error('This Need a Sub post is no longer accepting requests.', 400)
  });
  const u = user();
  renderDetail();
  await loaded();
  await u.click(screen.getByRole('button', {
    name: 'Request Spot'
  }));
  expect(await screen.findByRole('alert')).toHaveTextContent('This Need a Sub post is no longer accepting requests.');
  expect(screen.queryByText('Request Pending')).not.toBeInTheDocument();
});
it.each(['owner', 'player'])('F22-14: %s controls close at start while page stays open', async kind => {
  if (kind === 'owner') owner();else state.mine = [request('confirmed')];
  vi.useFakeTimers();
  renderDetail();
  await act(async () => {
    await vi.advanceTimersByTimeAsync(1);
  });
  expect(screen.getByText('Harrison Park')).toBeInTheDocument();
  await act(async () => {
    await vi.advanceTimersByTimeAsync(Date.parse(state.post.starts_at) - Date.now() + 1);
  });
  vi.useRealTimers();
  if (kind === 'owner') {
    expect(screen.getByRole('button', {
      name: 'Manage Requests'
    })).toBeDisabled();
    expect(screen.queryByRole('link', {
      name: 'Edit Post'
    })).not.toBeInTheDocument();
  } else expect(screen.getByRole('button', {
    name: 'Cancel Spot'
  })).toBeDisabled();
});
it.each(['request', 'withdraw', 'owner', 'cancel-post'])('F22-18: failed %s action preserves detail and permits recovery', async kind => {
  const u = user();
  let button = 'Request Spot';
  let key = CREATE;
  if (kind === 'withdraw') {
    state.mine = [request()];
    button = 'Cancel Request';
    key = actionKey('cancel');
  }
  if (kind === 'owner') {
    owner();
    state.requests = [request()];
    button = 'Accept';
    key = actionKey('accept');
  }
  if (kind === 'cancel-post') {
    owner();
    button = 'Cancel Post';
    key = CANCEL_POST;
  }
  fakeApi({
    [key]: error('Unable to save changes.')
  });
  renderDetail();
  await loaded();
  if (kind === 'owner') await manage(u);
  if (kind === 'cancel-post') await u.click(screen.getByRole('button', {
    name: 'Cancel Post'
  }));
  const target = kind === 'cancel-post' ? within(screen.getByRole('dialog')).getByRole('button', {
    name: button
  }) : screen.getByRole('button', {
    name: button
  });
  await u.click(target);
  const feedback = kind === 'cancel-post' || kind === 'owner' ? within(screen.getByRole('dialog')) : screen;
  expect(await feedback.findByRole('alert')).toHaveTextContent('Unable to save changes.');
  expect(screen.getByText('Harrison Park')).toBeInTheDocument();
  await waitFor(() => expect(target).toBeEnabled());
  if (kind === 'cancel-post') {
    delete state.answers[key];
    await u.click(target);
    expect(await screen.findByRole('heading', { name: 'Need a Sub' })).toBeInTheDocument();
  }
});
it.each(['request', 'withdraw', 'owner', 'cancel-post', 'chat-open', 'chat-send'])('F22-19: unverified protected %s reports rejection without success', async kind => {
  if (['owner', 'cancel-post', 'chat-open', 'chat-send'].includes(kind)) owner({ email_verified_at: null });
  else signIn({ email_verified_at: null });
  if (kind === 'withdraw' || kind === 'owner') state.requests = state.mine = [request()];
  const key = { request: CREATE, withdraw: actionKey('cancel'), owner: actionKey('accept'), 'cancel-post': CANCEL_POST, 'chat-open': OPEN_CHAT, 'chat-send': SEND }[kind];
  if (kind === 'chat-open') fakeApi({ ['GET /need-a-sub/posts/{sub_post_id}/chat']: error('Need a Sub chat not found.', 404), [key]: error('Verified email required.', 403) });
  else fakeApi({ [key]: error('Verified email required.', 403) });
  const before = structuredClone({ post: state.post, mine: state.mine, requests: state.requests, messages: state.messages });
  const u = user();
  renderDetail();
  await loaded();
  expect(screen.getByText('Bring a dark shirt.')).toBeInTheDocument();
  if (kind === 'owner') await manage(u);
  if (kind === 'cancel-post') await u.click(screen.getByRole('button', { name: 'Cancel Post' }));
  if (kind === 'chat-send') { await openChat(u); await u.type(screen.getByRole('textbox', { name: 'Message' }), 'Unsent'); }
  const label = { request: 'Request Spot', withdraw: 'Cancel Request', owner: 'Accept', 'cancel-post': 'Cancel Post', 'chat-open': 'Open Chat', 'chat-send': 'Send' }[kind];
  const scope = ['owner', 'cancel-post', 'chat-send'].includes(kind) ? within(screen.getByRole('dialog')) : screen;
  await waitFor(() => expect(scope.getByRole('button', { name: label })).toBeEnabled());
  await u.click(scope.getByRole('button', { name: label }));
  expect(await scope.findByRole('alert')).toHaveTextContent('Verified email required.');
  expect(scope.queryByText('Request accepted')).not.toBeInTheDocument();
  expect(screen.queryByText('Request sent')).not.toBeInTheDocument();
  expect({ post: state.post, mine: state.mine, requests: state.requests, messages: state.messages }).toEqual(before);
  if (kind === 'chat-send') expect(screen.getByRole('textbox', { name: 'Message' })).toHaveValue('Unsent');
});
it.each(['owner', 'player', 'new'])('F22-23: suspended %s retains existing actions without new participation', async kind => {
  if (kind === 'owner') owner({
    account_status: 'suspended'
  });else {
    signIn({
      account_status: 'suspended'
    });
    if (kind !== 'new') state.mine = [request('confirmed')];
  }
  renderDetail();
  await loaded();
  if (kind !== 'new') {
    expect(screen.getByRole('button', {
      name: kind === 'owner' ? 'Manage Requests' : 'Cancel Spot'
    })).toBeEnabled();
    expect(screen.getByRole('button', {
      name: 'Open Chat'
    })).toBeEnabled();
  } else expect(screen.getByRole('button', {
    name: 'Open Chat'
  })).toBeDisabled();
  expect(screen.queryByRole('button', {
    name: 'Request Spot'
  })).not.toBeInTheDocument();
});


it('F22-8: request-status tabs support keyboard selection and a labelled queue', async () => {
  owner();
  const u = user();
  renderDetail();
  const modal = await manage(u);
  const tabs = within(modal).getByRole('tablist', { name: 'Request status' });
  const pending = within(tabs).getByRole('tab', { name: /Pending/ });
  const confirmed = within(tabs).getByRole('tab', { name: /Confirmed/ });
  const waitlist = within(tabs).getByRole('tab', { name: /Waitlist/ });
  await u.click(pending);
  await u.keyboard('{ArrowRight}');
  expect(confirmed).toHaveFocus();
  expect(confirmed).toHaveAttribute('aria-selected', 'true');
  expect(confirmed).toHaveAttribute('tabindex', '0');
  expect(pending).toHaveAttribute('tabindex', '-1');
  expect(waitlist).toHaveAttribute('tabindex', '-1');
  const panel = within(modal).getByRole('tabpanel', { name: /Confirmed/ });
  expect(confirmed).toHaveAttribute('aria-controls', panel.id);
  expect(panel).toHaveTextContent('No confirmed players');
  await u.keyboard('{ArrowLeft}');
  expect(pending).toHaveFocus();
  expect(within(modal).getByRole('tabpanel', { name: /Pending/ })).toHaveTextContent('No pending requests');
  await u.keyboard('{End}');
  expect(waitlist).toHaveFocus();
  expect(within(modal).getByRole('tabpanel', { name: /Waitlist/ })).toHaveTextContent('No waitlisted players');
  await u.keyboard('{ArrowRight}');
  expect(pending).toHaveFocus();
  await u.keyboard('{ArrowLeft}');
  expect(waitlist).toHaveFocus();
  await u.keyboard('{Home}');
  expect(pending).toHaveFocus();
  await u.tab();
  expect(tabs).not.toContainElement(document.activeElement);
});
