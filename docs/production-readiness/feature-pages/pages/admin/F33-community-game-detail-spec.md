# F33 — Community Game Detail

## 1. Existing Route(s)

- `/admin/community-games/:gameId`

## 2. Purpose

Community Game Detail lets staff investigate one user-hosted community game and
apply moderation when needed. Staff can review the listing, host, roster,
host payment information, publish fee, review flags, chat, and admin history,
then hide, pause, restore, or cancel the game. Community games stay
host-run; this page does not turn them into Pickup Lane-managed games.

## 3. Functional Requirements

### 3.1. Overview

The **Overview** tab shows the game status, host and host eligibility, address,
neighborhood, registered players, guests, waitlisted players, host payment
methods, and the host publish fee when one exists. The page opens community
games only; an official game ID shows a not-found error.

### 3.2. Enforcement

The **Enforcement** tab shows the current state: public visibility, joining,
game status, payment information state, review status, publish fee, and, when
hidden, the hidden date and reason. It offers only the actions that apply to
the current state, described in sections 3.3 to 3.8.

Each action requires a reason of up to 100 characters. The backend enforces
each change; it is not only hidden in the interface. Repeating the same action
does not apply it twice. If the game changed after the page loaded, an action
can be rejected; the page reloads the current state.

The host receives a notice when the game is hidden, restored, paused, resumed,
cancelled, or has its payment information hidden or restored.

Hiding, pausing, cancelling, or hiding payment information on a game with an
open content-moderation case links the action to that case, as described in
[Review Case Detail](F38-review-case-detail-spec.md).

### 3.3. Hide and Restore the Game

**Hide game** removes the game from player-facing views, and **Restore game**
returns it. Hiding can be undone. Hide and restore are unavailable for
cancelled or removed games. A hidden game is unavailable to unrelated visitors
as described in [Game Details](../player-facing/F16-game-details-spec.md).

### 3.4. Pause and Resume Joining

**Pause joining** stops new joins and guest changes, and **Resume joining**
allows them again. Pausing can be undone. Pause and resume are available only
for active games.

Paused joining removes the game from
[Browse Games](../player-facing/F15-browse-games-spec.md) until joining
resumes. The game stays publicly visible, so its Game Details link still opens
with the paused status, shown as **Joining Temporarily Paused**, and no Join or
Add Guest actions; existing players can still view their bookings and leave.
Resuming restores eligible joining actions.

### 3.5. Hide and Restore Payment Information

**Hide payment info** hides the host's payment instructions on player-facing
pages, and **Restore payment info** shows them again. Hiding can be undone.
Hide payment info is offered only when the host has payment instructions that
are not already hidden. Hidden payment instructions do not appear to players.

### 3.6. Review Flags

**Flag for review** creates an internal review flag. A game can have only one
open review flag.

The tab lists **Review Flags** with their status and resolution. An open flag
can be resolved as **Handled externally**, **No action needed**,
**Duplicate flag**, or **Invalid flag**, with a reason. Creating or resolving a
flag does not change the game. Review flags and review cases do not notify
anyone.

### 3.7. Cancel Game

**Cancel game** cancels the game permanently; cancellation cannot be undone. It
is available only for an active, published game before it starts, and requires
recent identity confirmation. Cancellation notifies participants through the
normal game cancellation process. Cancelling closes an open content-moderation
case automatically.

Players' payments for community games are arranged with the host off the app,
so cancellation does not refund or credit players. Any payment dispute or
refund remains between the players and the original organizer; Pickup Lane
does not process or guarantee it. Cancellation notices for community games
state this responsibility. See the
[Cancellation & Refunds Policy](../player-facing/F04-cancellation-refunds-policy-spec.md).

Cancelling also records what happens to the host's publish fee:

- If a fee was paid: **Manual review** (default), **Refund publish fee**,
  **Credit future publish**, or **Forfeit fee**.
- If no fee was paid: **No fee charged** (default) or **Manual review**.

The publish-fee outcome is a separate admin decision; **Manual review** leaves
money follow-up pending so urgent enforcement is not blocked. The outcome is
recorded after the cancellation and appears in
[Financial Outcome Detail](F52-financial-outcome-detail-spec.md). If the
cancellation succeeds but the outcome cannot be recorded, the game stays
cancelled and the page reports that the outcome failed.

### 3.8. Remove Suspended Host

When the host's account is suspended, **Remove suspended host** explicitly
removes the host for safety or serious misconduct. Removing the host cancels
the game; there is no replacement-host workflow, and no replacement host is
assigned. Every registered player receives a cancellation notice through the
normal game cancellation process. A game cancelled by removing its suspended
host follows the same rules as **Cancel game** (section 3.7).

