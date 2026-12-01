import { act, screen, waitFor, within } from '@testing-library/react';
import { expect, it, vi } from 'vitest';
import { http as apiRequest } from './detailTestKit.jsx';
import { NEED, KEEPER, PATH, DETAIL, CREATE, CANCEL_POST, state, post, need, request, error, deferred, settle, signIn, signOut, owner, fakeApi, renderDetail, loaded, user, count } from './detailTestKit.jsx';
it.each(['', '/manage'])('F22-1: guests go to authentication before private detail (%s)', async suffix => {
  signOut();
  const {
    router
  } = renderDetail(PATH + suffix);
  await waitFor(() => expect(router.state.location.pathname).toBe('/sign-in'));
  expect(screen.getByRole('heading')).toHaveTextContent(PATH);
  expect(count(DETAIL)).toBe(0);
  expect(screen.queryByText('Bring a dark shirt.')).not.toBeInTheDocument();
});
it('F22-1: eligible viewers see private post facts', async () => {
  renderDetail();
  await loaded();
  expect(screen.getByText('Bring a dark shirt.')).toBeInTheDocument();
  expect(screen.getByText(/1824 S Wood St/)).toBeInTheDocument();
  expect(screen.getByText('(due at venue)')).toBeInTheDocument();
  expect(screen.getByText('7v7')).toBeInTheDocument();
});
it('F22-2: all configured needs are visible', async () => {
  renderDetail();
  await loaded();
  const options = within(screen.getByRole('combobox', {
    name: 'Choose spot'
  })).getAllByRole('option');
  expect(options.map(o => o.value)).toEqual([NEED, KEEPER]);
  expect(options[1]).toHaveTextContent(/Goalkeeper/i);
});
it('F22-26: dates and times use Chicago on another device time zone', async () => {
  const prior = process.env.TZ;
  process.env.TZ = 'Asia/Tokyo';
  try {
    renderDetail();
    await loaded();
    expect(screen.getByText(/Jun.*17.*2026/)).toBeInTheDocument();
    expect(screen.getByText(/6:00.*8:00/)).toBeInTheDocument();
  } finally {
    process.env.TZ = prior;
  }
});
it('F22-2: owner availability counts confirmations but requester choice includes holds', async () => {
  state.post = post({
    positions: [need({
      pending_count: 1
    }), need({
      id: KEEPER,
      position_label: 'goalkeeper',
      confirmed_count: 1
    })]
  });
  owner();
  const view = renderDetail();
  await loaded();
  expect(screen.getByText('1 spot open')).toBeInTheDocument();
  signIn();
  view.rerender(<div />);
  view.unmount();
  renderDetail();
  await loaded();
  expect(screen.getByRole('button', {
    name: 'Join Waitlist'
  })).toBeEnabled();
  expect(screen.getByText(/FULL.*Waitlist open/)).toBeInTheDocument();
});
it('F22-2: selected need changes the request action', async () => {
  state.post = post({
    positions: [need(), need({
      id: KEEPER,
      position_label: 'goalkeeper',
      pending_count: 1
    })]
  });
  const u = user();
  renderDetail();
  await loaded();
  expect(screen.getByRole('button', {
    name: 'Request Spot'
  })).toBeEnabled();
  await u.selectOptions(screen.getByRole('combobox', {
    name: 'Choose spot'
  }), KEEPER);
  expect(screen.getByRole('button', {
    name: 'Join Waitlist'
  })).toBeEnabled();
  await u.click(screen.getByRole('button', {
    name: 'Join Waitlist'
  }));
  await screen.findByText('Waitlisted');
  const call = vi.mocked(apiRequest).mock.calls.find(([p, o]) => o?.method === 'POST' && p.endsWith('/requests'));
  expect(JSON.parse(call[1].body).sub_post_position_id).toBe(KEEPER);
});
it('F22-10: device sharing receives this posts direct link', async () => {
  const share = vi.fn().mockResolvedValue(undefined);
  Object.defineProperty(navigator, 'share', {
    configurable: true,
    value: share
  });
  const u = user();
  renderDetail();
  await loaded();
  await u.click(screen.getByRole('button', {
    name: 'Share Post'
  }));
  expect(share).toHaveBeenCalledWith(expect.objectContaining({
    url: window.location.origin + PATH
  }));
});
it('F22-10: clipboard success copies the direct link and confirms it', async () => {
  Object.defineProperty(navigator, 'share', {
    configurable: true,
    value: undefined
  });
  const u = user();
  const copy = vi.spyOn(navigator.clipboard, 'writeText').mockResolvedValue();
  renderDetail();
  await loaded();
  await u.click(screen.getByRole('button', {
    name: 'Share Post'
  }));
  expect(copy).toHaveBeenCalledWith(window.location.origin + PATH);
  expect(await screen.findByRole('button', {
    name: 'Copied'
  })).toBeInTheDocument();
});
it.each(['missing', 'failed', 'cancelled'])('F22-10: %s sharing never claims a copy succeeded', async kind => {
  const u = user();
  Object.defineProperty(navigator, 'share', {
    configurable: true,
    value: kind === 'cancelled' ? vi.fn().mockRejectedValue(Object.assign(new Error('cancelled'), {
      name: 'AbortError'
    })) : undefined
  });
  if (kind === 'missing') Object.defineProperty(navigator, 'clipboard', {
    configurable: true,
    value: undefined
  });
  if (kind === 'failed') vi.spyOn(navigator.clipboard, 'writeText').mockRejectedValue(new Error('denied'));
  renderDetail();
  await loaded();
  await u.click(screen.getByRole('button', {
    name: 'Share Post'
  }));
  await act(async () => {});
  expect(screen.queryByRole('button', {
    name: 'Copied'
  })).not.toBeInTheDocument();
});
it('F22-10: Back returns to Need a Sub without changing a post', async () => {
  const u = user();
  const {
    router
  } = renderDetail();
  await loaded();
  await u.click(screen.getByRole('link', {
    name: '← Back'
  }));
  expect(router.state.location.pathname).toBe('/need-a-sub');
  expect(count(CREATE) + count(CANCEL_POST)).toBe(0);
});
it('F22-11, F22-25: inaccessible posts show no active actions', async () => {
  fakeApi({
    [DETAIL]: error('Need a Sub post not found.', 404)
  });
  renderDetail();
  expect(await screen.findByText("This post isn't available right now.")).toBeInTheDocument();
  expect(screen.queryByRole('button', {
    name: /Request Spot|Manage Requests|Open Chat/
  })).not.toBeInTheDocument();
});
it('F22-18: detail remains loading until its result arrives', async () => {
  const pending = deferred();
  fakeApi({
    [DETAIL]: pending.promise
  });
  renderDetail();
  expect(await screen.findByRole('status')).toHaveTextContent(/loading/i);
  await settle(pending, post());
  await loaded();
});
it('F22-18: a technical detail failure is an error rather than not found', async () => {
  fakeApi({
    [DETAIL]: error('Unable to load post.')
  });
  renderDetail();
  expect(await screen.findByRole('alert')).toHaveTextContent('Unable to load post.');
  expect(screen.queryByText('Post not found.')).not.toBeInTheDocument();
});
it('F22-22: authentication returns to a post that is still available', async () => {
  const {
    router
  } = renderDetail({
    pathname: PATH,
    state: {
      authReturn: true
    }
  });
  await loaded();
  expect(router.state.location.pathname).toBe(PATH);
  expect(router.state.location.state?.authReturn).toBeUndefined();
});
it('F22-22: unavailable authentication destination falls back without private detail', async () => {
  fakeApi({
    [DETAIL]: error('Need a Sub post not found.', 404)
  });
  const {
    router
  } = renderDetail({
    pathname: PATH,
    state: {
      authReturn: true
    }
  });
  await waitFor(() => expect(router.state.location.pathname).toBe('/games/browse'));
  expect(screen.queryByText('Bring a dark shirt.')).not.toBeInTheDocument();
});
it.each([['owner', -1], ['owner', 0], ['owner', 1], ['confirmed', -1], ['confirmed', 0], ['confirmed', 1]])('F22-24: %s retains ended detail only through the boundary (%s)', async (viewer, over) => {
  state.post = post({
    post_status: 'expired'
  });
  if (viewer === 'owner') owner();else state.mine = [request('confirmed')];
  vi.setSystemTime(new Date(Date.parse(state.post.ends_at) + 24 * 60 * 60 * 1000 + over));
  if (over > 0) fakeApi({
    [DETAIL]: error('Need a Sub post not found.', 404)
  });
  renderDetail();
  if (over > 0) expect(await screen.findByText("This post isn't available right now.")).toBeInTheDocument();else {
    await loaded();
    expect(screen.getByRole('button', {
      name: viewer === 'owner' ? 'Manage Requests' : 'Cancel Spot'
    })).toBeDisabled();
  }
});
it('F22-1: manage alias redirects to this posts detail', async () => {
  owner();
  const {
    router
  } = renderDetail(PATH + '/manage');
  await loaded();
  expect(router.state.location.pathname).toBe(PATH);
});
