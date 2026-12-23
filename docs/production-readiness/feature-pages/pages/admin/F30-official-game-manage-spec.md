# F30 — Official Game Manage

## 1. Existing Route(s)

- `/admin/official-games/:gameId`

## 2. Purpose

Official Game Manage is the staff control center for one official game. Staff
review the game, manage its host and roster, inspect bookings, waitlist, money,
chat, photos, and admin activity, and cancel the game when needed, without
bypassing booking, payment, credit, notification, or audit rules.

## 3. Functional Requirements

### 3.1. Summary and Header

The summary shows the title, date, time, duration, environment, format, player
group, skill level, price, roster count, and venue. The header offers **Back**,
**Edit game** (opens [Edit Official Game](F31-edit-official-game-spec.md), which owns
  the rules for edits after paid bookings), and
**Cancel game**. The page opens official games only; a community game ID or a
missing game shows a not-found error.

### 3.2. Overview

Shows status, host, address, neighborhood, roster count, players, and guests.

### 3.3. Roster and Adding Players

The roster has **Active** and **History** views. History labels each player who
left the roster with what happened: Removed (staff removed them), Dropped (they
left on time), Late drop (they left late), or Game cancelled (they were still on
the game when staff cancelled it).

Staff can search users by name or email and add one as a player. Search results
explain when a user cannot be added (already on roster, current host, game full,
game started, game cannot add players, or inactive user).

Staff can add an active user to an active official game that has not started and
is not full. The player is confirmed without payment, capacity updates, and the
player is notified. Assigning a host who is not on the roster adds them the same
way (section 3.4).

### 3.4. Host

Hosting is a role held by one confirmed player; it is not a separate booking.
A game has at most one host. A host can be assigned or removed only on an active,
published game before it starts. The host plays free:

- A confirmed player can become host with their existing spot, including when
  the game is full. If they paid for their own spot by card, game credit, or
  both, assigning them as host returns the eligible amount for that spot as game
  credit. Use the amount paid for their spot on the booking, limited to value
  still eligible to return. A spot that is free or already fully credited
  needs no new credit.
- Assign the host and issue any credit together. Keep the existing booking,
  paid amounts, guest spots, roster count, and game price. Record the credit
  against the booking and the host assignment. If issuing credit fails, the host
  assignment does not take effect.
- Removing or replacing a host keeps any credit already issued for their spot.
  Reassigning the same spot issues no duplicate credit, and later removal,
  withdrawal, or cancellation counts the host credit as booking value already
  returned. Any eligible guest value can still be returned.
- A user who is not on the roster is added as a player without payment and made
  host in one step, as section 3.3 describes. This is rejected when the game is
  full, and nothing changes.

Staff search users by name or email and assign one as host, with confirmation.
The confirmation explains when assigning the player gives them game credit for
their own spot. Search results explain when a user cannot become host (inactive
user, current host, spot not confirmed, game full for a user outside the roster,
game started, game cannot change hosts, or already hosting an overlapping
official game).