Suspension alone does not cancel or change the community game, its host, or
its player bookings. The suspended-account rules are owned by
[User Detail](F40-user-detail-spec.md#312-suspended-player-experience).

### 3.9. Chat

The **Chat** tab lets staff moderate the game chat:

- Filter messages by **All messages**, **Needs review**, or **Removed**, 20 at a
  time, with previous and next pages.
- Each message shows its sender, a short excerpt, and any flags.
- Opening a message shows its full text, visibility, review status, and flags.
- **Mark reviewed** clears a message that needs review. Only messages that need
  review can be marked reviewed.
- **Remove** hides a message from the chat, with a required reason. Removing a
  message marks it reviewed and removes it for chat participants; unread chat
  counts are recalculated without it.
- **Restore** returns a message that an admin removed, with a required reason.
  Only messages removed by an admin can be restored.

[Need a Sub Post (Admin)](F35-need-a-sub-post-detail-spec.md) and
[Official Game Manage](F30-official-game-manage-spec.md) use this same chat moderation.

### 3.10. Audit

The **Audit** tab lists admin actions on this game with the action, reason,
admin, and date, a page at a time.

### 3.11. Recorded Viewing

Opening this page, viewing chat messages, and opening a message's full text are
recorded as sensitive admin views. See [Admin Action Log](F27-admin-action-log-spec.md).

## 4. Tests & Edge Cases

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 3rem; text-align: center;">#</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 40%; text-align: left;">Scenario</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Expected result</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">1</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open an active community game.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The Overview shows host, roster counts, payment methods, and publish fee when present.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">2</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open an official game ID on this page.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">A not-found error appears.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">3</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Submit any action without a reason, or with more than 100 characters.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The action cannot be submitted.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">4</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Act after another admin changed the game.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The action is rejected or reconciled and the page shows the current state.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">5</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Submit the same action twice.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">It is applied and audited once.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">6</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Hide a game that has an open content-moderation case.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The case timeline shows the linked action.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">7</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Hide the game with a reason.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">It disappears from player-facing views, the host is notified, and Restore game becomes available.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">8</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Restore a hidden game.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">It returns to player-facing views and the host is notified.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">9</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open a game that has started, or is cancelled or removed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Cancel game is not offered; hide and restore are unavailable for cancelled or removed games.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">10</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Pause joining, then resume it.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">While paused, the game is absent from Browse but its direct Game Details link shows Joining Temporarily Paused without Join or Add Guest; existing players can view bookings and leave, and bypassed new participation is rejected. After resume, it returns to Browse and eligible joining actions return. The host is notified each time.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">11</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open the Enforcement tab for a game that is not active, such as a cancelled or removed game.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Pause joining and Resume joining are not offered.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">12</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Hide and restore payment information.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Players stop seeing, then see again, the host's payment instructions.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">13</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Hide payment information that is already hidden, or when the host has none.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Hide payment info is not offered.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">14</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Flag the game for review, then resolve the flag.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The flag appears as open, then as resolved with its outcome; the game itself is unchanged, and no one is notified.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">15</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Flag a game that already has an open flag.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Flag for review is not offered and a duplicate flag is rejected.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">16</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Cancel a game whose host paid the publish fee, choosing Refund publish fee, after confirming identity.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The game is cancelled, host and participants are notified, and a refund outcome is recorded.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">17</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Cancel a game with no publish fee.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The default No fee charged outcome is recorded with the cancellation.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">18</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Cancel a game whose host paid the publish fee, keeping the default outcome.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The game is cancelled and a Manual review outcome is recorded, leaving the money follow-up pending.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">19</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Cancel a game whose players paid the host off the app.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">No refund or game credit is issued to players, and their cancellation notices state that payment disputes and refunds remain between the players and the original organizer.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">20</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Cancel a game that has an open content-moderation case.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The cancellation is linked to the case, and the case closes.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">21</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Decline identity confirmation when cancelling.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The game is not cancelled.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">22</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Cancel successfully but fail to record the publish-fee outcome.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The game stays cancelled and the page reports that the outcome failed.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">23</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open the Enforcement tab for a game whose host is not suspended.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Remove suspended host is not offered.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">24</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Explicitly remove a suspended community-game host for safety or serious misconduct, with a reason.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The game is cancelled, no replacement host is offered or assigned, and the action is recorded in the Audit tab.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">25</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Check registered players after removing a suspended host.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Every registered player receives a cancellation notice stating that payment disputes and refunds remain between the players and the original organizer; Pickup Lane issues no refund or credit.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Suspend a community-game host without removing them.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The game's host, status, and player bookings are unchanged, and no cancellation notice is sent.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">27</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Filter chat by Needs review, open a message, and mark it reviewed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The full text appears, and the message no longer needs review.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">28</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open a chat message that does not need review.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Mark reviewed is not offered.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">29</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Remove a chat message with a reason, then restore it.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Participants stop seeing it, it is marked reviewed, and unread chat counts no longer include it; after it is restored, participants see it again.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">30</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open a removed message that was not removed by an admin, such as one its sender deleted.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Restore is not offered for that message.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">31</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open chat with more than 20 messages in the selected filter.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Messages show 20 at a time, and previous and next pages reach every message.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">32</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open the Audit tab.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Recent admin actions on the game appear with action, reason, admin, and date.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">33</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open the Audit tab for a game with more admin actions than one page.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Actions load a page at a time, and every action can be reached.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">34</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open the page, view chat messages, and open a message's full text.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Each is recorded as a sensitive admin view.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">35</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open the page when the admin view cannot be recorded.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Game details are not shown and an error appears.</td>
    </tr>
  </tbody>
</table>

## 5. Open Items to Resolve

- **Remove suspended host — implementation gap:** Section 3.8's **Remove suspended host** action is not built; the page's enforcement requests cover hide, restore, pause, resume, payment information, cancel, and flag for review only. Evidence: `backend/routes/admin_community_routes.py:239-380`. Game Details (F16) scenario 28 waits on it (`docs/feature-notes/followups.md`).
- **Sender-deleted message example — not a planned feature:** Scenario 24's example, a message "its sender deleted", describes something players cannot do; game chat has no way for a sender to delete a message, and only staff remove messages. Drop the example and keep the scenario as a removed message that staff did not remove. Evidence: `backend/services/chat_moderation_admin_service.py:895` is the only place a removal source is set.
