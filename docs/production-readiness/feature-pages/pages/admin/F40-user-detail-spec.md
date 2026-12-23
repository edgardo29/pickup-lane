# F40 — User Detail

## 1. Existing Route(s)

- `/admin/users/:userId`

## 2. Purpose

User Detail gives staff a support view of one account: who the user is, the
account's current state, recent game and Need a Sub activity, and past admin
actions. It is also where authorized staff manage administrator access,
suspend or restore the account, restrict or restore hosting, investigate
account-deletion failures, and delete the account through guarded steps.

## 3. Functional Requirements

### 3.1. User Summary and Account State

- **User Summary:** full name, email, email verification status, role,
  member-since date, and a short user ID.
- **Account State:** account status, hosting status, and deletion status.

The page title is the user's name. **Back** returns to
[User Directory](F39-user-directory-spec.md), and **User Money** opens the account in
[User Money](F43-user-money-spec.md).

A deleted account's page shows its remaining history with personal details
removed. Game activity excludes deleted games.

Money ledgers, saved-card details, sign-in provider identifiers, full birth
dates, and private settings are not shown. Money support belongs to
[User Money](F43-user-money-spec.md).

### 3.2. Accountability Summary

Counts of games played, games hosted, no-shows, late cancellations, and host
cancellations.

### 3.3. Activity Previews

- **Game Activity** shows the five most relevant games with location, date and
  game type, the user's role (player or host), and outcome.
- **Need a Sub Activity** shows the five most relevant posts created and
  requests made, with location, date, type, status, and subs needed or post
  status when relevant.

Rows open the game or post's admin page. **View all** opens
[User Game Activity](F41-user-game-activity-spec.md) or
[User Need a Sub Activity](F42-user-need-a-sub-activity-spec.md).

### 3.4. Admin Actions and Account Controls

This section lists up to 50 recent admin actions on the account with the action,
reason, admin, and time. It also holds the available account controls:

- **Suspend account** for an active account, or **Unsuspend account** for a
  suspended account.
- **Restrict hosting** for an eligible host, or **Restore hosting** for a
  restricted host.
- **Delete account**.
- **Grant administrator access** or **Revoke administrator access**, for an
  administrator authorized to manage access.

Account-state and access-management controls are unavailable for deleted or
pending-deletion accounts; deletion-failure follow-up remains available when
there is a recorded issue.

Account status, hosting status, and role are independent; sections 3.5 to 3.10
state what each control leaves unchanged.

Every account control requires recent identity confirmation and a reason.
Suspension, hosting restriction, and deletion use a preview; if the account's
situation changed after the preview, the change is rejected and must be
previewed again. A blocked suspension or deletion is not applied. Repeating the
same request does not apply the change twice. Each completed change is recorded
in the [Admin Action Log](F27-admin-action-log-spec.md).

### 3.5. Suspend Account

A preview shows the current account state and any future official games the
user is assigned to host. The last active admin cannot be suspended. An
official host assignment does not block suspension; those assignments remain
in place after suspension. Staff enter a required reason of up to 500
characters and confirm.

Suspension creates an account notice. The suspension notice must be readable
in the dedicated restricted-account experience while the user is suspended,
without depending on access to [Inbox](../player-facing/F25-inbox-spec.md). The
access rules are in section 3.12.

If an admin suspends their own account, they lose workspace access and return
to [Admin Sign In](F26-admin-sign-in-spec.md).

### 3.6. Unsuspend Account

Staff enter a required reason of up to 500 characters and confirm. The account
returns to active. Unsuspending does not restore hosting. Unsuspension creates
an account notice.

### 3.7. Restrict Hosting

A preview shows the number of future community games the user hosts. Staff enter
a required reason of up to 500 characters and confirm. The user can no longer
publish new community games.

Restricting hosting only blocks new community game publication. It does not
cancel or change games the user already hosts, and it does not suspend the
account. Hosting can be restricted only from eligible. Hosting restriction
creates an account notice.

### 3.8. Restore Hosting

Staff enter a required reason of up to 500 characters and confirm. Hosting
returns to eligible. Hosting can be restored only from restricted. Restoring
hosting does not unsuspend the account. Hosting restoration creates an account
notice.

### 3.9. Delete Account

A preview lists blockers and the account's impact: future bookings, roster
spots, guests, waitlist entries, Need a Sub posts and requests, payments,
refunds, credits, saved cards, and open support flags. These block deletion:

- The account is the last active admin.
- The user is assigned as host of a future official game, until that
  assignment is removed from
  [Official Game Manage](F30-official-game-manage-spec.md).

When nothing blocks deletion, staff enter a required reason of up to 500
characters, type **DELETE**, and confirm.

Deletion removes the user's sign-in identity, detaches saved cards, cancels or
cleans up the user's future bookings, roster spots, guests, waitlist entries,
hosted community games, and Need a Sub posts and requests, and removes personal
details from the account. The account ends as deleted and not eligible to host.
If cleanup fails partway, the failure is recorded as a support flag rather than
silently ignored. Its follow-up belongs on this page, as described in
section 3.11.

If an admin deletes their own account, they are signed out.

### 3.10. Administrator Access

Only the platform owner or an administrator expressly authorized for access
management may grant or revoke another account's administrator access from
this page; the backend enforces that distinction, even when the caller is
otherwise an admin. A community organizer who has admin access does not gain
access-management authority by default. The last person who can manage
administrator access cannot lose that authority.

The page shows the current access state and requires confirmation before a
change. Granting or revoking administrator access changes only the account's
administrative access. The completed change is recorded in
[Admin Action Log](F27-admin-action-log-spec.md). No additional role type is
assumed for the owner or access-management authority.

### 3.11. Account-Deletion Follow-Up

When deletion cleanup has a partial failure, this page shows the available
failed-operation information, when it occurred, and whether follow-up remains
open. Only an authorized administrator can mark the failure reviewed or
resolved after investigating it; the backend enforces this. A resolution
records the investigation result and does not erase the original failure.

A deletion failure remains visible after review or resolution, with the
available cleanup context, failure time, resolution decision, actor, and time.
The failure record and action history remain available for accountability; no
separate support dashboard is needed.

### 3.12. Suspended Player Experience

A suspended player may authenticate and reach the dedicated
`/account-suspended` **Account Suspended** experience explaining the
restrictions and showing the suspension notice.
Suspension alone does not cancel existing bookings, hosted games, or Need a Sub
posts and requests. The player may view and fulfill previously accepted
commitments, manage games already hosted and existing Need a Sub arrangements,
or withdraw from commitments. They may not create a game or post, register for
an additional game, add guests, or initiate new participation. Staff may
explicitly revoke existing participation for safety or serious misconduct
through the relevant management workflow. Related player pages apply these
rules to their own actions.

Staff may explicitly remove a suspended host from an existing game for safety
or serious misconduct:

- **Official game:** staff remove the host designation with the ordinary
  action and a reason. The game continues without a host until staff assign
  one, the person stays on the roster unless separately removed as a player, and
  only the removed host is notified. This action belongs to
  [Official Game Manage, Section 3.4](F30-official-game-manage-spec.md#34-host).
- **Community game:** removing the host cancels the game, and every registered
  player receives a cancellation notice. There is no replacement host. Payment
  disputes and refunds remain between the players and the original organizer.
  This action belongs to [Community Game Detail](F33-community-game-detail-spec.md#38-remove-suspended-host).

Suspension itself does not trigger either action, remove a host designation,
cancel a hosted game, or cancel existing player bookings.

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
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open an active user's detail.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Summary, account state, accountability counts, activity previews, and admin actions appear; no money ledger, saved-card details, sign-in provider identifiers, full birth date, or private settings appear.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">2</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Select Back, then User Money.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Back returns to User Directory, and User Money opens the account in User Money.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">3</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">View a deleted account.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">No account controls appear and personal details are removed.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">4</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">View a user whose game activity includes a deleted game.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The deleted game does not appear in Game Activity.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">5</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open a user that does not exist.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">A not-found error appears.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">6</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Select a game or Need a Sub activity row.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The matching official game, community game, post, or request admin page opens.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">7</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Select View all in each activity section.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The matching full activity page opens.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">8</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open a user with more than five games and more than five Need a Sub posts or requests.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Each preview shows five rows, and View all opens the full list.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">9</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open a user with more than 50 admin actions.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Admin Actions shows the 50 most recent actions.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">10</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">View an account pending deletion that has a recorded deletion failure.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">No account-state or access-management control appears, and the deletion-failure follow-up is available.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">11</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Change the user's situation after previewing, then confirm.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The change is rejected without being applied and must be previewed again.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">12</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Submit any control without a reason, or delete without typing DELETE.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Confirmation stays unavailable.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">13</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Decline or fail identity confirmation.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">No change is made.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">14</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Submit the same change twice.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">It is applied and recorded only once.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">15</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Suspend an active account with a reason after confirming identity.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The account becomes suspended, an account notice is created for the user, and the action appears in Admin Actions.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">16</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Unsuspend a suspended account.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The account becomes active and an account notice is created for the user; hosting status is unchanged.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">17</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Try to suspend or delete the last active admin.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The preview reports the blocker and the action cannot be completed.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">18</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Suspend a future official game host.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The preview lists the assignments without blocking suspension; after confirmation, the account is suspended and the games, host assignments, and player bookings remain unchanged.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">19</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Suspend your own admin account.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">You are returned to Admin Sign In.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">20</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Restrict an eligible host who has future community games.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The preview shows the future game count; after confirming, hosting is restricted, the games remain, the account status is unchanged, and the user is notified.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">21</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Restore a restricted host.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Hosting becomes eligible and an account notice is created for the user; account status is unchanged.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">22</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">View a user whose hosting is not eligible.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">No hosting control is offered.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">23</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Delete an account with future bookings and a Need a Sub post.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The preview shows the impact; after typing DELETE and confirming, the account is deleted, its future activity is cancelled, and personal details are removed.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">24</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Try to delete a future official game host.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The preview lists the assignments and deletion cannot complete until they are removed.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">25</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Delete your own account.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">You are signed out.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Fail account cleanup during deletion.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">A partial-failure support flag is recorded and the deletion is not reported as clean.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">27</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Grant or revoke administrator access as the platform owner or an expressly authorized administrator.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Confirmation is required; only the requested access changes, and the completed change appears in Admin Actions and Admin Action Log.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">28</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Attempt to change admin access as a community organizer with admin access but no access-management authorization.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The control is unavailable and a bypassed request is rejected by the backend without changing access or recording a successful action.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">29</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Attempt to remove the last person authorized to manage administrator access.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The change is blocked by the backend and the account retains access-management authority.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">30</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open an account with a partial deletion failure.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Available failed-cleanup details, occurrence time, and outstanding follow-up state appear on User Detail even if deletion completed in part.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">31</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Mark a deletion failure reviewed or resolved after investigation.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Only an authorized administrator can do so; the failure remains in history with the decision, actor, and time, and the follow-up state updates.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">32</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Try to resolve a deletion failure without authorization or after its state changes.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The backend rejects the action; no false resolution is shown and the current failure state remains available.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">33</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Suspend a player and inspect their restricted account experience.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The player can authenticate and reach <code>/account-suspended</code>, sees the suspension notice and restrictions there even if Inbox is unavailable, and the account's existing commitments are not automatically cancelled.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">34</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Attempt a new game, Need a Sub post, game registration, guest addition, or new request while suspended.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Each new-participation action is unavailable or rejected without creating a game, post, booking, guest, or request.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">35</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open an existing booking, hosted game, or Need a Sub arrangement while suspended.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The existing commitment remains accessible for permitted fulfillment, management, or withdrawal; suspension alone changes none of its status.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">36</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Explicitly revoke a suspended player's existing non-host participation for safety or serious misconduct.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Only the selected participation is changed by the authorized admin action; suspension alone has not performed that revocation.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">37</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Suspend a user who hosts a future community game, then explicitly remove them as its host from Community Game Detail.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Suspension leaves the game active with its bookings; the explicit removal cancels the game, assigns no replacement host, and sends every registered player a cancellation notice.</td>
    </tr>
  </tbody>
</table>

## 5. Open Items to Resolve

- **Official host assignment blocks suspension — implementation gap:** Section 3.5 says an official host assignment does not block suspension, but the suspension preview still lists `future_official_host` as a blocking reason. Evidence: `backend/services/admin_user_account_service.py:147-148`; tracked for F30 in `docs/feature-notes/followups.md`.
- **Access-management authority — unresolved decision and implementation gap:** Section 3.10 limits administrator access changes to the platform owner or an expressly authorized administrator, but how that authority is represented is not defined, and the role change accepts any administrator who recently confirmed their identity. Evidence: `backend/routes/admin_user_routes.py:185-201`; `backend/services/admin_user_role_service.py:181`.
- **Account-deletion follow-up — implementation gap:** Section 3.11's deletion-failure follow-up is not built: the page shows no partial deletion failure, and there is no request to mark one reviewed or resolved. Evidence: `frontend/src/pages/admin/users/AdminUserPage.jsx`; `backend/routes/admin_user_routes.py`.
