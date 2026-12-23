# F50 — Money Issues

## 1. Existing Route(s)

- `/admin/money/issues`

The page accepts `status` and `user_id` in its link, for example from
[User Money](F43-user-money-spec.md).

## 2. Purpose

Money Issues is the staff queue for refunds and credit returns that Pickup Lane
could not complete or verify without staff review. Staff find an issue here and
work it on [Money Issue Detail](F51-money-issue-detail-spec.md). It is not a payment
ledger or a general support inbox.

## 3. Functional Requirements

### 3.1. Status Views and Ordering

Staff switch between three status views:

- **Open:** issues still needing staff attention (default).
- **Resolved:** issues staff have closed.
- **All:** every issue.

Open lists the oldest detected issues first. Resolved lists the most recently
resolved first. All lists the most recent activity first.

### 3.2. Search and Filter

Staff can search by issue ID, operation key, user name, or user email, and filter
by issue type:

- Refund missing Stripe reference
- Refund processing overdue
- Refund failed
- Refund cancelled
- Refund outcome unknown
- Credit restore failed
- Credit release failed

**Search** applies the search and filter. A user filter opened from another page
appears as a removable chip.

Search looks up issues by their identifiers or by user. It does not search
amounts, games, venues, or event history; related records are reached from
Payments, Refunds, Credits, or User Money.

### 3.3. Issue Rows

Each row shows the problem, affected amount, origin workflow, user, game or
record context, recommended action, and latest activity time. Selecting a row
opens Money Issue Detail.

### 3.4. Load More

Issues load in batches of 50. **Load More** adds the next batch.

### 3.5. What Creates an Issue

Issues are created automatically when a refund fails, is cancelled, cannot be
sent because the Stripe charge reference is missing, stays processing too long,
or has an unknown outcome, and when restoring or releasing game credit fails.
Successful refunds and credit movements never create issues. Official game
cancellation creates one issue per unresolved refund or credit, not a combined
issue.

Each refund or credit movement has at most one issue. If a resolved problem
happens again, the same issue reopens instead of creating a new one.

### 3.6. Recorded Viewing

Issue rows are recorded as sensitive admin views when shown. See
[Admin Action Log](F27-admin-action-log-spec.md).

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
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open Money Issues.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open issues appear, oldest detected first, each with its problem, affected amount, origin workflow, user, game or record context, recommended action, and latest activity time.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">2</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Switch to Resolved and All.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Resolved shows the most recently resolved first; All shows the most recent activity first.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">3</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Filter by each issue type.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Only issues of that type appear.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">4</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Search by issue ID, operation key, user name, and user email.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The matching issues appear.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">5</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open the page from User Money's open-issue link.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Only that user's open issues appear, and the user filter shows as a removable chip.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">6</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Remove the user chip.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Issues for all users appear.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">7</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Search for a game title or amount.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">No broad text match is performed.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">8</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Apply filters with no matches.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">"No money issues found" appears.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">9</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Select an issue row.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Money Issue Detail opens for that issue.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">10</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Load more than 50 issues.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The next issues append without duplicates.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">11</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Fail the first load or Load More.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">An error appears; loaded rows stay visible after a Load More failure.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">12</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">A refund or a game credit restore or release succeeds.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">No money issue is created.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">13</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Fail a refund during an official game cancellation.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">One open Refund failed issue appears for that refund.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">14</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">A refund is cancelled, cannot be sent because its Stripe charge reference is missing, stays processing too long, or has an unknown outcome; or restoring or releasing game credit fails.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">One open issue of the matching type appears for that refund or credit movement.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">15</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">An official game cancellation leaves more than one refund or credit unresolved.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Each unresolved refund or credit has its own issue; no combined issue is created.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">16</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The same refund fails again after its issue was resolved.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The existing issue reopens; no second issue is created.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">17</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open Money Issues with issues to show.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Each shown issue row is recorded as a sensitive admin view.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">18</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open the page when the admin view cannot be recorded.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Issue rows are not shown and an error appears.</td>
    </tr>
  </tbody>
</table>

## 5. Open Items to Resolve

**None**.