A person cannot host two official games whose times overlap. Games where one
ends when the other starts do not overlap, and there is no other limit on how
many games one person hosts. Host assignments and game-time edits made at the
same moment cannot get around this rule; see
[Edit Official Game, Section 4.8](F31-edit-official-game-spec.md#48-host-schedule-conflicts).

Staff can remove the current host designation with a required reason of up to
1,000 characters. Removing the host designation keeps the person on the roster.
On [Game Details](../player-facing/F16-game-details-spec.md#43-host-and-player-changes),
the host sees **Hosting** and adds guests and leaves like any confirmed player.
When the host leaves the game from Game Details or staff remove them as a player
(section 3.5), the host designation is cleared at the same time. The game
continues without a host until staff assign one; it is never cancelled or
reassigned automatically. Old and new hosts are notified of changes made by
someone else; other players are not notified.

Suspension does not remove a host designation or booking, and a host assignment
does not block suspension (see
[User Detail, Section 3.12](F40-user-detail-spec.md#312-suspended-player-experience)).
A suspended host is marked **Suspended** on this page. Staff who decide a
suspended host should not run the game remove the designation with the ordinary
action and reason; removing the person from the roster is a separate player
removal.

### 3.5. Removing Players

Staff can remove players only from an active, published game before it starts.
From the start time on, or once the game is cancelled, completed, expired, or
removed, the preview explains why the removal cannot proceed and offers no
confirmation, and a removal confirmed anyway is rejected with nothing changed.
Requests to leave follow section 3.6 instead.

Every removal starts with a preview that does not change anything. It shows the
affected booking and party, cash and credit impact, existing refunds, and the
removal outcome. For the current host, the preview also says the host
designation will be removed. When an automatic outcome is available, staff enter
a required reason of up to 1,000 characters and confirm. Removal requires recent
identity confirmation.

Depending on how the booking was paid, the outcome is remove only, release the
checkout hold, refund cash, restore credit, or refund cash and restore credit.
When the player already got part of the booking back, for example a removed
guest's card refund or game credit, the removal returns only what the booking
paid and has not had back: credit uses first, then card, and any rest as new
game credit.
Cases that cannot be handled automatically, such as active refunds or paid
guests needing manual allocation, cannot be executed from the preview. A
booking with a guest still in checkout cannot be removed until that checkout
ends. If the game changed after the preview, the removal is rejected before any
money moves.
Credits are handled before cash refunds. A failed refund or credit return
creates a [Money Issue](F50-money-issues-spec.md) instead of marking the booking
refunded or the credit returned. A refund Stripe has not confirmed yet is shown as
in progress with its amount, and does not need Money Issue review. Opening a spot can promote the waitlist. The
removed player, or the booking owner for a guest, is notified. Removing the
current host as a player also clears the host designation (section 3.4); they
get the removal notice instead of a host-removed notice, and any refund or
credit notice a removed player gets.

### 3.6. Changed-Game Removal Requests

Staff can review a player's request to leave after official-game details change,
including the player's chosen original-method refund or game credit, and process
the requested removal and chosen relief through an authorized workflow,
including after the usual cancellation cutoff. The booking stays confirmed until
processing, and the edit or the request alone never removes the player or issues
money. Each request belongs to the same game as the booking it asks to leave.

Players can ask until five minutes after the start
([Game Details, Section 4.2](../player-facing/F16-game-details-spec.md#42-joining-window)),
so staff can still process a request after the game starts, while the game is
active and published. Processing one after that five-minute window promotes no
one from the waitlist. Once the game is cancelled, completed, expired, or
removed, no request can be processed.

Processing, retries after a failure, and closing a request that is no
longer eligible follow
[Database Architecture, Section 3.4](../../../database-architecture.md#34-changed-official-game-removal-requests).
When the player has already left the game, a pending request, or one that failed
because game credit could not be returned, can only be closed, with a required
reason. Closing moves no money. A request cannot be processed while its booking
has a guest still in checkout, or a payment or refund still in progress, until
that finishes. This change-related path does not replace the ordinary cancellation,
facility-issue, or payment-error rules.

### 3.7. Bookings, Waitlist, and Money

- **Bookings:** each booking with its booking, payment, party, and timeline
  details.
- **Waitlist:** each entry with player, position, party, auto-charge and
  authorization state, and timeline.
- **Money:** the game's payments, refunds, credits, and credit usage, with links
  to [Payment Detail](F45-payment-detail-spec.md) and other money pages.

### 3.8. Chat, Photos, and Activity

- **Chat:** the chat summary and the chat moderation described in
  [Community Game Detail](F33-community-game-detail-spec.md#39-chat).
- **Photos:** the venue's primary and gallery photos.
- **Activity:** admin actions on this game with target, admin, and time.

### 3.9. Cancel Game

A cancellation preview shows the bookings, roster rows, and waitlist entries
affected; cash refunds, credit restorations, and credit releases; and the result
for each booking. The preview and the cancellation result show each booking's
payment status in readable words, for example "Requires Action". Staff enter a
required reason of up to 500 characters and confirm.

Only published, active games that have not started can be cancelled; otherwise
**Cancel game** is disabled with the reason. Cancellation requires recent identity
confirmation. Cancelling cancels the roster, waitlist, and bookings, refunds or
restores money according to the preview, archives the game chat, and notifies
affected players, including a player whose payment Stripe is still processing or
whose checkout is still waiting for card confirmation. If the cancellation impact has changed since the preview,
confirmation is rejected: the game stays active, no refunds or credits change,
and staff must refresh the preview before cancelling. If credits cannot be restored or released,
cancellation stops, the game stays active, and a Money Issue is created. A
refund that fails during cancellation creates a Money Issue for that refund. A
refund Stripe has not confirmed yet is shown as in progress with its amount, and
does not need Money Issue review. When a booking has a guest still in checkout,
cancelling releases the game credit held for that guest. A payment Stripe is
still processing is shown as still processing; if it succeeds, it is refunded
automatically, and it does not need Money Issue review.
Each unresolved refund or credit gets its own issue, as described in
[Money Issues](F50-money-issues-spec.md).
Players' refund and credit terms follow the
[Cancellation & Refunds Policy](../player-facing/F04-cancellation-refunds-policy-spec.md).

### 3.10. Recorded Viewing

Opening the Bookings, Waitlist, and Money tabs, and opening a removal,
cancellation, or change request preview, are recorded as sensitive admin views.
If a view cannot be recorded, its data is not shown and an error appears. Chat
viewing follows Community Game Detail. See [Admin Action Log](F27-admin-action-log-spec.md).

### 3.11. History Stays Available

Cancelled, completed, expired, and removed games remain viewable here for
history.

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
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open an active official game.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The summary and Overview show the game's details, and the header offers Back, Edit game, and Cancel game.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">2</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open a community game ID or a missing game on this page.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">A not-found error appears.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">3</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Return from a permitted official-game price edit after paid bookings.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The summary reflects the new game details, while existing bookings and their original paid amounts remain available for review.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">4</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open the Roster tab for a game with more roster rows than one page, and switch between Active and History.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Active shows the confirmed players and History shows each removed or cancelled row with its event and date; every row appears, and the roster, player, and guest counts include every row.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">5</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Search for an active user by name or email and add them as a player.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The search finds the user; the player is confirmed without payment, the roster count increases, and the player is notified.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">6</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Search for or add a user who is already on the roster, inactive, or the host, or search on or add to a game that is full, has started, or cannot add players.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The result explains why the user cannot be added, and adding is blocked with nothing changed.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">7</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Assign a confirmed roster player whose spot is free as host, then replace them.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The host changes, the old and new hosts are notified, and other players are not notified.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">8</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">A staff member assigns themselves as host, then removes their own designation.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">They get no host notice for either change.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">9</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Search for a host among users who are inactive, the current host, already hosting an overlapping official game, or waitlisted with no confirmed spot. Search on a game that is full, has started, or cannot change hosts.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Each blocked result explains its reason. On a full game, staff can still assign an eligible confirmed player who already has a spot, whether their spot was paid or free.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">10</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">In an unhosted paid game with 12 of 14 spots filled, select a confirmed player who paid by card, game credit, or both, and confirm the assignment. Also confirm with paid guests on the same booking, after a price edit, after a prior partial return, and when the game is full.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The player is eligible and confirmation explains the credit. The player becomes host and receives game credit for the remaining eligible value of their own booked spot. The booking, paid guest spots, roster count, and current game price stay the same. The credit is recorded with the assignment. No new charge or cash refund is made.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">11</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Assign as host a confirmed player whose own spot is free but whose guests paid, and a confirmed player in a free game.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Each becomes host. No credit is issued for a free spot or for paid guest spots, and the booking remains confirmed.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">12</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Assign as host a user who is not on the roster, on a game with an open spot and on a full game.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">With an open spot, the user is confirmed without payment and made host in one step; on the full game, assignment is rejected and nothing changes.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">13</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Assign a host to a game whose time overlaps another official game they host, to a game that starts when their other game ends, and to a game that overlaps only a cancelled game they hosted.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The overlapping assignment is rejected with the reason and the host is unchanged; the other two assignments succeed.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">14</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Assign the same person as host of two overlapping games at the same moment.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Only one assignment succeeds; the other is rejected with the overlap reason.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">15</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Assign or remove the host on a game that has started, or on one that is cancelled, completed, expired, or removed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The change is rejected with the reason, and the host is unchanged.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">16</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Remove the host designation with a reason, and try it without a reason or with a reason over 1,000 characters.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">With a reason, the game has no host and the person stays on the roster; a missing reason or one over 1,000 characters is not accepted.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">17</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open a game whose host is suspended, then remove the host designation with a reason.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The host is marked Suspended; after removal the game has no host, all bookings including the person's stay confirmed, and only the removed host is notified.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">18</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Suspend a user who hosts a future official game.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The suspension succeeds; the person stays host and their booking stays confirmed.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">19</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The host opens the game on Game Details, adds a guest, and then leaves.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Game Details shows Hosting with Edit Attendance; the guest goes through checkout like any player's guest; the leave follows the usual cancellation terms, the game has no host, and other players are not notified.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">20</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Preview and remove a player who paid by card, entering a reason and confirming identity.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The preview shows the booking and party, the cash refund, existing refunds, and the outcome, and changes nothing; confirming needs a reason of up to 1,000 characters; after confirming, the refund is created, the player is removed and notified, and the spot opens. Until Stripe confirms the refund, the result does not ask for Money Issue review.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">21</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Remove a player who paid with credit.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Credit is restored without a cash refund.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">22</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Remove a player who paid partly by card and partly with credit.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The credit is restored and the cash refunded, with the credit handled first.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">23</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Remove a player during a checkout hold.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The hold is released, any reserved credit is returned, and the player is notified.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">24</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Remove a player whose spot is free, and remove only a guest from a booking.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Nothing is refunded or restored for a free spot; a removed guest's booking owner is notified, and the rest of the booking stays confirmed.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">25</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Remove a player from a full game with a waitlist.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The opened spot can promote the waitlist.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Remove the current host as a player.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The preview says the host designation will also be removed; after confirming, the person is removed and gets the removal notice, not a host-removed notice, along with any refund or credit notice a removed player gets, and the game has no host.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">27</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Preview removal for a booking with an active refund, a payment still processing, or a paid guest needing allocation.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The preview shows that it cannot proceed automatically and offers no confirmation; a confirmation sent anyway is rejected with nothing changed.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">28</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Change the booking after previewing a removal, then confirm.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The removal is rejected before any refund or credit change.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">29</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Fail a refund or a credit return during a removal.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">A Money Issue is created; a failed refund leaves the booking not shown as fully refunded, and a failed credit return stops the removal without marking the credit returned.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">30</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Decline identity confirmation for a removal, or confirm without a recent sign-in.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Nothing changes.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">31</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Review players' requests to leave after changed official-game details no longer work, on a game with more requests than one page, and try to record a request under a game other than its booking's game.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Staff see every request for this game, and only this game's, with the confirmed booking and the player's original-method refund or game-credit choice; the request alone has not removed the player or moved money. A request under a game other than its booking's game is refused. A booking can have only one pending, processing, or retryable failed request. Completed and rejected requests remain in history.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">32</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Process the player's change-related removal and chosen relief after confirming identity, including after the usual cancellation cutoff.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The booking is removed through the authorized workflow and the selected refund or credit is provided when the corresponding request and removal are processed. For mixed payment, the original-method choice refunds eligible cash and restores eligible used credit. The credit choice issues the eligible amount once as game credit. Prior returns reduce the eligible amount, and remaining paid guests count toward it. The request completes only when removal and the selected relief are fulfilled. Processing is recorded without double payment or credit. Without staff authorization or recent identity confirmation, nothing changes.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">33</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Fail the refund or the credit return while processing a request, then retry. Also submit another processing attempt while the credit failure is being recorded.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The request is marked failed with a Money Issue, and no one is removed when the credit return failed. A retry completes the same request without double payment or credit. Recording an earlier failure cannot overwrite a successful retry or create an unresolved credit issue for a completed return.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">34</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Process or close a request whose player already left the game, including one that failed because game credit could not be returned.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The request cannot be processed and can only be closed with a reason; closing records the action and moves no money. A request that can still be processed cannot be closed.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">35</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open the Bookings, Waitlist, and Money tabs for a game with more records than one page.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Bookings show each booking with its booking, payment, party, and timeline details; Waitlist shows each entry with player, position, party, auto-charge and authorization state, and timeline; Money shows the payments, refunds, credits, and credit usage. Every record appears.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">36</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open the Money tab and select a payment, refund, credit grant, or credit usage.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Payment Detail opens for the payment, Refund Detail for the refund, and Credit Detail for the credit grant or the credit used.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">37</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open the Chat tab, filter and page through messages, open one, and mark reviewed, remove, and restore messages.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The summary shows the chat status and the visible, needs-review, and removed counts; messages, their full text, and each moderation action follow <a href="F33-community-game-detail-spec.md#39-chat">Community Game Detail</a>.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">38</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open the Photos tab for a game whose venue has a primary photo and gallery photos.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The primary photo and each gallery photo appear.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">39</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open the Activity tab after changes.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The host, roster, and cancellation actions appear, each with target, admin, and time, and older actions load page by page.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">40</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Preview and confirm cancellation with a reason, after confirming identity.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Bookings, roster, and waitlist are cancelled, refunds and credits follow the preview, chat is archived, and players are notified. Until Stripe confirms a refund, the result shows it as in progress with its amount and does not ask for Money Issue review.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">41</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Cancel a game with a booking that already got part of its paid value back.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The preview and the cancellation return only the value not yet returned, following the Cancellation &amp; Refunds Policy, and the booking's result shows only what this cancellation returns.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">42</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">After previewing cancellation, a change alters the cancellation impact (for example, a player joins); then confirm.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Confirmation is rejected. The page displays the error and a refreshed preview is required before another confirmation. The game stays active and no refunds or credits change.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">43</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Confirm cancellation without a reason, and enter a reason over 500 characters.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Cancellation cannot be confirmed without a reason, and input stops at 500 characters.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">44</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Decline identity confirmation for cancellation, or confirm without a recent sign-in.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Nothing changes.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">45</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open a game that has started, or is cancelled, completed, expired, or removed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Cancel game is disabled with the reason, and a cancellation is rejected with nothing changed.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">46</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Fail a refund during cancellation.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">A Money Issue is created for each failed refund and no booking is shown as fully refunded; the game is still cancelled.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">47</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Fail a credit restoration or release during cancellation.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Cancellation stops, the game stays active, and a credit Money Issue is created for each credit that could not be restored or released.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">48</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open the Bookings, Waitlist, and Money tabs, a removal preview, the cancellation preview, a change request's preview, and the chat messages.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Each view is recorded as a sensitive admin view before its data is shown.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">49</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open a tab, preview, chat message list, or a message's full text when its admin view cannot be recorded.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Its data is not shown and an error appears.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open a cancelled, completed, expired, or removed game with existing records, then open each tab.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The game and the existing content in its Roster, Bookings, Waitlist, Money, Chat, Photos, and Activity tabs remain viewable, not merely the tab buttons.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">51</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Edit a hosted game's time so it overlaps another game hosted by the same person, then edit it to end exactly when that game starts.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The overlapping edit is rejected and leaves the game unchanged; the back-to-back edit succeeds.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">52</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Edit a hosted game's time while assigning that same person as host of another game in the edited time slot.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Only one request succeeds, and the person never hosts two overlapping games.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">53</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">An active administrator removes themselves as a player, removes a guest from their own booking, or removes themselves as the current host and player.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The removed player or guest's booking owner receives the applicable removal notice even when they performed the action. Removing the host as a player clears the host designation and sends only the player-removal notice, not a second host-role notice.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">54</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">An active administrator adds themselves as a player, or assigns themselves as host when they are not yet on the roster.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The administrator is confirmed without payment and receives the player-added notice in either path. A self-assignment sends no host-role notice, as scenario 8 requires.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">55</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">An active administrator who is the confirmed host cancels their own published official game before it starts.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The game is cancelled, and the administrator receives the game-cancelled player notice because their confirmed place was affected.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">56</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Staff confirm the same paid-player assignment concurrently, or remove or replace a credited host and then assign that player again on the same booking.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">There is only one credit for the player's spot. Role changes keep the booking and previously issued credit intact.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">57</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">While confirming a paid player's host assignment, saving the credit fails or the assignment fails after the credit was prepared.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The assignment reports an error. The current host or unassigned state, bookings, payments, and roster stay as they were. No credit, successful action, or host change notice is recorded.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">58</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">After staff credit a host's own spot, the player withdraws under the usual policy, staff remove their party or process an eligible changed-game request, or staff cancel the game. Try with and without a paid guest.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The host's spot is not paid back again. Any value still eligible on the booking, including a paid guest's spot, is returned under the applicable workflow. On Game Details, a fully credited solo host leaves without a refund-or-credit choice.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">59</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">A confirmed player paid for their spot and is adding a guest who is still in checkout, with game credit held for the guest. Staff try to remove the player, try to process the player's change-related removal request, and cancel the game.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The removal and the request processing cannot proceed until the guest's checkout ends, and nothing changes. Cancelling releases the credit held for the guest, along with returning the player's paid value.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">60</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Cancel a game while a player's payment is still processing at Stripe.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The game is cancelled. The booking's result shows the payment as still processing, to be refunded automatically if it succeeds, and does not ask for Money Issue review. When Stripe later reports the payment succeeded, the refund is created automatically and no Money Issue is created.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">61</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Assign as host a confirmed player whose own spot was already fully credited in another way.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Search and confirmation do not offer game credit for the spot, the player becomes host, and no new credit is issued.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">62</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">A removal or a cancellation stopped because game credit could not be returned. Staff try again, and it succeeds.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The removal or cancellation completes, and its result does not ask for Money Issue review because of the earlier failure.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">63</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Remove a player who already got part of their booking back: in Game Details, as a card refund, game credit, or restored credit for a removed guest, or as game credit staff issued for the booking's payment.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The preview offers an automatic outcome for only what the booking paid and has not had back, and confirming returns just that amount, credit first, with no Money Issue.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">64</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Preview and confirm a player's removal just before the game starts, at its start, and after it, including with a preview opened before the start. Try the same on a game that is cancelled, completed, expired, or removed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Before the start, the removal goes through. From the start time on, or once the game is no longer active, the preview gives the reason and offers no confirmation, and a removal confirmed anyway is rejected with nothing changed.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">65</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Process a player's request to leave after the game has started, with a player on the waitlist, and on a game that is cancelled, completed, expired, or removed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">After the start, while the game is active, the player is removed and gets the relief they chose; more than five minutes after the start, no one is promoted from the waitlist. Once the game is no longer active, the preview gives the reason and the request cannot be processed; no one is removed and no money moves.</td>
    </tr>
  </tbody>
</table>

## 5. Open Items to Resolve

**None**.
