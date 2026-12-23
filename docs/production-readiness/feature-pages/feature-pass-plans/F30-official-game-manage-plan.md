# F30 — Official Game Manage Feature Pass Plan

**Page specification:** `docs/production-readiness/feature-pages/pages/admin/F30-official-game-manage-spec.md`

## 1. Work groups

Each row is one test case: one distinct expected result of one page specification scenario.

- **Test #**: the row's number, counted separately for backend and frontend rows across the whole plan.
- **Scenario**: the page specification scenario the case comes from (`F13 - Scenario 9`), with any other pages whose shared functionality it verifies (`F13 - Scenario 9 (shared with F16)`).
- **Expected result** describes the conditions, the action, and what should happen.
- **Requirements**: the requirements this case helps prove.
- **Test** points directly to the verified test.
- **Failure check** describes what to break on purpose.
- **File broken** lists the files changed for each completed check, or "—" when the test failed on the previous implementation. Use the same numbers as in Failure check for multiple checks.

Unless a row says otherwise, "the game" is an active, published official game starting two days from now, and "staff" is an active administrator who signed in recently.

### Group 1 — Game, summary, and ledgers

**Requirements:**

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">#</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Spec section</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Requirement</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">In the code?</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 30%; text-align: left;">What's missing</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R1</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.1</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The summary shows the title, date, time, duration, environment, format, player group, skill level, price, roster count, and venue</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R2</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.1</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The header offers <b>Back</b>, <b>Edit game</b> (opens Edit Official Game), and <b>Cancel game</b></td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R3</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.2</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The Overview shows status, host, address, neighborhood, roster count, players, and guests</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R12</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.3</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The roster has <b>Active</b> and <b>History</b> views</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R54</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.3</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">History labels each player who left the roster with what happened: <b>Removed</b> (staff removed them), <b>Dropped</b> (they left on time), <b>Late drop</b> (they left late), or <b>Game cancelled</b> (they were still on the game when staff cancelled it)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R27</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.7</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The Bookings tab shows each booking with its booking, payment, party, and timeline details</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R28</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.7</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The Waitlist tab shows each entry with player, position, party, auto-charge and authorization state, and timeline</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R29</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.7</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The Money tab shows the game's payments, refunds, credits, and credit usage, with links to Payment Detail and other money pages</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R48</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.1</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The page opens official games only; a community game ID or a missing game shows a not-found error</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
  </tbody>
</table>

**Backend tests:**

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">Test #</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Scenario</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 27%; text-align: left;">Expected result</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 8%; text-align: left;">Requirements</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Test</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 22%; text-align: left;">Failure check</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">File broken</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">1</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 1</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">An active official game has a title, indoor 7v7 coed advanced play, a $15 price, 16 spots, a venue, an address, and the neighborhood West Loop. Staff open the game. The API returns 200 with the saved title, start and end times, environment, format, player group, skill level, price, total spots, venue name, active status, address, and neighborhood.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R1, R3</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_game_and_lists.py:69</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff open the game, leave the neighborhood out of the game details.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_query_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">2</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 4</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A game has 106 roster rows, more than one 100-row page: 60 confirmed players and 46 history rows (23 removed and 23 cancelled). Staff read the roster 100 rows at a time. Each page reports its offset, the limit of 100, and whether more rows follow: the first page holds 100 rows and says more follow, and the second holds 6 and says none do. Across the two pages, every confirmed, removed, and cancelled row appears exactly once.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R1, R3, R12</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_game_and_lists.py:125</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff ask for the second roster page, ignore the requested offset and return the first 100 rows again.<br>(2) When staff read the roster, report on every page that no more rows follow.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>official_game_query_service.py</code><br>(2) <code>official_game_query_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">3</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 35</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game with 99 spots has 105 bookings of one to three players each, more than one 100-row page: 30 confirmed, paid bookings, whose 60 players fit the game, and 75 bookings cancelled when their players left late, less than 24 hours before the start, still marked paid. Staff read the bookings 100 at a time. Each page reports its offset, the limit of 100, and whether more bookings follow: the first page holds 100 and says more follow, and the second holds 5 and says none do. Across the two pages, every booking appears exactly once with its booking status (confirmed or cancelled), paid payment status, party size, subtotal and total ($10 per player), $10 price per player, booked time, and created time.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R27</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_game_and_lists.py:164</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff ask for the second bookings page, ignore the requested offset and return the first 100 bookings again.<br>(2) When staff read the bookings, report on every page that no more bookings follow.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>official_game_query_service.py</code><br>(2) <code>official_game_query_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">4</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 35</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A 6-spot game is full: six players booked and paid through checkout. Then 105 players join its waitlist, more than one 100-row page, each with a saved Visa card and auto-charge consent, alone or with a guest. Each entry has a player, a position in joining order, a party of one or two, an auto-charge consent time, the authorized Visa card with its last four digits, an authorized amount for the whole party, and a joined time. Staff read the waitlist 100 entries at a time. Each page reports its offset, the limit of 100, and whether more entries follow: the first page holds 100 and says more follow, and the second holds 5 and says none do. Across the two pages, every entry appears exactly once with all of those values and its active status.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R28</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_game_and_lists.py:233</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff ask for the second waitlist page, ignore the requested offset and return the first 100 entries again.<br>(2) When staff read the waitlist, report on every page that no more entries follow.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>official_game_query_service.py</code><br>(2) <code>official_game_query_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">5</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 35</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player booked a $10 game, paying $6 by card and $4 with game credit, and Stripe confirmed the card payment. Staff then removed the player, refunding the $6 to the card. Another player paid $10 by card and left on time, taking the $10 back as game credit. Staff open Money. The API returns 200 with the $6 succeeded card payment, the $6 refund, the $10 game credit issued from the other booking, and the $4 credit use records of the first booking, each with its ID and amount.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R29</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_game_and_lists.py:293</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff open Money, leave the credit uses out, so that list comes back empty.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_query_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">6</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 2</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff open a community game's ID on this page. The API returns 404 with "Official game not found." and no game details.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R48</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_game_and_lists.py:415</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff open a game by ID, skip the check that the game is official, so the community game is returned.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">7</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 2</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff open an ID that matches no game. The API returns 404 with "Official game not found."</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R48</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_game_and_lists.py:429</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When no game matches the ID, fail with a server error (500) instead of the 404 not-found answer.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">9</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 3 (shared with F31)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player booked a $10 game and paid $10 by card. Staff change the price to $15 through the official game edit, then open the game and its bookings. The game shows the new $15 price. The existing booking keeps its $10 price per player and its $10 total.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R1, R27</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_game_and_lists.py:445</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff save the $15 price, also change each existing booking's price per player and total to $15.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">160</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 35</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Three players each booked a $10 game, paying $6 by card and $4 with game credit. Staff removed two of them, and each got the $6 refunded and the $4 credit restored. The third left on time, choosing game credit, and got $10 in new game credit. Staff read Money one record per page. Each page holds at most one payment, one refund, one game credit, and one credit use, and the next page starts one record later. Across all pages, every payment, refund, game credit, and credit use appears exactly once.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R29</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_game_and_lists.py:341</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff ask for Money one record per page, ignore the page size and return every record on the first page.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">official_game_query_service.py</td>
    </tr>
  </tbody>
</table>

**Frontend tests:**

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">Test #</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Scenario</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 27%; text-align: left;">Expected result</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 8%; text-align: left;">Requirements</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Test</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 22%; text-align: left;">Failure check</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">File broken</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">1</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 1</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">An active official game, Union Park 7v7, runs 90 minutes in three days. It is outdoor, 7v7, coed, intermediate, $15 per player, with 16 spots, at Union Park. Two players are confirmed and one has cancelled. Staff open the page. The summary shows the title, the date, the start and end times, a 90-minute duration, Outdoor, 7v7, Coed, Intermediate, $15 per player, a 2 / 16 roster count (the cancelled player is not counted), and the venue Union Park.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R1</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">overview.test.jsx:44</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the page builds the summary, leave out the duration.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGameSummary.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">2</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 1</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">An active official game with 16 spots has three roster rows: a staff-added host (Player 1), another player, and that player's guest. Staff open the page. The Overview shows the status Active, the host Player 1, the address 1501 W Randolph St, Chicago, IL 60607, the neighborhood West Loop, a 3/16 roster count, 2 players, and 1 guest.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R3</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">overview.test.jsx:73</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the page builds the Overview, leave out the neighborhood.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGamePage.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">3</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 4</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A 16-spot game has 102 roster rows, more than one 100-row page. Players 1–88 left the game: staff removed the odd-numbered ones, and the even-numbered ones dropped on time. Fourteen are on the roster: Players 89–100, a staff-added host (Player 101), and a guest of Player 89, whose host and guest rows come after the first page. Staff open the page. The page asks for the roster at offset 0 and then at offset 100. The summary shows 14 / 16. The Overview shows Player 101 as host, 13 players, and 1 guest. On the Roster tab, the Active roster lists the 14 rows on the roster, including Player 89 and Player 101.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R1, R3, R12</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">overview.test.jsx:92</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the page loads the roster, ask only for the first 100-row page.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGamePage.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">4</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 1</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff open an active official game. Edit game links to this game's edit page, and Cancel game is an enabled button. Staff click Back, and the page goes to the Official Games list.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R2</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">overview.test.jsx:177</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) Send Back somewhere other than the Official Games list.<br>(2) Link Edit game to the Official Games list instead of this game's edit page.<br>(3) Hide Cancel game.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>AdminOfficialGamePage.jsx</code><br>(2) <code>AdminOfficialGamePage.jsx</code><br>(3) <code>AdminOfficialGamePage.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">5</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 4</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The roster has one confirmed player (Player 1) and one player who cancelled (Player 2). Staff open the Roster tab. The view buttons read Active (1) and History (1), with Active selected, and the Active roster lists only Player 1. Staff choose History. The History table lists only Player 2, and the Active roster is no longer shown.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R12</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">roster.test.jsx:129</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff choose History, keep showing the Active rows.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGameRosterPanel.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">6</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 4</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The roster has one confirmed player and three history rows: Player 2 removed by staff two days ago, Player 3 who dropped three days ago, and Player 4 who dropped late an hour ago. The game starts in two hours. Staff open the Roster tab and choose History (3). The History table lists each of the three with their name and email, their event (Removed, Dropped, or Late drop), and the date it happened.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R12, R54</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">roster.test.jsx:147</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When the page builds the History table, leave out the date.<br>(2) In History, label players who left on time or late as Removed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>AdminOfficialGameRosterPanel.jsx</code><br>(2) <code>AdminOfficialGameRosterPanel.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">7</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 35</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A 16-spot game has 101 bookings, more than one 100-row page. Player 1 booked first, for three, then removed one guest on time, so that booking is partially cancelled and partially refunded, with a party of 2 and a $30 total. Players 4–103 booked after them, one after another, and each left on time for a refund. The server lists the newest booking first. Staff open Bookings. The page asks for bookings at offset 0 and then at offset 100, and shows all 101 booking cards. The last card shows Player 1, the booking status Partially Cancelled, the payment status Partially Refunded, a party of 2 players, and the booked time.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R27</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">ledgers.test.jsx:151</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the page loads Bookings, ask only for the first 100-row page.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>adminOfficialGameRows.js</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">8</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 35</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A 16-spot game is full: Players 102–117 hold its 16 spots. Then Players 1–101 join its waitlist, more than one 100-row page; each has a waiting roster row on a waiting booking. The 101st, Player 101's, is active at position 101 for a party of 2, Player 101 and a waiting guest, with a $30 authorization on a Mastercard ending 4444. Staff open Waitlist. The page asks for entries at offset 0 and then at offset 100, and shows all 101 rows. The last row shows Player 101, #101 active, a party of 2 with no promoted booking, the Mastercard ending 4444 with the auto-charge consent version, $30 with the consent time, and the joined and updated times.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R28</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">ledgers.test.jsx:261</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When the page loads Waitlist, ask only for the first 100-row page.<br>(2) When the page builds a waitlist row, show the entry but leave out the card authorization.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>useAdminOfficialGameLedgers.js</code><br>(2) <code>AdminOfficialGameWaitlistTab.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">9</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 35</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $15 game's money records come from Player 1 paying $15 by card, and Player 2 paying $10 by card plus $5 of a game credit staff gave them, then leaving on time for a refund. Staff open Money. Each list shows the newest record first. Payments lists Player 2 ($10) and then Player 1 ($15). Refunds shows Player 2's $10 player-cancellation refund as succeeded. Credit grants shows Player 2's $5 admin credit with $5 available again. Credit usage shows Player 2's $5 restore as restored and then the $5 redeem as redeemed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R29</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">ledgers.test.jsx:368</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the page builds Money, leave out the credit usage.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGameMoneyTab.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">10</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 36</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Money has one payment. Staff select the payment's booking link. The page goes to Payment Detail for that payment.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R29</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">ledgers.test.jsx:397</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Point the payment link at the money list instead of that payment's Payment Detail.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGameMoneyTab.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">11</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 2</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The API answers the game request with 404 and "Official game not found.", as it does for a community game ID or a missing game. Staff open the page. The page shows "Official game not found." and shows no summary and no tabs.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R48</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">overview.test.jsx:130</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the game request returns 404, show an empty summary instead of the error.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGamePage.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">12</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 3</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff changed the game's price from $10 to $15, and an existing booking still has a $10 roster spot. Staff open the page. The summary shows $15 per player.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R1</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">overview.test.jsx:119</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the page builds the summary, show the price from the first roster spot ($10) instead of the game's price.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGameSummary.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">13</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 3</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff changed the game's price to $15. An existing booking was paid at $10, with a $10 total. Staff open Bookings. The booking card shows a $10 total and $10 each for the party.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R27</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">ledgers.test.jsx:197</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the page builds a booking card, show the game's current $15 price instead of the booking's $10.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGameBookingsTab.jsx</code>, <code>AdminOfficialGamePage.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">71</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 35</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">101 players each paid for a spot with a card and a game credit staff gave them, then left on time for a refund, one after another. The game has 101 payments, 101 refunds, 101 credit grants, and 202 credit uses (each credit used, then restored), more than one 100-record page of each. Staff open Money. The page asks for money records at offsets 0, 100, and 200. Payments, Refunds, and Credit grants each show 101 rows, and Credit usage shows 202.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R29</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">ledgers.test.jsx:324</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the page loads Money, read only the first answer and ignore that more records follow.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">useAdminOfficialGameLedgers.js</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">72</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 36</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Money has one refund. Staff select the refund's link. The page goes to Refund Detail for that refund.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R29</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">ledgers.test.jsx:412</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Point the refund link at the payment page instead of that refund's Refund Detail.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">AdminOfficialGameMoneyTab.jsx</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">73</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 36</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Money has one credit grant. Staff select the credit grant's link. The page goes to Credit Detail for that credit.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R29</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">ledgers.test.jsx:430</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Point the credit grant link at the money list instead of that credit's Credit Detail.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">AdminOfficialGameMoneyTab.jsx</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">74</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 36</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Money has one credit grant and one credit use of that credit. Staff select the credit use's link. The page goes to Credit Detail for the credit that was used.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R29</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">ledgers.test.jsx:460</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Point the credit use link at a different credit's Credit Detail.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">AdminOfficialGameMoneyTab.jsx</td>
    </tr>
  </tbody>
</table>

**Also retest:**

- **Edit Official Game (F31):** backend row 9 and its frontend tests
- **Migration checks:** model and DDL consistency for the Money ledger indexes

### Group 2 — Recorded viewing

**Requirements:**

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">#</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Spec section</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Requirement</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">In the code?</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 30%; text-align: left;">What's missing</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R40</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.10</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Opening the Bookings, Waitlist, and Money tabs, and opening a removal, cancellation, or change request preview, are recorded as sensitive admin views before the data is shown; if the view cannot be recorded, the data is not shown and an error appears</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R41</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.10; F33 Community Game Detail 3.11; F27 Admin Action Log 4.2</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Viewing chat messages and opening a message's full text are recorded as sensitive admin views; if recording fails, the messages or full text are hidden and an error appears</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
  </tbody>
</table>

**Backend tests:**

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">Test #</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Scenario</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 27%; text-align: left;">Expected result</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 8%; text-align: left;">Requirements</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Test</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 22%; text-align: left;">Failure check</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">File broken</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">10</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 48</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff open Bookings for an official game. The API returns 200, and one view record is saved naming the staff member, the game, and the Bookings view.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R40</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_recorded_views.py:99</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff open Bookings, return the bookings without saving the view record.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>admin_game_sensitive_read_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">11</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 48</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff open Waitlist for an official game. The API returns 200, and one view record is saved naming the staff member, the game, and the Waitlist view.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R40</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_recorded_views.py:99</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff open Waitlist, return the entries without saving the view record.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>admin_game_sensitive_read_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">12</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 48</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff open Money for an official game. The API returns 200, and one view record is saved naming the staff member, the game, and the Money view.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R40</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_recorded_views.py:99</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff open Money, return the records without saving the view record.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>admin_game_sensitive_read_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">13</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 48</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff added a player to the game. Staff open that player's removal preview. The API returns 200, and one view record is saved naming the staff member and the player's roster row.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R40</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_recorded_views.py:117</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff open the removal preview, return it without saving the view record.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>admin_game_sensitive_read_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">14</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 48</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff open the cancellation preview for an official game. The API returns 200, and one view record is saved naming the staff member and the game.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R40</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_recorded_views.py:140</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff open the cancellation preview, return it without saving the view record.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>admin_game_sensitive_read_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">15</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 48</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff added a player to the game, then changed the game, and the player asked to leave with game credit. Staff open that request's preview. The API returns 200, and one removal-preview view record is saved naming the staff member and the requester's roster row.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R40</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_recorded_views.py:161</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff open the change request's preview, return it without saving the view record.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>admin_game_sensitive_read_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">16</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 49</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The view record cannot be saved because the audit log is unreachable. Staff open Bookings, Waitlist, or Money (one case for each). Each returns 503 with "Administrative audit recording is unavailable." and no bookings, waitlist entries, or money records.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R40</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_recorded_views.py:184</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the view record cannot be saved, ignore the failure and return the bookings, waitlist entries, or money records anyway.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>admin_action_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">17</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 49</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff added a player, changed the game, and the player asked to leave with game credit. The view record cannot be saved because the audit log is unreachable. Staff open the player's removal preview, the cancellation preview, or the change request's preview (one case for each). Each returns 503 with "Administrative audit recording is unavailable." and no preview. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R40</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_recorded_views.py:203</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the view record cannot be saved, ignore the failure and return the removal, cancellation, or change request preview anyway.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>admin_action_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">18</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 48 (shared with F33)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A confirmed player sent "Hi all" in the game chat. Staff list the chat messages. The API returns 200, and one view record is saved naming the staff member and the game's chat.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R41</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_recorded_views.py:228</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff list the chat messages, return them without saving the view record.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>chat_moderation_admin_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">19</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 48 (shared with F33)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A confirmed player sent "Hi all" in the game chat. Staff open that message's full text. The API returns 200, and one view record is saved naming the staff member, the game, and that message.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R41</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_recorded_views.py:251</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff open the message's full text, return it without saving the view record.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>chat_moderation_admin_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">164</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 49 (shared with F33)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A confirmed player sent "Hi all" in the game chat. The view record cannot be saved because the audit log is unreachable. Staff list the chat messages. The API returns 503 with "Administrative audit recording is unavailable." and no messages; "Hi all" does not appear. No view record is saved. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R41</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_recorded_views.py:280</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When saving the chat list view record fails, ignore the failure and return the messages anyway.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>chat_moderation_admin_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">165</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 49 (shared with F33)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A confirmed player sent "Hi all" in the game chat. The view record cannot be saved because the audit log is unreachable. Staff open that message's full text. The API returns 503 with "Administrative audit recording is unavailable." and no message text; "Hi all" does not appear. No view record is saved. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R41</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_recorded_views.py:307</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When saving the full-text view record fails, ignore the failure and return the message text anyway.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>chat_moderation_admin_service.py</code></td>
    </tr>
  </tbody>
</table>

**Frontend tests:**

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">Test #</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Scenario</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 27%; text-align: left;">Expected result</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 8%; text-align: left;">Requirements</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Test</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 22%; text-align: left;">Failure check</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">File broken</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">15</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 48</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff open the page and then the Roster and Chat tabs: no bookings, waitlist, or money request is sent. Staff open Bookings: one bookings request is sent. Staff then open Waitlist and Money: one waitlist request and one money request are sent. Each tab sends exactly one request, only when it opens.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R40</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">ledgers.test.jsx:491</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the page opens, request bookings, waitlist, and money right away.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>useAdminOfficialGameLedgers.js</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">16</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 49</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff open Bookings, Waitlist, or Money (one case for each), and it loads with its summary. Staff go to Overview and open the same tab again. This time the API answers 503 because the view cannot be recorded. The tab shows "Administrative audit recording is unavailable." and no summary, booking cards, or tables: Bookings shows no bookings, Waitlist no entries, and Money no payments, refunds, credit grants, or credit usage.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R40</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">ledgers.test.jsx:512</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When the reopened tab gets the 503 audit error, show the error but keep the first visit's records visible: the old bookings in Bookings, the old entries in Waitlist, or the old payments in Money.<br>(2) When the reopened tab gets the 503 audit error, show no records and no error.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>useAdminOfficialGameLedgers.js</code>, <code>AdminOfficialGameBookingsTab.jsx</code>, <code>AdminOfficialGameWaitlistTab.jsx</code>, <code>AdminOfficialGameMoneyTab.jsx</code><br>(2) <code>useAdminOfficialGameLedgers.js</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">68</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 49</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff open a player's removal preview, and the API answers 503 with "Administrative audit recording is unavailable." The preview shows that error, with no removal summary and no Confirm removal button.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R40</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">removal.test.jsx:307</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the removal preview returns the 503 audit error, show no error.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">AdminOfficialGamePage.jsx</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">69</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 49</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff click Cancel game, and the cancellation preview answers 503 with "Administrative audit recording is unavailable." The preview shows that error and no bookings or cash summary. Even after staff type a reason, the Cancel game confirm button stays disabled.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R40</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">cancellation.test.jsx:217</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When the cancellation preview returns the 503 audit error, show no error.<br>(2) When the cancellation preview returns the 503 audit error, show the error but let staff confirm once a reason is typed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>AdminOfficialGamePage.jsx</code><br>(2) <code>AdminOfficialGamePage.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">70</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 49</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">After the game changed, Player 1 asked to leave. Staff open the request, and the preview answers 503 with "Administrative audit recording is unavailable." The Change request preview shows that error, with no relief details, no party, and no Remove and provide relief button.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R40</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">change_requests.test.jsx:387</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the change request preview returns the 503 audit error, show no error.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">AdminOfficialGameChangeRemovalModal.jsx</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">82</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 49 (shared with F33)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The chat has one message. Staff open Chat, and the message list answers 503 with "Administrative audit recording is unavailable." The moderation area shows that error, no messages, and no excerpt.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R41</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">chat.test.jsx:99</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the chat message list returns the 503 audit error, show no error.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminChatModerationPanel.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">83</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 49 (shared with F33)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Player 1's message, a long one that the list shortens to an excerpt ending in "...", needs review with the flag Harassment: Medium. Staff click View on it, and the full-text request answers 503 with "Administrative audit recording is unavailable." The Message Details dialog shows that error, and not the message's full text.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R41</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">chat.test.jsx:186</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the full-text request returns the 503 audit error, show no error.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminChatModerationPanel.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">85</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 49</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff open Bookings, and it loads with a booking and its summary. Staff go to Overview and open Bookings again, and the bookings request waits for the view to be recorded. While it waits, the tab never shows the earlier summary, booking cards, or tables. The recording then fails with 503. The tab shows "Administrative audit recording is unavailable." and still no summary, booking cards, or tables. When the tab reopens, its first render holds no bookings.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R40</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">ledgers.test.jsx:538</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When Bookings reopens, show the earlier bookings until the new request finishes.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">useAdminOfficialGameLedgers.js</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">86</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 49</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff open Waitlist, and it loads with an entry and its summary. Staff go to Overview and open Waitlist again, and the waitlist request waits for the view to be recorded. While it waits, the tab never shows the earlier summary or rows. The recording then fails with 503. The tab shows "Administrative audit recording is unavailable." and still no summary or rows. When the tab reopens, its first render holds no entries.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R40</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">ledgers.test.jsx:538</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When Waitlist reopens, show the earlier entries until the new request finishes.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">useAdminOfficialGameLedgers.js</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">87</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 49</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff open Money, and it loads with a payment and its summary. Staff go to Overview and open Money again, and the money request waits for the view to be recorded. While it waits, the tab never shows the earlier summary or rows. The recording then fails with 503. The tab shows "Administrative audit recording is unavailable." and still no summary or rows. When the tab reopens, its first render holds no payments.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R40</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">ledgers.test.jsx:538</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When Money reopens, show the earlier payments until the new request finishes.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">useAdminOfficialGameLedgers.js</td>
    </tr>
  </tbody>
</table>

**Also retest:**

- **Admin Action Log (F27):** recorded sensitive-view tests
- **Community Game Detail (F33):** callers of the shared sensitive-read
  service and chat moderation
- **This page, Group 10:** chat tests, for the shared chat behavior until
  Community Game Detail (F33) has its own page tests
- **Admin booking, waitlist, payment and refund reads outside this page:**
  each records the sensitive view before returning the data, and returns
  nothing when the view cannot be recorded

### Group 3 — Adding players

**Requirements:**

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">#</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Spec section</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Requirement</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">In the code?</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 30%; text-align: left;">What's missing</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R13</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.3</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff search users by name or email and add one as a player</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R14</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.3</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Add-player search results explain when a user cannot be added (already on roster, current host, game full, game started, game cannot add players, inactive user), and adding is blocked</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R15</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.3</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff add an active user to an active official game that has not started and is not full; the player is confirmed without payment, capacity updates, and the player is notified</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
  </tbody>
</table>

**Backend tests:**

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">Test #</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Scenario</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 27%; text-align: left;">Expected result</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 8%; text-align: left;">Requirements</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Test</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 22%; text-align: left;">Failure check</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">File broken</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">20</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 5</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">An active, published $10 game has 6 spots, and five players have each booked and paid. One microsecond before the scheduled start, staff add an active user. The API returns 201. The user gets a confirmed booking with a $0 total that needs no payment, and a confirmed staff-added roster spot at $0. The roster count reaches 6 of 6, and no payment record is created.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R15</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_adding_players.py:73</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff add the player, save their booking as waiting for payment instead of needing no payment.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">21</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 5</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A game has 3 of 10 spots taken. Staff add an active user. The roster count goes from 3 to 4.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R15</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_adding_players.py:106</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff add the player, save their roster spot in a status the roster count leaves out, so the count stays at 3.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">22</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 5</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A game has one paid player. Staff add an active user. The added user receives exactly one player-added notice linked to the game. No one else, including the paid player, receives a notice.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R15</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_adding_players.py:121</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff add the player, send no notice.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">23</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 5</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Three users exist: an active Jordan Lake, Sam Rivers with the email sam@example.test, and a Jordan Lake who deleted their account, which renames it "Deleted User". Staff search for "jord", then for "sam@ex", then for "Deleted User". The first search returns only the active Jordan Lake. The second returns only Sam Rivers. The third returns no one.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R13</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_adding_players.py:176</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) Search by email only, so the search for "jord" finds no one.<br>(2) Search by name only, so the search for "sam@ex" finds no one.<br>(3) Include deleted users, so the search for "Deleted User" returns the deleted account.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>official_game_roster_service.py</code><br>(2) <code>official_game_roster_service.py</code><br>(3) <code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">24</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 6</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player has booked and paid, so they are confirmed on the roster. Staff search for that player to add them. The result says the player cannot be added because they are already on the roster.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R14</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_adding_players.py:204</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When working out whether a search result can be added, ignore the roster, so the confirmed player shows as addable.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">25</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 6</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A user's account is suspended or pending deletion (one case for each). Staff search for that user to add them. The result says the user cannot be added because the account is inactive.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R14</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_adding_players.py:220</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When working out whether a search result can be added, skip the account status check, so the inactive user shows as addable.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 6</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff added a player and made them host. Staff search for the host to add them. The result says the user cannot be added because they are the current host.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R14</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_adding_players.py:235</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When working out whether a search result can be added, skip the host check, so the host gets a different reason.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">27</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 6</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A game has 6 of 6 spots filled. Staff search for an active user who is not on the roster to add them. The result says the user cannot be added because the game is full.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R14</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_adding_players.py:248</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When working out whether a search result can be added, skip comparing the roster count with the spots, so the user shows as addable.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">28</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 6</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The clock is at the game's scheduled start, or one microsecond after it (one case for each). Staff search for an otherwise eligible user to add them. The result says the user cannot be added because the game has started.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R14</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_adding_players.py:265</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When working out whether a search result can be added, skip the start-time check, so the user shows as addable.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">29</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 6</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The game is cancelled, completed, expired, or removed (one case for each). Staff search for an active user who is not on the roster to add them. The result says the user cannot be added because the game cannot add players.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R14</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_adding_players.py:296</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When working out whether a search result can be added, treat every game status as open for adding.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">30</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 6</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player has booked and paid, so they are confirmed on the roster. Staff add that player anyway. The API returns 409 with "Selected user already has an active roster row for this game." No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R14, R15</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_adding_players.py:311</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff add the player, skip the check for an existing roster row, so a second booking is created.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">31</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 6</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff added a player and made them host. Staff add the host as a player anyway. The API returns 409 with "The game host is already on the roster." No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R14, R15</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_adding_players.py:331</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff add the player, skip both the host check and the existing-roster-row check, so a second booking is created for the host.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">32</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 6</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A user's account is suspended or pending deletion (one case for each). Staff add that user anyway. The API returns 409 with "User account is not active." No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R14, R15</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_adding_players.py:350</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff add the player, skip the account status check, so the inactive user is added.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">33</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 6</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A game has 6 of 6 spots filled. Staff add another active user anyway. The API returns 409 with "Cannot add player because the game is already full." No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed, and the roster count stays at 6.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R14, R15</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_adding_players.py:364</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff add the player, skip the capacity check, so the user is added to the full game.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">34</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 6</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A game has open spots. The clock is at its scheduled start, or one microsecond after it (one case for each). Staff add an otherwise eligible user. The API returns 409 with "Players can only be added before the game starts." No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R15</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_adding_players.py:385</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff add the player, skip the start-time check, so the user is added after the start.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">35</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 6</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The game is cancelled, completed, expired, or removed (one case for each). Staff add an active user. The API returns 409 with "Players can only be added to published active official games." No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R15</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_adding_players.py:406</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff add the player, accept any game status, so the user is added.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">178</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 54</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">An active staff member adds themselves as a player to an active, published official game that has not started and has open spots. The API returns 201. They get a confirmed booking with a $0 total that needs no payment and a confirmed staff-added roster spot at $0. They receive exactly one player-added notice, linked to the game and the booking.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R15</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_adding_players.py:138</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the staff member adding the player is the player being added, skip the player-added notice.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">234</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 5</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">An active, published game has open spots, and the clock is one microsecond before its scheduled start. Staff search for an active user who is not on the roster to add them. The result says the user can be added and gives no reason against it.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R13, R14</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_adding_players.py:280</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When working out whether a search result can be added, treat the game as started one microsecond early.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
  </tbody>
</table>

**Frontend tests:**

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">Test #</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Scenario</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 27%; text-align: left;">Expected result</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 8%; text-align: left;">Requirements</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Test</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 22%; text-align: left;">Failure check</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">File broken</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">17</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 5</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The roster has one player. On the Roster tab, staff search for "Jor", choose Jordan Lee, click Add, and confirm Add player in the "Add Jordan Lee?" dialog. The page shows "Player added." One add request is sent with Jordan Lee's user ID. The Active roster then lists Player 1 and Jordan Lee.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R13, R15</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">roster.test.jsx:180</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff confirm the add, send the search text instead of the chosen user's ID.<br>(2) After the player is added, do not load the roster again, so Jordan Lee is missing from the Active roster.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>AdminOfficialGameRosterPanel.jsx</code><br>(2) <code>AdminOfficialGamePage.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">18</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 6</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">An open game has Player 1 confirmed and User 6 as host. Staff search the add-player field. The results show User 1 as "Already on roster", User 2 as "Inactive user", and User 6 as "Current host", and those three cannot be chosen. User 4, who is eligible, can be chosen.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R14</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">roster.test.jsx:206</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When the page lists add-player search results, let results that cannot be added be chosen.<br>(2) When the page lists add-player search results, show no reason next to a user who cannot be added.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>AdminOfficialGameUserSearchField.jsx</code><br>(2) <code>AdminOfficialGameRosterPanel.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">19</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 6</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The roster has one player. Staff search for User 5, choose them, click Add, and confirm Add player, but the game starts just before the request arrives. The API answers 409 with "Players can only be added before the game starts." The page shows that message, and the Active roster still lists only Player 1.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R15</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">roster.test.jsx:262</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the add request is rejected, show no message.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGamePage.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">66</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 6</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The game is full (6 of 6 spots), has started, or is cancelled (one case for each). Staff search the add-player field for User 5. The result shows "Game is full", "Game already started", or "Game cannot add players" for that game, and it cannot be chosen.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R14</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">roster.test.jsx:235</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When the page lists add-player search results, let results that cannot be added be chosen.<br>(2) When the page lists add-player search results, show no reason next to a user who cannot be added.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>AdminOfficialGameUserSearchField.jsx</code><br>(2) <code>AdminOfficialGameRosterPanel.jsx</code></td>
    </tr>
  </tbody>
</table>

**Also retest:**

- **Edit Game (F18):** started-game rejection tests
- **Game Details (F16):** community host cancellation tests
- **Edit Official Game (F31):** shared start-time check with its default
  status
- **Community Game Detail (F33):** shared start-time check with its default
  status
- **Game Checkout (F17):** booking a spot, adding a paid guest, and a late
  Stripe success never put more players in the game than its spots
- **Game Details (F16):** joining, adding guests and waitlist promotion never
  put more players in the game than its spots
- **Edit Official Game (F31):** total spots cannot drop below the roster count
- **Browse Games (F15), Official Games (F28), My Games (F19), and Community Games (F32):** which games are listed
- **Edit Game (F18), Game Checkout (F17), and Inbox (F25):** closed-game rejection and game-link tests
- **Create Game (F14), Create Official Game (F29), and Email Verification (F11):** the created game's saved fields
- **Sign In (F07) and Game Details (F16):** opening and acting on a closed game

### Group 4 — Host assignment

**Requirements:**

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">#</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Spec section</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Requirement</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">In the code?</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 30%; text-align: left;">What's missing</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R4</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.3, 3.4</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Find and confirm one eligible host. A confirmed player can use their existing spot even when the game is full. Add a user outside the roster for free only when a spot is available.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R6</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.4</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A host can be assigned or removed only on an active, published game before it starts</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R8</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.4</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Notify the previous and new hosts of role changes made by someone else. Send role notices only to the affected hosts.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R10</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.4</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A suspended host is marked <b>Suspended</b> on this page</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R43</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.4</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Explain blocked host candidates, including inactive users, current hosts, people with no confirmed spot who are already waitlisted, overlaps, and games whose state blocks assignment or whose capacity blocks a user outside the roster.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R44</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.4</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A person cannot host two official games whose times overlap; games where one ends when the other starts do not overlap; there is no other limit</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R45</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.4; F31 Edit Official Game 4.8</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Simultaneous host assignments, or a host assignment racing an existing host's game-time edit, cannot get around the overlap rule: both paths lock the game, then the host's account, then check for overlap.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.4</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Return the eligible value of a paid host&#x27;s own spot as game credit when assigning the role. Explain it in confirmation, preserve the booking and paid guests, record the credit with the assignment, and prevent partial or duplicate changes.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
  </tbody>
</table>

**Backend tests:**

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">Test #</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Scenario</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 27%; text-align: left;">Expected result</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 8%; text-align: left;">Requirements</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Test</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 22%; text-align: left;">Failure check</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">File broken</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">36</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 7</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game has no host. Staff added a player without payment, so the player's own spot is free. One microsecond before the game starts, staff assign that player as host. The API returns 200 and the player becomes host. Their roster spot, still $0, and their booking stay unchanged. One host-assignment action is saved, naming the player and the staff member.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R4</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host.py:135</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff assign the host, save the host-assignment action but do not set the game's host.<br>(2) When staff assign the host, set the game's host but skip saving the host-assignment action.<br>(3) When staff assign the host, also cancel the player's booking.<br>(4) When staff assign the host, close assignment one microsecond early, so it is refused.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>official_game_roster_service.py</code><br>(2) <code>official_game_roster_service.py</code><br>(3) <code>official_game_roster_service.py</code><br>(4) <code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">37</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 7</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff added two players without payment and made the first one host. Staff then assign the second player as host. The old host receives exactly one new notice: a host-removed notice linked to the game.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R8</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host.py:161</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff replace the host, send no notice to the old host.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">38</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 7</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff added a player without payment. Staff assign that player as host. The new host receives exactly one new notice: a host-assigned notice linked to the game.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R8</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host.py:176</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff assign the host, send no notice to the new host.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">39</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 7</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A game has a host and three other confirmed players, all added by staff. Staff replace the host with another player. The three other players receive no new notices.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R8</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host.py:189</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff change the host, send a notice to every confirmed player in the game.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">40</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 8</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A staff member added themselves to the game as a player. They assign themselves as host. The API returns 200, and they receive no new notice.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R8</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host.py:205</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff assign the host, send the host-assigned notice even when the new host is the staff member making the change.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_notification_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">41</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 8</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A staff member added themselves to the game and made themselves host. They remove their own host designation with a reason. The API returns 200, and they receive no new notice.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R8</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host.py:221</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff remove the host, send the host-removed notice even when the removed host is the staff member making the change.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_notification_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">42</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 10</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 official game has no host and 12 of 14 spots filled: 11 players staff added without payment and one player who paid $10 by card for their own spot. Staff assign the card-paid player as host. The API returns 200 and the player becomes host. One $10 game credit is issued to the player, linked to the game and the booking, fully available, and recorded on the host-assignment action with the player's roster spot. The player keeps the same booking and roster spot at $10, the booking stays confirmed, the roster count stays at 12, the game price stays $10, and the card payment stays unchanged. No new charge or card refund is made.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R4, R50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host_credits.py:77</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff assign the host, refuse the player because they paid by card.<br>(2) When staff assign the host, make the player host without issuing the $10 credit.<br>(3) When staff assign the host, replace the player's booking or add a new roster spot for them.<br>(4) When staff assign the host, also refund the $10 to the card on top of the $10 credit.<br>(5) When staff assign the host, leave the credit off the host-assignment action.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) —<br>(2) <code>official_game_roster_service.py</code><br>(3) <code>official_game_roster_service.py</code><br>(4) <code>official_game_roster_service.py</code><br>(5) <code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">43</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 10</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player held $10 in game credit and used it to pay for their own spot in a $10 game, with no card payment. Staff assign the player as host. The API returns 200 and the player becomes host. One $10 host credit is issued on the existing booking. The original $10 credit use stays unchanged, and no card refund is made.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R4, R50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host_credits.py:135</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When working out the host credit, leave out the part of the spot paid with game credit, so no host credit is issued.<br>(2) When staff assign the host, also give back the $10 of game credit used to pay, on top of the new $10 host credit.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>official_game_roster_service.py</code><br>(2) <code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">44</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 9</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff added a player without payment, and the player's account then became suspended or pending deletion (one case for each). Staff assign that player as host. The API returns 409 with "User account is not active." The game stays without a host. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed, and no host action is saved.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R4</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host.py:239</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff assign the host, skip the account status check, so the inactive player becomes host.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">45</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 12</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game has 6 spots, five taken by paid players. Staff assign as host an active user who is not on the roster. The API returns 200 and the user becomes host. In the same step the user gets a confirmed booking with a $0 total that needs no payment and a confirmed staff-added roster spot at $0, which fills the last spot. No payment record is created.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R4</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host.py:265</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff assign the host, refuse the user only because they are not on the roster.<br>(2) When staff assign the host, add the user as a player but do not make them host.<br>(3) When staff assign the host, add the user without the usual free add-player steps, so their booking or roster spot is not the confirmed, no-payment $0 kind a free add creates.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>official_game_roster_service.py</code><br>(2) <code>official_game_roster_service.py</code><br>(3) <code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">46</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 12</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A game has 6 of 6 spots filled. Staff assign as host an active user who is not on the roster. The API returns 409 with "Cannot add player because the game is already full." The game stays without a host. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed, and no host action is saved.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R4</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host.py:331</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff assign a host from outside the roster, skip the capacity check, so the user is added to the full game and made host.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">47</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 11</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff added a player to a $10 game without payment, so the player's own spot is free. The player then added two guests through Game Checkout and paid $20 by card. Staff assign the player as host. The API returns 200 and the player becomes host. The booking status, party size, $20 total, and $20 card payment stay the same. No game credit or refund is issued.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R4, R50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host.py:352</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff assign the host, refuse the assignment because the booking includes paid guests.<br>(2) When working out the host credit, use the whole booking's paid amount instead of the host's own $0 spot, so $20 in game credit is issued.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>official_game_roster_service.py</code><br>(2) <code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">48</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 11</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">In a free game, a player booked their own spot through checkout at no charge. Staff assign that player as host. The API returns 200 and the player becomes host. No game credit is issued.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R4, R50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host.py:395</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff assign the host, refuse a player who booked their own spot through checkout.<br>(2) When staff assign the host, issue game credit for the free spot.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>official_game_roster_service.py</code><br>(2) <code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">49</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 15</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff added a player without payment. The clock is at the game's scheduled start, or one microsecond after it (one case for each). Staff assign the player as host. The API returns 409 with "Host can only be assigned before the game starts." The game stays without a host. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed, and no host action is saved.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R6</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host.py:413</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff assign the host, skip the start-time check, so the player becomes host after the start.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 15</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff added a player without payment. The game then becomes cancelled, completed, expired, or removed (one case for each). Staff assign the player as host. The API returns 409 with "Host can only be assigned for published active official games." The game stays without a host. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed, and no host action is saved.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R6</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host.py:434</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff assign the host, accept any game status, so the player becomes host.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">51</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 15</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff added a player and made them host. The clock is at the game's scheduled start, or one microsecond after it (one case for each). Staff remove the host designation with a valid reason. The API returns 409 with "Host can only be removed before the game starts." The player stays host and their booking stays unchanged. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed, and no host action is saved.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R6</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host.py:453</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff remove the host, skip the start-time check, so the designation is removed after the start.<br>(2) When staff remove the host after the start, still refuse, but cancel the host's booking anyway.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>official_game_roster_service.py</code><br>(2) <code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">52</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 15</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff added a player and made them host. The game then becomes cancelled, completed, expired, or removed (one case for each). Staff remove the host designation with a reason. The API returns 409 with "Host can only be removed for published active official games." The player stays host and their booking stays unchanged. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed, and no host action is saved.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R6</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host.py:475</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff remove the host, accept any game status, so the designation is removed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">53</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 13</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A person hosts an official game from 6:00 to 7:00 pm. Staff assign them as host of a second game that overlaps it by one microsecond: either 5:00 pm to one microsecond after 6:00 pm, or one microsecond before 7:00 pm to 8:00 pm (one case for each). The API returns 409 with "This person already hosts an official game at an overlapping time." The second game stays without a host. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed, and no host action is saved.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R44</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host.py:497</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) In the overlap check, leave out the first microsecond of the hosted game, so the second game that ends one microsecond after 6:00 pm is allowed.<br>(2) In the overlap check, leave out the last microsecond of the hosted game, so the second game that starts one microsecond before 7:00 pm is allowed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>game_service.py</code><br>(2) <code>game_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">54</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 13</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A person hosts an official game from 6:00 to 7:00 pm. Staff assign them as host of a second game that runs 7:00 to 8:00 pm, 5:00 to 6:00 pm, or 8:00 to 9:00 pm (one case for each). The API returns 200 each time, and the person hosts both games.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R44</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host.py:517</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) In the overlap check, count a game that starts exactly when the hosted game ends (7:00 to 8:00 pm) as overlapping.<br>(2) In the overlap check, count a game that ends exactly when the hosted game starts (5:00 to 6:00 pm) as overlapping.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>game_service.py</code><br>(2) <code>game_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">55</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 13</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A person hosted an official game from 6:00 to 7:30 pm, and that game was then cancelled. Staff assign them as host of a game from 7:00 to 8:00 pm. The API returns 200 and the person becomes host.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R44</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host.py:539</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">In the overlap check, count games the person hosted that are now cancelled, so the assignment is refused.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">56</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 14</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Two official games overlap: one starts two days out and the other 30 minutes later. Staff assign a person as host of the first game. Before that assignment is saved, a second staff request on a separate connection assigns the same person as host of the second game. The first request returns 200. The second waits for the first to finish, then returns 409 with "This person already hosts an official game at an overlapping time." The person hosts only the first game, and the second game stays without a host.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R45</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host_overlap_race.py:21</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff assign the host, check for overlapping hosted games without first locking the person's account, so both requests pass the check and the person hosts both games.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_service.py</code>, <code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">57</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 9</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A user's account is suspended or pending deletion (one case for each). Staff search for that user to make them host. The result says the user cannot become host because the account is inactive.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R43</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host.py:566</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When working out whether a search result can become host, skip the account status check.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">58</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 9</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff added a player and made them host. Staff search for that player to make them host. The result says they cannot become host because they are the current host.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R43</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host.py:579</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When working out whether a search result can become host, skip the current-host check.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">59</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 10</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 official game has no host and 12 of 14 spots filled: 11 players staff added without payment and one player who paid $10 by card for their own spot. Staff search for the card-paid player to make them host. The result says the player can become host, gives no reason against it, and says assigning them will give game credit for their paid spot.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R43, R50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host_credits.py:157</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When working out whether a search result can become host, treat the paid spot as a reason the player cannot become host.<br>(2) When working out whether a search result can become host, leave out that the paid spot earns game credit.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) —<br>(2) <code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">60</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 9</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A game has 6 of 6 spots filled. Staff search for an active user who is not on the roster to make them host. The result says the user cannot become host because the game is full.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R43</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host.py:592</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When working out whether a search result can become host, ignore capacity for users who are not on the roster.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">61</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 9</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A game has 6 spots: five paid players and one player staff added without payment, so it is full. Staff search for the staff-added player to make them host. The result says the player can become host, gives no reason against it, and says no credit applies to their free spot.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R43</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host.py:605</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When working out whether a search result can become host, report the game as full for everyone, including players already on the roster.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">62</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 9</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff added a player without payment. The clock is at the game's scheduled start, or one microsecond after it (one case for each). Staff search for that player to make them host. The result says the player cannot become host because the game has started.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R43</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host.py:624</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When working out whether a search result can become host, skip the start-time check.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">63</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 9</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff added a player without payment. The game then becomes cancelled, completed, expired, or removed (one case for each). Staff search for that player to make them host. The result says the player cannot become host because the game cannot change hosts.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R43</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host.py:655</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When working out whether a search result can become host, accept any game status.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">64</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 9</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A person hosts an active official game from 6:00 to 7:30 pm. On another game from 7:00 to 8:00 pm, staff search for that person to make them host. The result says the person cannot become host because they already host an overlapping official game.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R43</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host.py:666</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When working out whether a search result can become host, skip the overlap check.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">65</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 17</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff added a player and made them host, and the host's account was then suspended. Staff open the game. The API returns 200 with the host's ID and the host's account status, suspended.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R10</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host.py:681</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff open the game, leave the host's account status out of the answer.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_query_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">159</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 9</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff added a player and made them host. Staff assign the same player as host again. The API returns 409 with "This person is already the host of this game." The player stays host. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed, and no host action is saved.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R43</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host.py:254</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff assign the current host again, accept it and answer 200 without changing anything.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">161</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 51 (shared with F31)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">One person hosts two official games: one starts two days out and the other two hours later. Staff edit the first game's time so it runs from 30 minutes before to 30 minutes after the second game's start. The API returns 409 with "This person already hosts an official game at an overlapping time." The first game keeps its original start and end times. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R44</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host_overlap_race.py:58</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff save the time edit, skip the host overlap check, so the overlapping time is saved.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">162</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 52 (shared with F31)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">One person hosts a game that starts two days out. A second game starts two hours later and has no host. Staff edit the first game's time to match the second game's time. Before that edit is saved, another staff request on a separate connection assigns the same person as host of the second game. The edit returns 200. The assignment waits for the edit to finish, then returns 409 with "This person already hosts an official game at an overlapping time." The first game has its new time, and the second game stays without a host.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R45</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host_overlap_race.py:215</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff save the time edit, check for overlapping hosted games without locking the host's account, so the assignment does not wait, both requests succeed, and the person hosts two overlapping games.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">166</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 51 (shared with F31)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">One person hosts two official games: one starts two days out and the other two hours later. Staff edit the first game to run for the hour that ends exactly when the second game starts. The API returns 200, and the first game saves the new start and end times.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R44</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host_overlap_race.py:88</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">In the overlap check for a time edit, count a game that ends exactly when the other game starts as overlapping, so the edit is refused.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">180</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 54</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">An active staff member who is not on the roster assigns themselves as host of an active, published official game that has not started and has open spots. The API returns 200. In the same step they get a confirmed booking with a $0 total that needs no payment and a confirmed staff-added roster spot at $0, and they become host. No payment record is created. They receive exactly one notice: the player-added notice. No host-assigned notice is sent.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R4, R8, R15</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host.py:304</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When the staff member assigning the host is the user being added, skip the player-added notice.<br>(2) When the staff member assigns themselves as host, also send them the host-assigned notice.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) official_game_notification_service.py<br>(2) <code>official_game_notification_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">181</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 10 (shared with F31)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot. Staff then lower the game's price to $7 for new bookings and assign the player as host. The API returns 200 and the player becomes host. One $10 game credit is issued, based on the $10 the player paid. The game price stays $7, the player's spot stays at $10, and the card payment stays unchanged.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R4, R50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host_credits.py:176</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When working out the host credit, use the game's current $7 price instead of the $10 the player paid, so a $7 credit is issued.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">182</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 9</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game has 6 of 6 spots filled: five players whom staff added without payment, and one who paid $10 by card for their own spot. Staff assign the card-paid player as host. The API returns 200 and the player becomes host. The game still has 6 bookings and 6 roster rows, and the bookings, roster spots, and card payment stay unchanged. The player receives one $10 game credit.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R4, R43, R50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host_credits.py:202</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff assign the host, refuse a confirmed player because the game is full.<br>(2) When staff assign the host in a full game, make the card-paid player host without issuing the $10 credit.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>official_game_roster_service.py</code><br>(2) <code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">188</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 9</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A 6-spot game was full when an active user joined its waitlist with a party of two, and they are first in line. One player then left, so one spot is open, which does not fit the party: their booking and both of their roster rows stay waitlisted, and none is confirmed. Staff search for that user to make them host. The result says the user cannot become host because their spot is not confirmed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R43</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host.py:731</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When working out whether a search result can become host, treat a waitlisted roster row as a confirmed spot.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">189</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 9</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A 6-spot game was full when an active user joined its waitlist with a party of two, and they are first in line. One player then left, so one spot is open, which does not fit the party, and their booking and roster rows stay waitlisted. Staff assign that user as host. The API returns 409 with "Selected host must be a confirmed roster player for this game." The game stays without a host, the booking stays waitlisted, and the waitlist entry stays active for a party of two. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed, and no host action is saved.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R4, R43</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host.py:742</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff assign the host, treat the waitlisted user as a confirmed player, so they become host.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">190</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 10</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player booked their own spot and one guest in a $10 game, $20 in total. They paid $14 with game credit they held and $6 by card. Staff assign the player as host. The API returns 200, and the player receives one $10 game credit for their own spot only. The guest stays confirmed on the same booking at $10. The $6 card payment and the $14 credit use stay unchanged.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R4, R50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host_credits.py:245</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When working out the host credit, use the whole paid party, so a $20 credit is issued.<br>(2) When working out the host credit, leave out part of the mixed payment (the card part or the game credit part), so less than $10 is issued.<br>(3) When staff assign the host, change the guest's price or remove the guest from the booking.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>official_game_roster_service.py</code><br>(2) <code>official_game_roster_service.py</code><br>(3) <code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">191</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 10</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot, and $6 of that booking was already returned to them as game credit. Staff assign the player as host. The API returns 200, and only the remaining $4 is issued as host credit. The earlier $6 credit stays unchanged at $6 and fully available.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host_credits.py:276</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When working out the host credit, ignore the $6 already returned, so $10 is issued.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">192</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 56</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot. Staff confirm making that player host. Before that change is saved, a second staff confirmation for the same player arrives on a separate connection. The first confirmation returns 200. The second waits for the first to finish, then returns 409 with "This person is already the host of this game." The player is host, only one $10 host credit exists for the spot, and only one host-assignment action is saved.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host_credits.py:294</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff confirm the assignment, skip the locks on the game, the player, and the booking, and skip the one-credit-per-spot rule, so the second confirmation also succeeds and issues a second $10 credit.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code>, <code>official_game_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">193</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 56</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $20 by card for their own spot and one guest. Staff made them host, which issued $10 in game credit for their own spot; the guest's $10 is still returnable. Staff then either remove the host designation or make another player host (one case for each), and then assign the first player as host again on the same booking. The API returns 200 and the player is host again. The booking stays confirmed. The same $10 host credit stays fully available, no second host credit is issued, the card payment stays unchanged, and no refund is made.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R4, R50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host_credits.py:324</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When the host designation is removed or replaced, take back the $10 host credit.<br>(2) When the same player is assigned again, treat it as a new assignment that earns its own credit, so a second $10 host credit is issued.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>official_game_roster_service.py</code><br>(2) <code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">194</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 57</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A game has a host whom staff added without payment, and another player who paid $10 by card for their own spot. Staff make the paid player host. Saving fails in one of two places (one case for each): saving the $10 credit fails, or saving the host-assignment action fails after the credit was prepared. The API returns 409 with "Game could not be saved." The original host stays host. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed, so no host credit or host-change notice remains, and no host-assignment action is saved.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host_credits.py:496</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) Save the host change on its own before saving the credit, so when saving the credit fails, the paid player is still made host.<br>(2) Save the prepared $10 credit on its own before saving the assignment, so when saving the host-assignment action fails, the credit remains.<br>(3) Save the host-assignment action or send the host-change notices before the whole assignment is saved, so they remain after saving fails.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>official_game_roster_service.py</code><br>(2) <code>official_game_roster_service.py</code><br>(3) <code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">206</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 9</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game has 6 of 6 spots filled, all by players whom staff added without payment. Staff assign one of them as host. The API returns 200 and the player becomes host. The game still has 6 bookings and 6 roster rows, and the bookings and roster spots stay unchanged. No game credit is issued, because the player's own spot is free.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R4, R43, R50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host_credits.py:225</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff assign the host, refuse a confirmed player because the game is full.<br>(2) When staff assign the host, issue a $10 credit for the player's free spot.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>official_game_roster_service.py</code><br>(2) <code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">210</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 52 (shared with F31)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">One person hosts a game that starts two days out. A second game starts two hours later and has no host. Staff assign the same person as host of the second game. Before that assignment is saved, another staff request on a separate connection edits the first game's time to match the second game's time. The assignment returns 200. The edit waits for the assignment to finish, then returns 409 with "This person already hosts an official game at an overlapping time." The person hosts both games, and the first game keeps its original times.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R45</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host_overlap_race.py:242</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff save the time edit, check for overlapping hosted games without locking the host's account, so the edit does not wait, both requests succeed, and the person hosts two overlapping games.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">233</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 56</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot. Staff made them host, which returned that $10 as game credit, and then removed the host designation. Staff search for that player to make them host again. The result says the player can become host and that no credit applies, because their spot was already credited.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R43, R50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host_credits.py:354</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When working out whether a search result can become host, say every paid spot earns game credit, including one already credited.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">235</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 9</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff added a player without payment, and the clock is one microsecond before the game's scheduled start. Staff search for that player to make them host. The result says the player can become host and gives no reason against it.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R43</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host.py:637</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When working out whether a search result can become host, treat the game as started one microsecond early.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">244</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 61</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game. A player paid $10 by card for their own spot, and staff later issued $10 of game credit to the player for that booking from the money pages. Staff search for the player to make them host. The result says the player can become host and that no credit applies.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R43, R50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host_credits.py:385</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When working out whether a search result earns host credit, check only whether the spot was credited by an earlier host assignment, so the player is offered credit.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">245</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 61</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Same setup as row 244. Staff assign the player as host. The API returns 200, and the player is host. No host credit is issued, the earlier $10 credit is unchanged, no refund is made, and the player's spot, booking, and payment are unchanged.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host_credits.py:400</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff assign the host, credit the full spot price without subtracting value already credited.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">246</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 51</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">One person hosts two official games: one starts two days out and the other two hours later. Staff use the general game edit to move the first game so it runs from 30 minutes before to 30 minutes after the second game's start. The API returns 409 with "This person already hosts an official game at an overlapping time." The first game keeps its original start and end times. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R44, R45</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host_overlap_race.py:134</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff save the time change through the general game edit, skip the host overlap check, so the overlapping time is saved.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">255</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 51</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Same two games as row 246. Staff use the general game edit to move the first game so it ends exactly when the second game starts. The API returns 200, and the first game has the new start and end times.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R44</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host_overlap_race.py:155</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff save the time change through the general game edit, count games that end when the other starts as overlapping, so the edit is refused.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">268</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 61</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game. A player paid $10 by card for their own spot, and staff later issued $10 of game credit to the player for that card payment from the money pages, linked to the payment only, not to the booking. Staff search for the player to make them host. The result says the player can become host and that no credit applies.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R43, R50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host_credits.py:447</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When working out what the booking can still return, count only game credit linked to the booking, so the player is offered credit.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">269</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 61</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Same setup as row 268. Staff assign the player as host. The API returns 200, and the player is host. No host credit is issued, the earlier $10 credit is unchanged, no refund is made, and the player's spot, booking, and payment are unchanged.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host_credits.py:462</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When working out what the booking can still return, count only game credit linked to the booking, so a $10 host credit is issued.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
  </tbody>
</table>

**Frontend tests:**

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">Test #</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Scenario</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 27%; text-align: left;">Expected result</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 8%; text-align: left;">Requirements</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Test</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 22%; text-align: left;">Failure check</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">File broken</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">20</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 7</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The game has no host, and Jordan Lee is a staff-added player on the roster. On the Roster tab, staff search the host field for "Jor"; Jordan Lee's result says "On roster". Staff choose Jordan Lee and click Assign host. The "Assign Jordan Lee as host?" confirmation appears, and no host request has been sent yet. Staff confirm. The page shows "Host updated.", one host request is sent with Jordan Lee's user ID, and the Host panel shows Jordan Lee as the current host.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R4</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">roster.test.jsx:290</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff click Assign host, send the host request right away without asking for confirmation.<br>(2) When staff confirm, send a different user's ID.<br>(3) After the host request succeeds, keep showing the previous host state.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>AdminOfficialGameHostPanel.jsx</code><br>(2) <code>AdminOfficialGameHostPanel.jsx</code><br>(3) <code>AdminOfficialGameHostPanel.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">21</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 9</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">An open game has User 6 as host, and Player 1 is only waitlisted: they joined for two when the game was full, and the one spot that opened since does not fit them. Staff search the host field. The results show User 1 as "Spot not confirmed", User 2 as "Hosts an overlapping game", User 3 as "Inactive user", and User 6 as "Current host", and those four cannot be chosen. User 5, who is eligible, can be chosen.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R43</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">roster.test.jsx:448</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When the page lists host search results, let results that cannot become host be chosen.<br>(2) When the page lists host search results, show no reason next to a user who cannot become host.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>AdminOfficialGameHostPanel.jsx</code><br>(2) <code>AdminOfficialGameHostPanel.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">22</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 12</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The roster has one player, and Sam Rivera is not on it. Staff search the host field for "Sam"; Sam Rivera's result says "Added free". Staff choose Sam Rivera, click Assign host, and confirm in the "Add Sam Rivera to the roster for free and make them host?" dialog. The page shows "Host updated." The Active roster then lists Player 1 and Sam Rivera, and the Host panel shows Sam Rivera as the current host.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R4</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">roster.test.jsx:323</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">After the host request succeeds, do not reload the roster, so Sam Rivera is missing from it.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGamePage.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">23</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 17</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The game's host, Player 5, has a suspended account. Staff open the Roster tab. The Host panel shows Player 5 with the mark Suspended.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R10</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">roster.test.jsx:602</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the page builds the Host panel, ignore the host's account status, so no Suspended mark appears.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGameHostPanel.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">24</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 15</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The game has no host. Staff search the host field, choose User 5, click Assign host, and confirm, but the game starts just before the request arrives. The API answers 409 with "Host can only be assigned before the game starts." The page shows that message, and the Host panel still says "No host assigned".</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R6</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">roster.test.jsx:573</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the host request is rejected, show no message.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGamePage.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">25</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 13</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The game has no host. Staff search the host field, choose User 5, click Assign host, and confirm. The API answers 409 with "This person already hosts an official game at an overlapping time." The page shows that message, and the Host panel still says "No host assigned".</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R44</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">roster.test.jsx:573</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the host request is rejected, show a general error instead of the server's message.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGamePage.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">67</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 9</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The game is full (6 of 6 spots), has started, or is cancelled (one case for each). Staff search the host field for User 5. The result shows "Game is full", "Game already started", or "Game cannot change host" for that game, and it cannot be chosen.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R43</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">roster.test.jsx:491</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When the page lists host search results, let results that cannot become host be chosen.<br>(2) When the page lists host search results, show no reason next to a user who cannot become host.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>AdminOfficialGameHostPanel.jsx</code><br>(2) <code>AdminOfficialGameHostPanel.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">96</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 10</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game has no host and 12 of 14 spots filled. Player 1 paid for their own spot, and the host search says assigning them gives game credit. Staff search the host field, and Player 1's result can be chosen. Staff choose Player 1 and click Assign host. The "Assign Player 1 as host?" confirmation explains that their own spot will be returned as game credit, and no host request has been sent yet. Staff confirm. The page shows "Host updated." One host request is sent with Player 1's user ID. The Host panel shows Player 1 as host, and the Active roster lists the same 12 players.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R4, R50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">roster.test.jsx:354</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When the page lists host search results, disable Player 1 because their spot was paid, so they cannot be chosen.<br>(2) In the confirmation, leave out the explanation of the game credit.<br>(3) When staff click Assign host, send the host request before staff confirm.<br>(4) After the host request succeeds, add a new roster row or keep showing no host.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>AdminOfficialGameHostPanel.jsx</code><br>(2) <code>AdminOfficialGameHostPanel.jsx</code><br>(3) <code>AdminOfficialGameHostPanel.jsx</code><br>(4) <code>AdminOfficialGameHostPanel.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">97</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 57</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">User 6, a staff-added player, is host. User 1 paid for their own spot, and the host search says assigning them gives game credit. Staff choose User 1, click Assign host, and confirm. The API answers 409 with "Game could not be saved." The page shows that message, the Host panel still shows User 6 as host, and no "Host updated." message appears.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">roster.test.jsx:417</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When the host request fails, show no message.<br>(2) When the host request fails, treat it as a success: change the Host panel or show "Host updated."</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>AdminOfficialGamePage.jsx</code><br>(2) <code>AdminOfficialGamePage.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">106</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 11</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The game has no host. Player 1's own spot is free, and the host search says no credit applies. Staff choose Player 1 and click Assign host. The "Assign Player 1 as host?" confirmation appears and says nothing about game credit.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">roster.test.jsx:394</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">In the host confirmation, explain the game credit for every player.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGameHostPanel.jsx</code></td>
    </tr>
  </tbody>
</table>

**Also retest:**

- **Create Official Game (F29):** frontend tests, for the shared game response
  with host account status
- **Edit Official Game (F31):** frontend tests, for the shared game response
  with host account status; shared host lock from its PATCH route, backend
  rows 161, 162, 166, and 210
- **Credits (F48):** new grant and search projection
- **Credit Detail (F49):** new grant and search projection
- **Game Details (F16):** leave and guest-return tests, for the booking value
  that counts payment-linked staff credit
- **This page, Group 1:** Money tab, for the new grant and search projection
- **This page, Groups 6–9:** cases covering credit already returned before
  removal, withdrawal, or cancellation
- **Backend fields check:** shared game response with host account status; new
  grant and search projection
- **Migration checks:** model and DDL consistency, if the credit reason
  changes
- **Create Official Game (F29):** a new official game starts with no host
- **Edit Official Game (F31):** it cannot set or clear the host, and a time
  change cannot overlap another game the host hosts
- **General game edit (staff `PATCH /games/{id}`):** it cannot set or clear
  the host, and a time change cannot overlap another game the host hosts
- **Profile (F12):** deleting an account clears the person as host of future
  official games, and the games stay scheduled
- **User Detail (F40):** staff deletion of an account is refused while the
  person hosts a future official game

### Group 5 — Host removal

**Requirements:**

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">#</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Spec section</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Requirement</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">In the code?</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 30%; text-align: left;">What's missing</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R5</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.4</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff remove the current host designation with a required reason of up to 1,000 characters; the person stays on the roster</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R11</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.4; F40 User Detail 3.12</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff remove a suspended host with the ordinary host removal and reason; the game continues without a host, every booking stays confirmed, and only the removed host is notified; nothing cancels or reassigns the game automatically</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
  </tbody>
</table>

**Backend tests:**

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">Test #</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Scenario</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 27%; text-align: left;">Expected result</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 8%; text-align: left;">Requirements</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Test</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 22%; text-align: left;">Failure check</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">File broken</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">66</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 16</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff added a player and made them host. One microsecond before the game starts, staff remove the host designation with a reason of 999 or 1,000 characters (one case for each). The API returns 200. The game stays active without a host. The person's roster spot and booking stay confirmed. The host-removal action names the person and saves the reason as given.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R5</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host_removal.py:78</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff remove the host, refuse a 1,000-character reason.<br>(2) When staff remove the host, also cancel the person's roster spot.<br>(3) When staff remove the host, save the host-removal action but leave the person as host.<br>(4) When staff remove the host, clear the host but skip saving the host-removal action.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>admin_official_game_schema.py</code><br>(2) <code>official_game_roster_service.py</code><br>(3) <code>official_game_roster_service.py</code><br>(4) <code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">67</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 16</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff added a player and made them host. Staff remove the host designation with no reason, an empty reason, or a reason of 1,001 characters (one case for each). The API returns 422. The player stays host. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed, and no host-removal action is saved.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R5</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host_removal.py:104</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff remove the host, make the reason optional with no length limit, so each request succeeds.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>admin_official_game_schema.py</code>, <code>official_game_roster_service.py</code>, <code>admin_record_rules.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">68</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 16</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff added a player and made them host. Staff remove the host designation with a reason made only of spaces. The API returns 400 with "reason is required." The player stays host. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed, and no host-removal action is saved.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R5</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host_removal.py:123</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff remove the host, accept a reason made only of spaces.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">69</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 17</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff added a player without payment and made them host. The host had paid $10 by card for one guest. Two other players are confirmed: one added by staff and one who paid by card. The host's account is then suspended. Staff remove the host designation with a reason. The API returns 200. The game stays active without a host. All three bookings stay confirmed, and all four roster spots stay confirmed, including the former host and their guest.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R11</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host_removal.py:138</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff remove a suspended host's designation, also cancel that person's booking.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">70</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 17</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Same setup as row 69: a suspended host with a paid guest and two other confirmed players. Staff remove the host designation with a reason. The only new notice is one host-removed notice to the removed host, linked to the game. No one else receives a notice.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R11</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host_removal.py:170</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff remove a suspended host's designation, send a notice to every confirmed player.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
  </tbody>
</table>

**Frontend tests:**

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">Test #</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Scenario</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 27%; text-align: left;">Expected result</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 8%; text-align: left;">Requirements</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Test</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 22%; text-align: left;">Failure check</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">File broken</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 16</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The game's host is a staff-added player. On the Roster tab, staff open Remove host. With an empty reason, the Remove host confirm button is disabled. With a reason of only spaces, it stays disabled. After staff type "Host asked to step down", it is enabled.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R5</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">roster.test.jsx:518</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">In the Remove host dialog, enable the confirm button while the reason is empty.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">AdminOfficialGameHostPanel.jsx</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">27</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 16</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The game's host is a staff-added player. Staff open Remove host and paste a 1,001-character reason. The field keeps only the first 1,000 characters.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R5</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">roster.test.jsx:535</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">In the Remove host dialog, remove the reason's 1,000-character limit.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">AdminOfficialGameHostPanel.jsx</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">28</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 16</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The game's host is Player 5, a staff-added player. Staff open Remove host, type "Host asked to step down", and confirm. The page shows "Host removed." One removal request is sent with that reason. The Host panel then says "No host assigned", and Player 5 is still in the Active roster.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R5</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">roster.test.jsx:549</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff confirm Remove host, send the request without the reason.<br>(2) After the host is removed, keep showing Player 5 as the host.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>AdminOfficialGameHostPanel.jsx</code><br>(2) <code>AdminOfficialGamePage.jsx</code></td>
    </tr>
  </tbody>
</table>

**Also retest:**

- **Game Details (F16):** a host who leaves is cleared as host, and the game
  continues without a host
- **Profile (F12):** deleting the host's account clears the designation, and
  the game is not cancelled
- **This page, Group 6:** removing the host as a player clears the designation
- **This page, Group 7:** processing the host's request to leave clears the
  designation

### Group 6 — Player removal

**Requirements:**

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">#</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Spec section</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Requirement</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">In the code?</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 30%; text-align: left;">What's missing</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R7</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.4, 3.5</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Removing the current host as a player also clears the host designation in the same change; the preview says so, and the person gets the removal notice instead of a host-removed notice, with any refund or credit notice a removed player gets</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R16</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.5</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Every removal starts with a preview that changes nothing and shows the affected booking and party, cash and credit impact, existing refunds, and the removal outcome</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R17</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.5</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When an automatic outcome is available, staff enter a required reason of up to 1,000 characters and confirm; removal requires recent identity confirmation</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R18</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.5</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The removal outcome follows how the booking was paid: remove only, release the checkout hold, refund cash, restore credit, or refund cash and restore credit; when the player already got part of the booking back, it returns only what the booking paid and has not had back, credit first</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R19</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.5</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Cases that cannot be handled automatically, such as active refunds, payments still processing, or paid guests needing manual allocation, cannot be executed from the preview; a booking with a guest still in checkout cannot be removed until that checkout ends</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R20</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.5</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">If the game changed after the preview, the removal is rejected before any money moves</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R21</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.5</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Credits are handled before cash refunds</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R22</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.5</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A failed refund or credit return creates a Money Issue instead of marking the booking refunded or the credit returned; a refund Stripe has not confirmed yet shows as in progress with its amount and needs no Money Issue review; a removal that succeeds after an earlier credit failure needs no Money Issue review because of it</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R23</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.5</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Opening a spot can promote the waitlist</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R24</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.5</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The removed player, or the booking owner for a guest, is notified</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R51</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.4, 3.5</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Count the host credit when staff remove the party. Return only any eligible value left on the booking.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R52</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.5</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff can remove players only from an active, published game before it starts; from the start time on, or once the game is no longer active, the preview explains why and offers no confirmation, and a removal confirmed anyway is rejected with nothing changed</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
  </tbody>
</table>

**Backend tests:**

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">Test #</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Scenario</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 27%; text-align: left;">Expected result</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 8%; text-align: left;">Requirements</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Test</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 22%; text-align: left;">Failure check</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">File broken</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">71</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 20</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot. Staff open the player's removal preview. The preview shows the booking with its $10 total, a party of just that player (marked as selected), a $10 card refund, and one automatic outcome: refund the card and remove the party. Opening the preview changes nothing. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R16</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:143</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff open the removal preview, show a $0 card refund.<br>(2) When staff open the removal preview, also mark the player as removed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>official_game_player_removal_service.py</code><br>(2) <code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">72</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 20</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">In a $5 game, a player paid $10 by card for their own spot and one guest. The player then removed the guest from Game Details and chose a card refund, and Stripe confirmed the $5 refund. Staff open the player's removal preview. The preview lists the existing refund as succeeded and shows $5 already refunded.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R16</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:1226</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff open the removal preview, leave out the refunds already made.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">73</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 20</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot. Staff confirm the player's removal with a reason of 999 or 1,000 characters (one case for each, each with its own game and booking). Each returns 200 and creates one $10 approved removal refund, linked to the booking and its card payment.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R18</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:174</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff confirm the removal, refuse a 1,000-character reason.<br>(2) When staff confirm the removal, remove the player without creating the $10 refund.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>admin_official_game_schema.py</code><br>(2) <code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">74</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 20</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $20 by card for their own spot and one guest. Staff confirm the player's removal. The API returns 200. The player's and the guest's roster spots are both marked removed, and the booking is cancelled.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R18</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:340</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff confirm the removal, create the refund but leave the roster spots confirmed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">75</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 20</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot. Staff confirm the player's removal. The player receives exactly one player-removed notice, linked to the game.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R24</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:401</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff confirm the removal, send no notice.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_notification_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">76</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 20</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A game has 10 of 10 spots filled: one player who paid $10 by card and nine players staff added. Staff remove the card-paid player. The API returns 200, and the roster count drops to 9, opening a spot.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R18</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:417</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff confirm the removal, leave the removed player's roster spot active, so the count stays at 10.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">77</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 30</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot, and staff opened the removal preview. Staff last signed in 24 hours ago. Staff confirm the removal. The API returns 403 with the code AUTH.RECENT_AUTH_REQUIRED and "Confirm your identity to continue." No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R17</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:435</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff confirm a removal, skip the recent sign-in check, so the removal goes ahead.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>admin_official_game_routes.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">78</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 20</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot, and staff opened the removal preview. Staff confirm the removal with no reason, an empty reason, or a reason of 1,001 characters (one case for each). The API returns 422. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R17</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:470</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff confirm a removal, make the reason optional with no length limit, so each removal goes ahead.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>admin_official_game_schema.py</code>, <code>official_game_player_removal_service.py</code>, <code>admin_record_rules.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">79</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 20</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot. Staff confirm the removal with a reason made only of spaces. The API returns 400 with "reason is required." No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R17</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:497</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff confirm a removal, accept a reason made only of spaces.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">80</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 21</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 entirely with game credit they held, leaving a $0 balance. Staff remove the player. The API returns 200. The $10 credit use is restored, and the player's credit balance goes back to $10. No refund is created.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R18</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:514</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff remove the credit-paid player, skip restoring the game credit, so the $10 is not returned (there is no card payment to refund).</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">81</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 22</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid for their $10 spot with $4 of game credit and $6 by card. Staff remove the player. The API returns 200. A $6 approved removal refund is created against the card payment. The $4 credit use is restored, and the player's credit balance goes back to $4.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R18</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:560</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff remove the player, refund only the card part and skip restoring the $4 credit.<br>(2) When staff remove the player, restore the $4 credit but skip the $6 card refund.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>official_game_player_removal_service.py</code><br>(2) <code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">82</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 22</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid for their $10 spot with $4 of game credit and $6 by card. Staff remove the player. The API returns 200. The $4 credit is restored first, and the $6 card refund is made after it.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R21</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:585</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff remove the player, make the card refund first and restore the credit afterward, still doing both.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">83</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 23</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player is in the middle of checkout: Stripe still needs the card confirmed, so the booking and roster spot are waiting for payment. Staff remove the player. The API returns 200 with the outcome release the checkout hold and remove the party. The roster spot is marked removed, the booking is cancelled and its hold released, and the waiting card payment is marked failed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R18</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:632</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff remove the player, leave the checkout hold in place.<br>(2) When staff remove the player, release the checkout hold but leave the card payment waiting.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>official_game_player_removal_service.py</code><br>(2) <code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">84</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 23</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player is in the middle of checkout with $5 of game credit reserved for the booking, leaving a $0 balance. Staff remove the player. The API returns 200. The $5 reservation is released, and the player's credit balance goes back to $5.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R18</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:664</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff remove the player, release the checkout hold but keep the $5 credit reserved.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">85</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 23</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player is in the middle of checkout. Staff remove the player. The API returns 200, and the player receives exactly one player-removed notice, linked to the game.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R24</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:683</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff remove a player during a checkout hold, send no notice.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">86</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 25</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A game has 6 of 6 spots filled by players who each paid by card. Another player joined the waitlist with a saved card and accepted auto-charge, so their entry is active. Staff remove one of the confirmed players. The API returns 200 and names the waiting player's entry as advanced, and that entry is no longer active.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R23</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:699</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff remove the player, skip waitlist promotion, so the waiting entry stays active.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">87</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 24</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">In a free game, a player booked their own spot and one guest through checkout, and staff added another player. Staff remove only the guest. The API returns 200. The only new notice is one notice to the booking owner, titled "Guest removed" and linked to the game. No one else receives a notice.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R24</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:730</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff remove the guest, send no notice.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_notification_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">88</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 24</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">In a free game, a player booked their own spot and one guest through checkout at no charge. Staff remove only the guest. The API returns 200 and reports only the guest as removed. The guest's roster spot is marked removed, the owner stays confirmed, and the booking is partially cancelled with a party of 1. No refund or credit use is created.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R18</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:821</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff remove the guest, remove the whole booking, including the owner.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">89</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 24</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff added a player to a $10 game without payment. Staff remove that player. The API returns 200 with the outcome remove only. The roster spot is marked removed and the booking is cancelled. No refund, game credit, or credit use is created.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R18</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:846</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff remove the staff-added player, treat the booking as card-paid, so the outcome is a card refund instead of remove only.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">90</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff added a player without payment and made them host. Staff open that player's removal preview. The preview offers the automatic outcome remove only and says the host designation will also be removed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R7</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:874</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff open the removal preview for the host, leave out that the host designation will be removed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">91</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff added a player without payment and made them host. Staff confirm that player's removal. The API returns 200. In the same change, the roster spot is marked removed and the host designation clears. The game stays active without a host.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R7</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:893</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff remove the host as a player, keep the host designation.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">92</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff added a player without payment and made them host. Staff confirm that player's removal. The only new notice is one player-removed notice to the former host, linked to the game. No host-removed notice is sent.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R7</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:911</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff remove the host as a player, also send the host-removed notice.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">93</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 27</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $20 by card for their own spot and one guest. The player then removed the guest from Game Details and chose a card refund, which is still being processed. Staff open the player's removal preview. The preview offers no outcome and gives the reason "A refund is already pending or processing for this booking."</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R19</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:986</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff open the removal preview, ignore refunds still being processed, so an automatic outcome is offered.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">94</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 27</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $30 by card for their own spot and two guests. Staff open the removal preview for one of the guests. The preview offers no outcome and gives the reason "Payment and credit are stored for the whole booking, so one paid guest cannot be allocated automatically."</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R19</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:1010</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff open the removal preview for one paid guest, work out that guest's share of the payment automatically and offer a refund outcome.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">95</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 27</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $20 by card for their own spot and one guest. Staff open the guest's removal preview, which offers no outcome. Staff confirm a card refund outcome anyway. The API returns 409 with "This removal outcome cannot be executed automatically." No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R19</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:1034</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff confirm a removal, skip checking that the preview offered the chosen outcome, so the guest is removed and refunded.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">96</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 28</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot, and staff opened the player's removal preview. The player then adds a paid guest. Staff confirm with the old preview. The API returns 409 with "Removal impact changed. Review the latest preview before confirming." The booking keeps its new party size and total. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R20</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:1062</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff confirm a removal, skip comparing the preview with the current booking, so the removal goes ahead with the old preview.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">97</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 29</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot. Staff remove the player, which creates a $10 refund. Stripe then reports that the refund failed. The refund is marked failed, and one refund-failed Money Issue is created for it. Neither the booking nor the card payment is marked refunded.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R22</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:1084</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When Stripe reports the refund failed, mark the refund succeeded instead.<br>(2) When Stripe reports the refund failed, mark it failed but create no Money Issue.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>refund_fulfillment_service.py</code><br>(2) <code>refund_fulfillment_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">98</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 29 (shared with F50)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 entirely with game credit they held, and the removal preview offers restore credit and remove the party. Staff confirm, and restoring the credit fails. The API returns 409. The player's roster spot and booking stay confirmed, the credit use stays redeemed, and the player's credit balance stays $0. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed. One credit-restore Money Issue is created for the booking.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R22</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:1184</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When restoring the credit fails, remove the player anyway.<br>(2) When restoring the credit fails, refuse the removal but create no Money Issue.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>official_game_player_removal_service.py</code><br>(2) <code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">175</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 53</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">An active staff member added themselves to the game as a player. They confirm their own removal with a valid preview, reason, and recent sign-in. Their roster spot is marked removed and their booking is cancelled. The only new notice is one player-removed notice to them, linked to the game, their booking, and their roster spot.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R24</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:754</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the staff member removing the player is the removed player, skip the player-removed notice.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">176</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 53</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">In a free game, an active staff member booked their own spot and one guest through checkout. They remove the guest with a valid preview, reason, and recent sign-in. The guest's spot is marked removed, the booking is partially cancelled, and the staff member's own spot stays confirmed. The only new notice is one notice to the staff member as booking owner, titled "Guest removed" and linked to the booking and the guest's spot.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R24</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:785</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the staff member removing the guest owns the booking, skip the guest-removed notice.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">177</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 53</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">An active staff member added themselves to the game and made themselves host. They confirm their own removal as a player with a valid preview, reason, and recent sign-in. Their roster spot is marked removed and their booking is cancelled. The host designation clears and the game stays active. The only new notice is one player-removed notice to them; no host-removed notice is sent.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R7, R24</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:952</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When the staff member removes themselves as host and player, skip the player-removed notice.<br>(2) When the staff member removes themselves as host and player, also send the host-removed notice.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) —<br>(2) <code>official_game_player_removal_service.py</code>, <code>official_game_notification_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">195</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 58</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 for their own spot only, either by card or entirely with game credit they held (one case for each). Staff made them host, which returned that $10 as game credit, so nothing on the booking is left to return. Staff open the player's removal preview. It offers the automatic outcome, says the host designation will be removed, and shows no card refund and no game credit to return. Staff confirm. The game is left without a host and the booking is cancelled. No refund is made. No game credit is issued or restored, and the $10 host credit stays unchanged.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R7, R18, R50, R51</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:256</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff open the removal preview, offer no automatic outcome because the booking has a host credit.<br>(2) When staff open the removal preview, ignore the $10 host credit, so the preview shows the host's own $10 as still returnable.<br>(3) Leave the preview showing nothing to return. When staff confirm, ignore the $10 host credit, so the host's own $10 is returned again.<br>(4) When staff remove the host as a player, keep the host designation.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>official_game_player_removal_service.py</code><br>(2) <code>official_game_player_removal_service.py</code><br>(3) <code>official_game_player_removal_service.py</code><br>(4) <code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">199</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 58</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player held $18 in game credit and booked their own spot and one guest in a $10 game, paying $18 with game credit and $2 by card. Staff made them host, which returned $10 as game credit for their own spot. The guest's $10 is still returnable: $2 by card and $8 by game credit. Staff remove the party, and Stripe confirms the refund. Exactly $2 is refunded to the card and $8 is issued as new game credit. The player receives one refund notice titled "Refund and credit processed" that says "Your refund was processed and your game credit was added."</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R18, R51</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:363</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When the $2 refund completes, word the notice as if only a card refund was made, leaving out the $8 of new game credit.<br>(2) When staff remove the party, refund the $2 but skip issuing the $8 of new game credit.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) —<br>(2) <code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">201</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 58</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $20 by card: $10 for their own spot and $10 for a guest. Staff made them host, which returned their own spot's $10 as game credit. Only the guest's $10 is left to return. Staff open the player's removal preview. It offers the automatic outcome, says the host designation will be removed, and shows a $10 card refund and no game credit to return. Staff confirm. One $10 approved refund goes back to the card. The game is left without a host and the booking is cancelled. No game credit is issued or restored, and the $10 host credit stays unchanged.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R7, R18, R50, R51</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:282</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff open the removal preview, offer no automatic outcome because the booking has a host credit.<br>(2) When staff open the removal preview, ignore the $10 host credit, so the preview shows a $20 card refund.<br>(3) Leave the preview at $10. When staff confirm, ignore the $10 host credit, so $20 goes back to the card.<br>(4) Leave the preview at $10. When staff confirm, remove the party without refunding the guest's $10.<br>(5) When staff remove the host as a player, keep the host designation.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>official_game_player_removal_service.py</code><br>(2) <code>official_game_player_removal_service.py</code><br>(3) <code>official_game_player_removal_service.py</code><br>(4) <code>official_game_player_removal_service.py</code><br>(5) <code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">202</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 58</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $20 entirely with one $20 game credit: $10 for their own spot and $10 for a guest. Staff made them host, which returned their own spot's $10 as game credit. Only the guest's $10 is left to return, and the $20 credit use is too large to restore for it. Staff open the player's removal preview. It offers the automatic outcome, says the host designation will be removed, and shows $10 of new game credit to issue, no credit to restore, and no card refund. Staff confirm. The player receives one $10 new game credit. The game is left without a host and the booking is cancelled. No refund is made, the $20 credit use is not restored, and the $10 host credit stays unchanged.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R7, R18, R50, R51</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:309</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff open the removal preview, offer no automatic outcome because the booking has a host credit.<br>(2) When staff open the removal preview, ignore the $10 host credit, so the preview shows $20 of credit to restore.<br>(3) Leave the preview at $10 of new game credit. When staff confirm, ignore the $10 host credit, so the whole $20 credit use is restored.<br>(4) Leave the preview at $10 of new game credit. When staff confirm, remove the party without issuing the guest's $10.<br>(5) When staff remove the host as a player, keep the host designation.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>official_game_player_removal_service.py</code><br>(2) <code>official_game_player_removal_service.py</code><br>(3) <code>official_game_player_removal_service.py</code><br>(4) <code>official_game_player_removal_service.py</code><br>(5) <code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">217</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 22</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid for their $10 spot with $4 of game credit and $6 by card. Staff open the player's removal preview. It shows a $6 card refund, $4 of credit to restore, and one automatic outcome: refund the card, restore the credit, and remove the party.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R16</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:537</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff open the removal preview, show $0 of credit to restore.<br>(2) When staff open the removal preview, show a $0 card refund.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>official_game_player_removal_service.py</code><br>(2) <code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">227</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 20</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot. Staff confirm the player's removal, and Stripe has not yet confirmed the $10 refund. The API returns 200 with one $10 approved refund. The answer says no Money Issue review is needed and lists no Money Issue, and none is created.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R18, R22</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:200</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When building the removal answer, treat a refund still waiting for Stripe as needing Money Issue review.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">229</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 29 (shared with F50)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot, and the payment has no Stripe charge on record, so Stripe cannot be asked for the refund. Staff confirm the player's removal. The API returns 200. The player is marked removed and the booking is cancelled. The $10 refund is saved as failed, and one Money Issue is created for the missing Stripe charge. The answer says Money Issue review is needed and lists that issue. Neither the booking nor the card payment is marked refunded.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R22</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:1109</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When the payment has no Stripe charge, save the failed refund but create no Money Issue.<br>(2) When the payment has no Stripe charge, mark the booking refunded.<br>(3) When building the removal answer, say no Money Issue review is needed for the failed refund.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>official_game_player_removal_service.py</code><br>(2) <code>official_game_player_removal_service.py</code><br>(3) <code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">232</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 29 (shared with F50)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player is in the middle of checkout with $5 of game credit reserved for the booking. Staff confirm the player's removal, and releasing the $5 credit fails. The API returns 409 with "Reserved game credit could not be released. No player was removed; a Money Issue was created." No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed. One credit-release Money Issue is created for the booking.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R22</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:1145</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When releasing the reserved credit fails, remove the player anyway.<br>(2) When releasing the reserved credit fails, refuse the removal but create no Money Issue.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>official_game_player_removal_service.py</code><br>(2) <code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">240</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 59</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game. A player paid $10 by card for their own spot and then started adding one guest: $5 of their game credit is held for the guest, and Stripe is still waiting for the card to confirm the other $5. Staff open the player's removal preview. It offers no outcome and gives the reason "A guest is still in checkout for this booking. Try again once it finishes." No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R16, R19</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:1253</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff open the removal preview, skip the check for a guest still in checkout, so the preview gives the money support review reason instead.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">243</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 62</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game. A player paid for their place entirely with $10 of game credit. Staff confirm the player's removal, the credit cannot be restored, and the removal stops with a credit Money Issue. Staff open a new preview and confirm again, and the credit is restored. The API returns 200, the player is removed, the $10 is restored, and the Money Issue is resolved. The answer says no Money Issue review is needed and lists no Money Issue.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R22</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:1387</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When a removal succeeds after an earlier credit failure, list the Money Issue it resolved among the issues needing review.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">248</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 24</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A free game. A player booked their spot through checkout, paying nothing. Staff open the player's removal preview: it offers "remove_only" with $0 to refund or restore. Staff confirm. The API returns 200. The player is removed and the booking is cancelled. No refund, credit, or Money Issue is created, and the answer says no Money Issue review is needed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R18</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:1334</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff open the removal preview, treat a free booking marked paid as needing money support review, so no outcome is offered.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">251</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 27</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game. A player is in checkout, and Stripe is still processing their $10 card payment. Staff open the player's removal preview. It offers no outcome and gives the reason "A payment is processing. Wait for a final payment state before removal." No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R19</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:1305</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff open the removal preview, ignore payments still processing, so the player can be removed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">254</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 59</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Same setup as row 240: the guest is still in checkout with $5 of credit held. Staff send a removal confirmation anyway, with the outcome the booking would otherwise get. The API returns 409 with "This removal outcome cannot be executed automatically." No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R19</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:1277</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Leave the preview refusing the removal. When staff confirm anyway, skip the check for a guest still in checkout, so the player is removed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">257</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 23</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game. A player is in checkout with $5 of game credit held and Stripe waiting for the card to confirm the other $5. Staff remove the player. The API returns 200, and the answer reports $5 of credit released and no Money Issue review needed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R16, R18</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:1368</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When building the removal answer, leave out the credit released.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">261</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 63</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $5 game. A player paid $10 by card for their own spot and one guest, then removed the guest in Game Details with a card refund, and Stripe confirmed the $5 refund. Staff open the player's removal preview: it offers the automatic outcome of refunding the card and removing the party, with $5 card refundable, $0 credit to restore or issue, and no blocking reason. Staff confirm. The API returns 200. One more $5 refund is created for the card payment, the player is removed, the booking is cancelled, no credit is restored or issued, and no Money Issue is created.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R16, R18</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:1489</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff open the removal preview, treat any earlier refund as needing money support review, so no outcome is offered.<br>(2) When staff confirm the removal, remove the player without creating the $5 refund.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>official_game_player_removal_service.py</code><br>(2) <code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">262</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 63</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $5 game. A player paid $10 by card for their own spot and one guest, then removed the guest in Game Details choosing game credit, and got $5 of game credit for the guest. Staff open the player's removal preview: it offers the automatic outcome of refunding the card and removing the party, with $5 card refundable and $0 credit to restore or issue. Staff confirm. The API returns 200. One $5 refund is created for the card payment, no new game credit is issued, the player is removed, the booking is cancelled, and no Money Issue is created.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R16, R18</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:1504</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff open the removal preview, count the guest's $5 game credit as not given back, so the preview shows $10 card refundable.<br>(2) When staff confirm the removal, refund the whole $10 card payment, ignoring the guest's game credit.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>official_game_player_removal_service.py</code><br>(2) <code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">263</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 63</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $5 game. A player paid for their own spot and one guest with two $5 game credits, then removed the guest in Game Details choosing a refund, and one $5 credit use went back onto its credit. Staff open the player's removal preview: it offers the automatic outcome of restoring credit and removing the party, with $0 card refundable, $5 credit to restore, $0 credit to issue, and no blocking reason. Staff confirm. The API returns 200. The other $5 credit use goes back onto its credit, so both credits hold $5 again; no refund is created and no new game credit is issued; the player is removed, the booking is cancelled, and no Money Issue is created.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R16, R18</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:1537</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff open the removal preview, treat credit already restored as needing money support review, so no outcome is offered.<br>(2) When staff confirm the removal, remove the player without restoring the other $5 credit use.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>official_game_player_removal_service.py</code><br>(2) <code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">264</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 29</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $5 game. A player paid for their own spot and one guest with two $5 game credits, then removed the guest in Game Details choosing a refund, and one $5 credit use went back onto its credit. Staff confirm the player's removal, and restoring the other $5 credit use fails. The API returns 409 with "Game credit could not be restored. No player was removed; a Money Issue was created." One credit Money Issue is created, for the credit whose use is still spent; none is created for the credit already restored. The player stays confirmed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R22</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:1589</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When a credit return fails during a removal, create a credit Money Issue for every credit use on the booking, including the one already restored.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">270</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 63</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game. A player paid $10 by card for their own spot, and staff later issued $4 of game credit to the player for that card payment from the money pages, linked to the payment only. Staff open the player's removal preview: it offers the automatic outcome of refunding the card and removing the party, with $6 card refundable, $0 credit to restore or issue, and no blocking reason. Staff confirm. The API returns 200. One $6 refund is created for the card payment, no game credit is issued or restored, the $4 credit is unchanged, the player is removed, the booking is cancelled, and no Money Issue is created.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R16, R18</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:1521</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff open the removal preview, count only game credit linked to the booking, so it shows $10 card refundable.<br>(2) Leave the preview at $6. When staff confirm the removal, count only game credit linked to the booking, so $10 goes back to the card.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) —<br>(2) <code>booking_paid_value_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">273</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $20 for their own spot and one guest with one $20 game credit. Staff made them host, which returned their own spot's $10 as game credit. Staff remove the player, and $10 of new game credit is issued for the guest's spot. From the removal, the former host gets exactly two new notices, both linked to the game: the player-removed notice and the game credit notice for the guest's $10. No host-removed notice is sent.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R7</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:924</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff remove the host as a player, send only the player-removed notice, leaving out the game credit notice.<br>(2) When staff remove the host as a player, also send the host-removed notice.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>official_game_player_removal_service.py</code><br>(2) <code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">275</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 64</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot. One microsecond before the game starts, staff open the player's removal preview and confirm it. The preview offers the $10 card refund, and the confirmation returns 200. The player's roster spot is marked removed, and one $10 refund is created.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R52</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:1648</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff preview or confirm a removal, treat the game as started one microsecond early, so the removal is refused.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">official_game_player_removal_service.py</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">276</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 64</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot. The clock is at the game's scheduled start, or one microsecond after it (one case for each). Staff open the player's removal preview. It offers no outcome and gives the reason "Players can only be removed before the game starts." No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R52</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:1675</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff open the removal preview, skip the start-time check, so it offers the card refund.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">277</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 64</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot, and staff opened the player's removal preview before the game started. The clock is now at the game's scheduled start, or one microsecond after it (one case for each). Staff confirm the removal with that preview. The API returns 409 with "This removal outcome cannot be executed automatically." No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R52</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:1693</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff confirm the removal, skip the start-time check, so the player is removed and refunded after the start.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">278</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 64</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot. The game then becomes cancelled, completed, expired, or removed (one case for each). Staff open the player's removal preview. It offers no outcome and gives the reason "Players can only be removed from published active official games." No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R52</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:1716</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff open the removal preview, accept any game status.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">official_game_player_removal_service.py</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">279</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 64</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot, and staff opened the player's removal preview. The game then becomes cancelled, completed, expired, or removed (one case for each). Staff confirm the removal with that preview. The API returns 409 with "This removal outcome cannot be executed automatically." No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R52</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_removal.py:1735</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff confirm the removal, accept any game status, any start time, and the earlier preview, so the player is removed and refunded.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">official_game_player_removal_service.py</td>
    </tr>
  </tbody>
</table>

**Frontend tests:**

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">Test #</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Scenario</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 27%; text-align: left;">Expected result</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 8%; text-align: left;">Requirements</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Test</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 22%; text-align: left;">Failure check</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">File broken</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">29</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 20</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Player 1 booked their own spot and a guest at $5 each, paying $10 by card. Player 1 then removed the guest from Game Details and got the guest's $5 back by card. Staff open Player 1's removal preview. It shows the booking party as the scope, the booking Partially Cancelled and payment Partially Refunded, a $5 booking total, $10 cash collected, $5 cash refunded, $0 refund in progress, $5 cash refundable, $0 credit restorable, only Player 1, 1 spot opened, and the outcome Refund cash and remove party, with no blocking reason, and staff can enter a reason and confirm.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R16</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">removal.test.jsx:170</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the page builds the removal preview, leave out the refunds already made.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGameRemovalPreviewModal.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">30</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 20</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff open a removal preview that offers an automatic outcome. With an empty reason, Confirm removal is disabled. With a reason of only spaces, it stays disabled. After staff type "Player asked to leave", it is enabled.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R17</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">removal.test.jsx:325</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">In the removal preview, enable Confirm removal while the reason is empty.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">AdminOfficialGameRemovalPreviewModal.jsx</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">31</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 20</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff open a removal preview and paste a 1,001-character reason. The field keeps only the first 1,000 characters, and Confirm removal is enabled.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R17</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">removal.test.jsx:341</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">In the removal preview, remove the reason's 1,000-character limit.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">AdminOfficialGameRemovalPreviewModal.jsx</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">32</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 20</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff open a player's removal preview, type "Player asked to leave", and click Confirm removal. The server answers that a recent sign-in is required. The page shows Confirm identity, and staff confirm their identity. The page sends the removal again with the same preview token, the refund-cash outcome, and the reason. The preview then shows "Player removal completed" with 1 player removed and 1 refund queued.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R17</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">removal.test.jsx:356</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the server asks for a recent sign-in, skip the identity confirmation and do not send the removal again.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGamePage.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">33</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 30</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff open a player's removal preview, type a reason, and click Confirm removal. The server answers that a recent sign-in is required. Staff decline to confirm their identity. The page shows "Identity confirmation was cancelled." Only the first removal request was sent, the roster is not reloaded, no completion appears, and Confirm removal stays enabled.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R17</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">removal.test.jsx:411</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff decline identity confirmation, send the removal anyway.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGamePage.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">34</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Player 1, a staff-added player, is the host. Staff open Player 1's removal preview. It says "This player is the host. Removing them also removes the host designation, and the game continues without a host."</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R7</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">removal.test.jsx:253</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the page builds the removal preview, ignore that the removal clears the host designation, so the message is missing.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGameRemovalPreviewModal.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">35</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 27</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff open the removal preview of a booking that already has a refund in progress. The preview shows "Cannot proceed automatically. A refund is already pending or processing for this booking." It shows no reason field and no Confirm removal button.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R19</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">removal.test.jsx:278</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) In the removal preview, show Confirm removal for every preview, including one with no automatic outcome.<br>(2) In the removal preview, leave out the reason it cannot proceed automatically.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>AdminOfficialGameRemovalPreviewModal.jsx</code><br>(2) <code>AdminOfficialGameRemovalPreviewModal.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">36</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 28</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Player 1 paid $30 by card for their spot and a guest. Staff open Player 1's removal preview, which shows $30 cash refundable. Player 1 then removes the guest and gets $15 back by card. Staff type a reason and confirm. The API answers 409 with "Removal impact changed. Review the latest preview before confirming." The page shows that message, asks for the preview again, and shows the latest preview with $15 cash refundable.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R20</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">removal.test.jsx:433</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When the removal returns 409, close the preview without asking for the latest one.<br>(2) When the removal returns 409, load the latest preview but show no message.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>AdminOfficialGamePage.jsx</code><br>(2) <code>AdminOfficialGamePage.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">37</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 29</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff remove a player who paid $15 by card, and the payment has no Stripe charge on record. The result says the refund failed, needs follow-up, and created a Money Issue. The preview shows "Player removed, follow-up required" and "Money Issue review is required.", and the page status says "Player removed. Money Issue review is required."</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R22</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">removal.test.jsx:513</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the removal result needs follow-up, show the ordinary removal notice instead.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGamePage.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">99</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 58</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Player 1 is the host and has a guest, and both places were paid with game credit. Player 1's own spot was already credited when they became host, and the guest's $10 is due back as new game credit. Staff open Player 1's removal preview. It lists Player 1 and the guest, and shows 2 spots opened, $10 of game credit to issue, $0 credit restorable, and the outcome "Issue game credit and remove party".</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R16, R51</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">removal.test.jsx:129</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) In the removal preview, leave out the $10 of game credit to issue.<br>(2) In the removal preview, describe the outcome as restoring credit instead of issuing new game credit.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>AdminOfficialGameRemovalPreviewModal.jsx</code><br>(2) <code>AdminOfficialGameRemovalPreviewModal.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">100</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 58</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Same host and guest as row 99. Staff confirm the party's removal, and the server result reports Player 1 and the guest removed, $10 of new game credit issued, $0 restored, and no refunds. The preview shows "Player removal completed" with 2 players removed, $10 game credit issued, and $0 credit restored.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R51</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">removal.test.jsx:148</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the page builds the removal result, leave out the newly issued game credit, so the $10 is missing.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGameRemovalPreviewModal.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">107</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 20</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The roster has Player 1 and Player 2. Staff remove Player 1 and confirm their identity, and the result says the removal is completed. Staff close the preview. The Active roster lists only Player 2, History shows Player 1 as Removed, and the summary's roster count drops by one.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R12, R18</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">removal.test.jsx:383</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">After a removal succeeds, do not load the roster again, so Player 1 stays in the Active roster.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGamePage.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">110</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 23</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Player 1 is in checkout: the booking is pending payment, Stripe is waiting for the card to confirm $5, and $5 of game credit is held. Staff open Player 1's removal preview. It shows $5 of credit to release and the outcome "Release hold and remove party". No removal request is sent.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R16</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">removal.test.jsx:218</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">In the removal preview, leave out the credit to release.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGameRemovalPreviewModal.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">111</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 23</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Same checkout hold as row 110. Staff enter a reason and confirm, and the server result reports $5 of credit released. The page shows "Player removal completed" with $5 of credit released.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R18</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">removal.test.jsx:234</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the page builds the removal result, leave out the credit released.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGameRemovalPreviewModal.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">114</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 20</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff remove a player who paid $15 by card. The server answers that the player was removed with one $15 refund that Stripe has not confirmed yet, and that no Money Issue review is needed. The result shows the refund as "Refund in progress" with $15 and does not say Money Issue review is required.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R22</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">removal.test.jsx:540</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the page shows the removal result, show a refund still waiting for Stripe by its saved status instead of as in progress.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>adminOfficialGameFinancialPresentation.js</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">115</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 64</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff open a player's removal preview before the game starts, type a reason, and confirm, but the game starts just before the request arrives. The API answers 409 with "This removal outcome cannot be executed automatically." The page shows that message and asks for the preview again. The latest preview shows "Cannot proceed automatically." with the reason "Players can only be removed before the game starts.", and no longer shows the reason field or Confirm removal.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R52</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">removal.test.jsx:476</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the removal returns 409, keep showing the preview opened before the start, so Confirm removal stays available.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">AdminOfficialGamePage.jsx</td>
    </tr>
  </tbody>
</table>

**Also retest:**

- **This page, Group 7:** processing and retry tests, after the ordinary
  workflow is verified, for the shared party-removal, credit-issue,
  host-clearing, and notification logic; requests can still be processed after
  the game starts (backend rows 280 and 281)
- **Admin Action Log (F27):** its tests, for the review answer the removal
  action saves
- **Game Details (F16):** leaving and removing a guest return only what the
  booking paid and has not had back, credit before card
- **Profile (F12):** deleting an account frees the person's spots, clears them
  as host, and issues no refund or credit
- **Refund Detail (F47):** a staff refund retry never refunds more than the
  payment has left
- **Money Issues (F50):** a credit retry is refused for an issue from a
  removal, so the credit cannot come back while the player keeps the spot
- **Credits (F48):** staff credit issued for a booking counts as money already
  returned when the player is removed

### Group 7 — Changed-game removal requests

**Requirements:**

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">#</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Spec section</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Requirement</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">In the code?</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 30%; text-align: left;">What's missing</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R25</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.6, Database Architecture 3.4</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Review a game&#x27;s requests with their confirmed bookings and relief choices. Submission leaves participation and money alone. Enforce the booking&#x27;s game and one active request per booking.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.6; Database Architecture 3.4</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Authorize and revalidate change-related removal. Provide the chosen eligible relief exactly once, record processing, and enforce the request lifecycle, including failure, retry, and closure. A request cannot be processed while its booking has a guest still in checkout, or a payment or refund still in progress.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R53</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.6; F16 Game Details 4.2</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff can process a request to leave after the game starts, while the game is active and published; after the five-minute joining window, processing promotes no one from the waitlist; once the game is cancelled, completed, expired, or removed, no request can be processed</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
  </tbody>
</table>

**Backend tests:**

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">Test #</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Scenario</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 27%; text-align: left;">Expected result</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 8%; text-align: left;">Requirements</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Test</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 22%; text-align: left;">Failure check</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">File broken</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">99</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 31</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Two players each paid $10 by card for their own spot. Staff changed the game's skill level, and each player asked to leave: one chose a refund to the original payment method and the other chose game credit. Staff list the game's change requests. Each request shows the player's ID and email, the booking with its confirmed status, the party size of 1, the chosen relief, and the pending status. Both bookings stay confirmed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R25</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:300</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff list the change requests, leave out each booking's status.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">100</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 31 (shared with F16)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot. Staff changed the game's skill level, and the player asks to leave with a refund to the original payment method. After the request is submitted, the player's booking and roster spot stay confirmed. No refund, new game credit, or credit use exists.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R25</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:526</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When the player submits the request, remove them from the game.<br>(2) When the player submits the request, also refund their $10 to the card.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>game_change_removal_service.py</code><br>(2) <code>game_change_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">101</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 32</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot. After the game changed, they asked to leave with a refund to the original payment method. Staff process the request. The API returns 200. The player's roster spot is marked removed and the booking is cancelled. One $10 approved refund is created against the booking's card payment, with an operation key that names this request and that payment.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:580</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff process the request, remove the party without creating the refund.<br>(2) When staff process the request, create the refund but leave the party and booking confirmed.<br>(3) When staff process the request, give the refund an operation key that does not name the request.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>game_change_removal_processing_service.py</code><br>(2) <code>game_change_removal_processing_service.py</code><br>(3) <code>player_cancellation_return_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">102</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 32</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid for their $10 spot with $4 of game credit and $6 by card. After the game changed, they asked to leave with game credit. Staff process the request. The API returns 200. The player's roster spot is marked removed. The player receives $10 in new game credit with the changed-game reason, linked to the booking and to this request. No card refund is made, and the original $4 credit use is not restored.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:640</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When working out the new credit, use only the $6 card part, so $6 is issued.<br>(2) When staff process the request, also restore the original $4 credit use on top of the $10 new credit.<br>(3) When staff process the request, also refund the $6 card part.<br>(4) When staff process the request, issue the $10 credit but leave the party confirmed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>player_cancellation_return_service.py</code><br>(2) <code>player_cancellation_return_service.py</code><br>(3) <code>player_cancellation_return_service.py</code><br>(4) <code>game_change_removal_processing_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">103</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 32</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid for their $10 spot with $4 of game credit and $6 by card. After the game changed, they asked to leave with a refund to the original payment method. Staff process the request. The API returns 200. A $6 approved refund goes to the card, the $4 credit use is restored, and the player's credit balance goes back to $4. No new game credit is issued.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:661</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff process the request, skip the $6 card refund.<br>(2) When staff process the request, skip restoring the $4 credit use.<br>(3) When staff process the request, also issue new game credit on top of restoring the $4 credit use.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>player_cancellation_return_service.py</code><br>(2) <code>player_cancellation_return_service.py</code><br>(3) <code>player_cancellation_return_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">104</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 32</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot. After the game changed, they asked to leave with a refund to the original payment method. Twelve hours before the game, inside the usual 24-hour cutoff, staff process the request. The API returns 200, the player's roster spot is marked removed, and the full $10 is refunded.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:683</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff process the request, apply the usual 24-hour cancellation cutoff, so the late request returns nothing or is refused.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_change_removal_processing_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">105</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 32</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot. After the game changed, they asked to leave with a refund to the original payment method. Staff process the request with a reason of 999 or 1,000 characters (one case for each). The request saves the staff member who processed it and the time processing started; once Stripe confirms the refund, it also saves the time processing finished. One player-removal action is saved with the staff member, the game, the booking, the reason, the request, and the refund choice.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R17, R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:700</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff process the request, leave the processing staff member off the request.<br>(2) When staff process the request, skip saving the player-removal action.<br>(3) When staff process the request, refuse a 1,000-character reason.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>game_change_removal_processing_service.py</code><br>(2) <code>game_change_removal_processing_service.py</code><br>(3) <code>admin_official_game_schema.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">106</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 32</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot. After the game changed, they asked to leave with a refund to the original payment method. Staff process the request. The request stays processing until Stripe confirms the $10 refund, then becomes completed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:1030</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff process the request, mark it completed right away instead of waiting for the refund to succeed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_change_removal_processing_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">107</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 32</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot. After the game changed, they asked to leave with a refund to the original payment method. Staff process the request, and Stripe confirms the $10 refund. Staff then submit the same confirmation again from a tab left open. The second confirmation returns 409. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed by it, so there is still only one $10 refund, and only one player-removal action exists.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:1045</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff process a request, accept a request that was already processed, so a second removal and refund are made.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_change_removal_processing_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">108</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 33</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot. After the game changed, they asked to leave with a refund to the original payment method. Staff process the request, and Stripe declines the $10 refund. The request is marked failed, and one refund-failed Money Issue is created for the refund.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R22, R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:1078</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When Stripe declines the refund, leave the request processing instead of failed.<br>(2) When Stripe declines the refund, mark the request failed but create no Money Issue.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>game_change_removal_request_status_service.py</code><br>(2) <code>refund_fulfillment_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">109</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 33</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot. After the game changed, they asked to leave with a refund to the original payment method. Staff processed the request, but Stripe declined the refund, so the request is failed with a refund Money Issue. Staff retry the refund from the money pages with a reason, and Stripe completes it. The same request becomes completed. There is still only one refund, now succeeded, and only one request.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:1129</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the retried refund completes, leave the request failed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_change_removal_request_status_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">110</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 33 (shared with F50)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid for their $10 spot with $4 of game credit and $6 by card. After the game changed, they asked to leave with a refund to the original payment method. Staff process the request, and restoring the $4 credit fails. The API returns 409. The request is marked failed. The player stays confirmed, the credit use stays redeemed, and no refund or new credit is created. One open credit-restore Money Issue is created.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R22, R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:1185</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When restoring the credit fails, leave the request pending instead of failed.<br>(2) When restoring the credit fails, remove the player anyway.<br>(3) When restoring the credit fails, mark the credit as returned anyway.<br>(4) When restoring the credit fails, mark the request failed but create no Money Issue.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>game_change_removal_processing_service.py</code><br>(2) <code>game_change_removal_processing_service.py</code><br>(3) <code>game_change_removal_processing_service.py</code><br>(4) <code>game_change_removal_processing_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">111</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 33</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Same setup as row 110: restoring the $4 credit failed, so the request is failed with an open credit-restore Money Issue. Staff process the same request again, and Stripe confirms the $6 refund. The API returns 200. The player's roster spot is marked removed, the $4 credit is restored once, one $6 refund succeeds, no new credit is issued, the request is completed, and the Money Issue is resolved.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:1204</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When the request is processed again and succeeds, leave the credit-restore Money Issue open.<br>(2) When staff process the failed request again, refuse it as already processed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>game_change_removal_processing_service.py</code><br>(2) <code>game_change_removal_processing_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">112</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 34</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot. After the game changed, they asked to leave with a refund to the original payment method, and staff opened the preview. The player then left the game themselves from Game Details. Staff process the request with the earlier preview. The API returns 409 with "This request is no longer eligible because the booking is no longer confirmed for the player who asked to leave." The request is rejected, and a closing action is saved with the staff member and the reason. No money moves beyond what the player's own leave already did.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:1314</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff process the request, skip the check that the booking is still confirmed, so the request is processed.<br>(2) When staff process the request, refuse it but leave it pending, with no closing action.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>game_change_removal_processing_service.py</code><br>(2) <code>game_change_removal_processing_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">113</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 34</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot. After the game changed, they asked to leave with a refund to the original payment method, then left the game themselves from Game Details. Staff open the request's preview. The preview says the request cannot be processed and can only be closed, giving the reason "This request is no longer eligible because the booking is no longer confirmed for the player who asked to leave." The request stays pending. Opening the preview changes nothing. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R25</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:1334</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff open the preview of a request whose player left, offer processing.<br>(2) When staff open the preview of a request whose player left, also close the request.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>game_change_removal_processing_service.py</code><br>(2) <code>game_change_removal_processing_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">114</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 34</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot. After the game changed, they asked to leave with a refund to the original payment method, then left the game themselves from Game Details. Staff close the request with the reason "Player already left". The API returns 200 and the request is rejected. A closing action is saved with the staff member and the reason. No money moves beyond what the player's own leave already did.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:1358</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff close the request, skip saving the closing action.<br>(2) When staff close the request, save the closing action but leave the request pending.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>game_change_removal_processing_service.py</code><br>(2) <code>game_change_removal_processing_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">115</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 34</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot. After the game changed, they asked to leave with a refund to the original payment method, and they are still confirmed. Staff try to close the request. The API returns 409 with "This request can still be processed. Process it instead." The request stays pending and the player stays confirmed. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed, and no closing action is saved.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:1397</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff close a request, accept any pending request, including one that can still be processed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_change_removal_processing_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">116</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 32</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot. After the game changed, they asked to leave with a refund to the original payment method. Staff last signed in 24 hours ago. Staff process the request. The API returns 403 with the code AUTH.RECENT_AUTH_REQUIRED and "Confirm your identity to continue." The request stays pending and the player stays confirmed. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R17, R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:1540</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff process a request, skip the recent sign-in check, so the request is processed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>admin_official_game_routes.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">156</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 31</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Three players each paid $10 by card for their own spot. Staff changed the game's skill level, and each player asked to leave. Staff list the requests two at a time. The first page holds 2 requests and says more follow; the second page holds 1 and says no more follow. Each page reports the offset and the limit of 2. Across the pages, every request appears exactly once.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R25</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:347</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff list the change requests, ignore the offset and limit and return every request at once.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_change_removal_processing_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">157</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 31</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Two official games each have one player who asked to leave after the game changed. Staff list the first game's change requests. Only that game's request is listed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R25</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:402</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff list the change requests, return every game's requests.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_change_removal_processing_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">158</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 31</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player booked one official game. A change request is saved that names the player's booking but a different official game. The database refuses it, and no request is saved.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R25</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:418</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">In the change requests table, do not tie a request's game to its booking's game, so the mismatched request is saved.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>0066_create_game_change_removal_requests_table.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">183</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 31 (shared with F16)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot and asked to leave after the game changed. Their request is pending, processing, or failed (one case for each). A second pending request is then saved for the same booking. The database refuses it. Only the first request exists, and it keeps its status.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R25</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:485</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">In the one-active-request rule, leave out one of the active statuses (pending, processing, or failed), so a second request is saved.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>0066_create_game_change_removal_requests_table.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">184</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 32</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $20 by card for their own spot and one guest. Earlier, $5 of game credit linked to that booking was issued to them, and the booking is still confirmed. After the game changed, they asked to leave with a refund to the original payment method. Staff process the request. The API returns 200. Both roster spots are marked removed, and exactly $15 is refunded to the card. No new game credit is issued, and the earlier $5 credit stays unchanged and fully available.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:897</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When working out the value to return, leave out the paid guest, so $5 is refunded.<br>(2) When working out what the booking can still return, ignore the $5 already returned, so $20 is refunded.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>player_cancellation_return_service.py</code><br>(2) <code>booking_paid_value_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">185</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 33</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid for their $10 spot with $4 of game credit and $6 by card, and asked to leave with a refund to the original payment method after the game changed. Staff process the request, and restoring the $4 credit fails. The first attempt is paused after it undoes its money changes and before it records the failure. A second processing attempt starts on a separate connection and cannot claim the request: it times out waiting for the lock. The first attempt then finishes: it returns 409, the request is failed, the player stays confirmed, no refund exists, and one open credit-restore Money Issue exists. Staff then process the request again, and Stripe confirms the refund. The request is completed, the player is removed, only one request exists, one $6 refund succeeds, the $4 credit is restored once, and the Money Issue is resolved.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:1227</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When restoring the credit fails, release the locks on the game and the request after undoing the money changes and before recording the failure, so the second attempt can claim the request before the failure is recorded.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">game_change_removal_processing_service.py</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">186</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 32</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot and asked to leave after the game changed. That player, signed in recently but not an administrator, tries to process their own request. The API returns 403 with "Admin access required." The request stays pending, and the booking and roster spot stay confirmed. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed, and no player-removal action is saved.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:1562</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When a request is processed, accept a recently signed-in user without requiring the admin role.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>auth_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">187</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 34</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot, asked to leave after the game changed, and then left the game themselves from Game Details. Staff try to close the request with a reason made only of spaces and a tab. The API returns 400 with "reason is required." The request stays pending. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed, and no closing action is saved.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:1378</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff close a request, accept a reason made only of spaces.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_change_removal_processing_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">197</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 58</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $20 by card: $10 for their own spot and $10 for a guest. After the game details change, they ask to leave and choose a card refund. Before staff preview the request, staff make the player host, which returns $10 as game credit for the host's own spot. Only the guest's $10 is left to return. Staff preview the request. It shows $10 to return, all of it as a card refund. Staff confirm. Only the guest's $10 goes back to the original card, and the request completes once the refund succeeds. The host and guest are marked removed on the roster, and the game is left without a host. No new game credit is issued, and the original $10 host credit stays unchanged.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R26, R50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:942</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff preview the request, ignore the $10 host credit, so the preview shows a $20 card refund.<br>(2) Leave the preview at $10. When staff confirm, ignore the $10 host credit, so $20 goes back to the card.<br>(3) When staff confirm, remove the party but keep the player as the game's host.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>game_change_removal_processing_service.py</code><br>(2) <code>player_cancellation_return_service.py</code><br>(3) <code>game_change_removal_processing_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">205</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 58</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $20 by card: $10 for their own spot and $10 for a guest. After the game details change, they ask to leave and choose game credit. Before staff preview the request, staff make the player host, which returns $10 as game credit for the host's own spot. Only the guest's $10 is left to return. Staff preview the request. It shows $10 to return, all of it as new game credit. Staff confirm. The player receives $10 in new game credit for the guest's spot, and the request completes. The host and guest are marked removed on the roster, and the game is left without a host. No card refund is issued, and the original $10 host credit stays unchanged.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R26, R50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:970</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff preview the request, ignore the $10 host credit, so the preview shows $20 in new game credit.<br>(2) Leave the preview at $10. When staff confirm, ignore the $10 host credit, so the player receives $20 in new game credit.<br>(3) When staff confirm, remove the party but keep the player as the game's host.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>game_change_removal_processing_service.py</code><br>(2) <code>player_cancellation_return_service.py</code><br>(3) <code>game_change_removal_processing_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">207</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 31 (shared with F16)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot and asked to leave after the game changed. Their request is completed or rejected (one case for each). A second pending request is then saved for the same booking. The database accepts it. Both requests exist, and the first keeps its status.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R25</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:504</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">In the one-active-request rule, also count completed or rejected requests, so the new request is refused.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>0066_create_game_change_removal_requests_table.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">211</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 28</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $20 by card for their own spot and one guest. After the game changed, they asked to leave with a refund to the original payment method. Staff opened the request's preview, which shows a $20 card refund. The player then removed the guest from Game Details and took the guest's $10 back as game credit, so only $10 is left to return. Staff process the request with the earlier preview. The API returns 409 with "The request's removal impact changed. Review the latest preview." The request stays pending and the player stays confirmed. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R20, R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:833</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff process a request, skip comparing the preview with the current booking, so the request is processed with the old preview.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_change_removal_processing_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">212</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 32</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot. After the game changed, they asked to leave with a refund to the original payment method. Staff opened the request's preview. Staff process the request with no reason, an empty reason, or a reason of 1,001 characters (one case for each). The API returns 422. The request stays pending. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R17, R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:741</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff process a request, make the reason optional with no length limit, so each request is processed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>admin_official_game_schema.py</code>, <code>game_change_removal_processing_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">213</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 32</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot. After the game changed, they asked to leave with a refund to the original payment method. Staff process the request with a reason made only of spaces. The API returns 400 with "reason is required." The request stays pending. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R17, R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:760</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff process a request, accept a reason made only of spaces.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_change_removal_processing_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">214</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 34</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot. After the game changed, they asked to leave with a refund to the original payment method. They then left the game themselves from Game Details. Staff try to close the request with no reason or an empty reason (one case for each). The API returns 422. The request stays pending. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed. No closing action is saved.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:1417</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff close a request, make the reason optional, so the request is closed without one.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>admin_official_game_schema.py</code>, <code>game_change_removal_processing_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">215</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 31</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Three players of one game asked to leave at different times after the game changed. The first request is completed, the second is rejected, and the third, the newest, is still pending. Staff list the game's change requests. All three are listed with their statuses, newest first.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R25</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:375</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff list the change requests, leave out the completed and rejected ones.<br>(2) When staff list the change requests, return the oldest first.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>game_change_removal_processing_service.py</code><br>(2) <code>game_change_removal_processing_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">216</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 58</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot only. After the game changed, they asked to leave with either a card refund or game credit (one case for each). Before staff preview the request, staff make the player host, which returns that $10 as game credit, so nothing on the booking is left to return. Staff preview the request. It can be processed and shows $0 to return. Staff confirm. The request is completed right away. The player is marked removed on the roster, the booking is cancelled, and the game is left without a host. No card refund is made, no new game credit is issued, and the $10 host credit stays unchanged.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R26, R50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:1002</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff preview the request, ignore the $10 host credit, so the preview shows $10 to return.<br>(2) Leave the preview at $0. When staff confirm, ignore the $10 host credit, so the $10 is returned again.<br>(3) When staff confirm and nothing is left to return, leave the request processing instead of completed.<br>(4) When staff confirm, remove the player but keep them as the game's host.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>game_change_removal_processing_service.py</code><br>(2) <code>player_cancellation_return_service.py</code><br>(3) <code>game_change_removal_request_status_service.py</code><br>(4) <code>game_change_removal_processing_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">218</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 27</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $20 by card for their own spot and one guest. After the game changed, they asked to leave with a refund to the original payment method. They then removed the guest from Game Details and chose a card refund, which is still being processed. Staff open the request's preview. It says the request can be neither processed nor closed and gives the reason "A payment or refund is still in progress for this booking. Process the request once it finishes."</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R19, R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:858</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff open the request's preview, ignore refunds still being processed, so processing is offered.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_change_removal_processing_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">219</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 27</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Same setup as row 218: the guest's card refund is still being processed. Staff process the request anyway. The API returns 409 with "A payment or refund is still in progress for this booking. Process the request once it finishes." The request stays pending and the player stays confirmed. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R19, R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:878</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Leave the preview refusing to process. When staff process the request anyway, skip the check for a refund still being processed, so the player is removed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_change_removal_processing_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">220</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 32</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot. After the game changed, they asked to leave with a refund to the original payment method. Staff process the request, and Stripe has not yet confirmed the refund. The player receives exactly one player-removed notice, linked to the game.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R24, R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:780</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff process the request, send no notice.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_change_removal_processing_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">221</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 25</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game has 6 of 6 spots filled by players who each paid by card. Another player joined the waitlist with a saved card and accepted auto-charge, so their entry is active. After the game changed, one of the confirmed players asked to leave with a refund to the original payment method. Staff process the request. The API returns 200, and the waiting player's entry is no longer active because it was advanced.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R23, R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:818</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff process the request, skip waitlist promotion, so the waiting entry stays active.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_change_removal_processing_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">222</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 34</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid for their $10 spot with $4 of game credit and $6 by card. After the game changed, they asked to leave with a refund to the original payment method. Staff processed the request, restoring the $4 credit failed, and the request was marked failed. The player then left the game themselves from Game Details. Staff close the request with the reason "Player already left". The API returns 200 and the request is rejected. A closing action is saved with the staff member and the reason. No money moves beyond what the player's own leave already did.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:1439</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff close a request, refuse one that failed because game credit could not be returned, as already processed.<br>(2) When staff close the failed request, save the closing action but leave the request failed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) —<br>(2) <code>game_change_removal_processing_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">223</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 34</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid for their $10 spot with $4 of game credit and $6 by card. After the game changed, they asked to leave with a refund to the original payment method. Staff processed the request, restoring the $4 credit failed, and the request was marked failed. The player then left the game themselves from Game Details. Staff open the request's preview. It says the request cannot be processed and can only be closed, giving the reason "This request is no longer eligible because the booking is no longer confirmed for the player who asked to leave." The request stays failed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R25, R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:1459</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff open the preview of a failed request whose player left, do not offer closing.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">224</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 34</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot. After the game changed, they asked to leave with a refund to the original payment method. Staff processed the request, which removed the player, and Stripe declined the $10 refund, so the request is failed. Staff try to close it with a reason. The API returns 409 with "A refund for this request failed. Retry it from Money Issues." The request stays failed. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed. No closing action is saved.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:1480</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff close a request, accept a failed one whose refund failed, so the request is closed while the player's refund is still owed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_change_removal_processing_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">225</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 34</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid for their $10 spot with $4 of game credit and $6 by card. After the game changed, they asked to leave with a refund to the original payment method. Staff processed the request, restoring the $4 credit failed, and the request was marked failed. The player is still confirmed. Staff try to close the request with a reason. The API returns 409 with "This request can still be processed. Process it instead." The request stays failed and the player stays confirmed. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed. No closing action is saved.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:1501</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff close a request, accept any request that failed because game credit could not be returned, including one whose player is still confirmed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_change_removal_processing_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">226</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 34</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid for their $10 spot with $4 of game credit and $6 by card. After the game changed, they asked to leave with a refund to the original payment method. Staff processed the request, restoring the $4 credit failed, and the request was marked failed. Staff opened the preview again, and the player then left the game themselves from Game Details. Staff process the request with that preview. The API returns 409 with "This request is no longer eligible because the booking is no longer confirmed for the player who asked to leave." The request is rejected, and a closing action is saved with the staff member and the reason. No money moves beyond what the player's own leave already did.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:1520</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff process a failed request whose player left, refuse it but leave it failed, with no closing action.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">231</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 33 (shared with F50)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot, and the payment has no Stripe charge on record, so Stripe cannot be asked for the refund. After the game changed, they asked to leave with a refund to the original payment method. Staff process the request. The API returns 200 and the player is marked removed. The $10 refund is saved as failed, one Money Issue is created for the missing Stripe charge, and the request is failed. The answer says Money Issue review is needed and lists that issue.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R22, R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:1095</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When the payment has no Stripe charge, save the failed refund but leave the request processing.<br>(2) When the payment has no Stripe charge, save the failed refund but create no Money Issue.<br>(3) When building the answer, say no Money Issue review is needed for the failed refund.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>game_change_removal_request_status_service.py</code><br>(2) <code>player_cancellation_return_service.py</code><br>(3) <code>game_change_removal_processing_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">239</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 59</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game. A player paid $10 by card for their own spot and then started adding one guest: $5 of their game credit is held for the guest, and Stripe is still waiting for the card to confirm the other $5. Before that, after the game changed, the player asked to leave with a refund to the original payment method. Staff process the request. The API returns 409 with "A guest is still in checkout for this booking. Try again once it finishes." The request stays pending, and the player and guest keep their places. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R19, R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:1609</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Leave the preview refusing to process. When staff process the request anyway, skip the check for a guest still in checkout, so the player is removed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_change_removal_processing_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">249</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 32</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game. Staff added a player for free. After the game changed, the player asked to leave with a refund to the original payment method. Staff process the request. The API returns 200. The player is removed, the request is completed, and nothing is refunded or credited.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:1666</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff process the request, treat a booking with nothing paid as having nothing it can return, so the request is refused.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_change_removal_processing_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">250</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 32</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game. A player paid for their place entirely with $10 of game credit. After the game changed, they asked to leave with a refund to the original payment method. Staff process the request. The API returns 200. The player is removed, the $10 credit use is restored, no card refund or new credit is made, and the request is completed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:1708</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff process the request, issue new game credit instead of restoring the player's credit use, so the $10 credit use is not restored.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>player_cancellation_return_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">252</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 59</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game. A player paid $10 by card for their own spot. After the game changed, they asked to leave with a refund to the original payment method. They then started adding one guest, and Stripe is still processing the guest's $10 card payment. Staff process the request. The API returns 409 with "A guest is still in checkout for this booking. Try again once it finishes." The request stays pending, and the player keeps their place. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R19, R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:1628</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff process the request, treat a guest whose payment Stripe is processing as a payment in progress, so the refusal gives the payment-in-progress reason.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_change_removal_processing_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">253</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 59</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Same setup as row 239: the guest is still in checkout with $5 of credit held. Staff open the request's preview. It says the request can be neither processed nor closed and gives the reason "A guest is still in checkout for this booking. Try again once it finishes."</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R19, R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:1647</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff open the request's preview, skip the check for a guest still in checkout, so processing is offered.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_change_removal_processing_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">256</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 32</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A free game. A player booked their spot through checkout, paying nothing. After the game changed, they asked to leave with a refund to the original payment method. Staff process the request. The API returns 200. The player is removed, the request is completed, and nothing is refunded or credited.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:1687</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff process the request, treat a free booking marked paid as needing money support review, so the request is refused.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_change_removal_processing_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">258</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 62</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game. A player paid $4 with game credit and $6 by card, and after the game changed asked to leave with a refund to the original payment method. Staff process the request, the $4 credit cannot be restored, and the request fails with a credit Money Issue. Staff process the request again, and it completes. The API returns 200, and the Money Issue is resolved. The answer says no Money Issue review is needed and lists no Money Issue.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:1728</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When a request is processed again after a credit failure, list the Money Issue it resolved among the issues needing review.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_change_removal_processing_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">265</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 33</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game. A player paid for their own spot and one guest with two $10 game credits, then removed the guest in Game Details choosing a refund, and one $10 credit use went back onto its credit. Staff change the game, the player asks to leave with a refund, and when staff process the request, restoring the other $10 credit use fails. The API returns 409, the request is marked failed, and the player stays confirmed. One credit Money Issue is created, for the credit whose use is still spent; none is created for the credit already restored.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R22, R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:1747</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When a credit return fails while staff process a change request, create a credit Money Issue for every credit use on the booking, including the one already restored.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_player_removal_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">271</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 32</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game. A player paid $10 by card for their own spot, and staff later issued $4 of game credit to the player for that card payment from the money pages, linked to the payment only. After the game changed, the player asked to leave with a refund to the original payment method. Staff preview the request: it shows $6 to return, all as a card refund. Staff process it. The API returns 200. One $6 refund is created for the card payment, no game credit is issued or restored, the $4 credit is unchanged, the player is removed, and the booking is cancelled.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:604</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff preview the request, count only game credit linked to the booking, so it shows $10 to return.<br>(2) Leave the preview at $6. When staff process the request, count only game credit linked to the booking, so $10 goes back to the card.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) —<br>(2) <code>player_cancellation_return_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">274</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 31 (shared with F16)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot. Staff then changed the game's skill level through the general game edit. The player asks to leave with a refund to the original payment method. The API returns 201, and the request is saved as pending for the player's booking. Staff list the game's change requests and see that pending request with the refund choice.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R25</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:541</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When reading what changed since the booking, read only edits saved through Edit Official Game, so the player's request is refused.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">280</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 65</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot. After the game changed, they asked to leave with a refund to the original payment method before the start. One hour after the game starts, while it is still active, staff open the request's preview and process it. The preview says the request can be processed. The API returns 200, the player's roster spot is marked removed, and the $10 is refunded.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R53</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:1800</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff preview or process the request, refuse it once the game has started.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">game_change_removal_processing_service.py</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">281</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 65</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game has 6 of 6 spots filled by players who each paid by card. Another player joined the waitlist with a saved card and accepted auto-charge, so their entry is active. After the game changed, one of the confirmed players asked to leave with a refund to the original payment method. Six minutes after the game starts, staff process the request. The API returns 200 and the player is removed. The waiting player's entry is not advanced, they get no roster spot, and their card is not charged.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R53</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:1823</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff process the request, skip the check that the joining window is still open before promoting the waitlist, so the waiting player is charged for a game that has started.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">game_waitlist_service.py</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">282</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 65</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot. After the game changed, they asked to leave with a refund to the original payment method. The game then becomes cancelled, completed, expired, or removed (one case for each). Staff open the request's preview. It says the request cannot be processed and gives the reason "Only requests for published active official games can be processed." No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R53</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:1849</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff open the request's preview, accept any game status.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">game_change_removal_processing_service.py</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">283</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 65</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot. After the game changed, they asked to leave with a refund to the original payment method, and staff opened the request's preview. The game then becomes completed, expired, or removed (one case for each). Staff process the request with that preview. The API returns 409 with "Only requests for published active official games can be processed." The request stays pending. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R53</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:1869</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff process the request, accept any game status and the earlier preview, so the player is removed and refunded.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">game_change_removal_processing_service.py</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">284</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 65</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot. After the game changed, they asked to leave with a refund to the original payment method, and staff opened the request's preview. Staff then cancel the game, which refunds the player's $10. Staff process the request with that preview. The API returns 409 with "This request is no longer eligible because the booking is no longer confirmed for the player who asked to leave." The request is closed as rejected, and the player gets no second refund and no game credit.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R53</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_change_requests.py:1889</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff process the request, skip the check that the booking is still confirmed, along with the game status check, so the request goes on to processing.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">game_change_removal_processing_service.py</td>
    </tr>
  </tbody>
</table>

**Frontend tests:**

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">Test #</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Scenario</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 27%; text-align: left;">Expected result</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 8%; text-align: left;">Requirements</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Test</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 22%; text-align: left;">Failure check</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">File broken</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">38</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 31</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">After the game changed, two players asked to leave: Player 1, whose booking covers Player 1 and a guest, chose a refund to the original payment method, and Player 3, who asked earlier, chose game credit. Staff open the Roster tab. The Change requests list shows the newest request first: Player 1 with their booking, "Refund to original payment", "Waiting for review", and "Confirmed · 2 players on booking", and then Player 3 with their booking, "Game credit", "Waiting for review", and "Confirmed · 1 player on booking". The Active roster still lists Player 1, the guest, and Player 3.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R25</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">change_requests.test.jsx:80</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the page builds a request row, leave out the booking or its confirmed status.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGameChangeRequestsPanel.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">39</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 32</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">After the game changed, Player 1, whose booking covers Player 1 and a guest, asked to leave with a refund to the original payment method. Staff open the request from the Roster tab. The Change request preview shows the chosen relief "Refund to original payment", a $30 card refund, and both Player 1 and the guest.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">change_requests.test.jsx:148</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the page builds the change request preview, leave out the relief amount.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">AdminOfficialGameChangeRemovalModal.jsx</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">40</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 32</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff open a change request's preview. With an empty processing reason, Remove and provide relief is disabled. With a reason of only spaces, it stays disabled. After staff type "New time does not work", it is enabled.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">change_requests.test.jsx:167</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">In the change request preview, enable Remove and provide relief while the reason is empty.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">AdminOfficialGameChangeRemovalModal.jsx</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">41</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 32</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">After the game changed, Player 1, whose booking covers Player 1 and a guest, asked to leave with a refund to the original payment method. Staff open the request, type "New time does not work", and click Remove and provide relief. The server answers that a recent sign-in is required. The page shows Confirm identity, and staff confirm. The page sends the processing request again with the same preview token and reason. The preview then shows "Refund in progress", 2 players removed, and a $30 card refund.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">change_requests.test.jsx:189</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the server asks for a recent sign-in, skip the identity confirmation and do not send the processing request again.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">AdminOfficialGamePage.jsx</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">42</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 34</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">After the game changed, Player 1 asked to leave and then left the game themselves. Staff open the request. The preview says "This request is no longer eligible because the booking is no longer confirmed for the player who asked to leave.", offers no Remove and provide relief button, and offers Close request, which stays disabled until a reason is entered. Staff type "Player already left" and click Close request. One close request is sent with that reason. The preview and the Change requests list then show the request as "No longer eligible".</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R25, R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">change_requests.test.jsx:409</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) In the change request preview, offer Remove and provide relief for a request that is no longer eligible.<br>(2) In the change request preview, enable Close request before a reason is entered.<br>(3) When staff click Close request, send the request without the typed reason.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>AdminOfficialGameChangeRemovalModal.jsx</code><br>(2) <code>AdminOfficialGameChangeRemovalModal.jsx</code><br>(3) <code>AdminOfficialGameChangeRemovalModal.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">65</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 31</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">After the game changed, 101 players asked to leave, one after another as places reopened, more than one 100-row page. The newest 100 requests are completed and their players are off the roster; only Player 101, who asked first, is still on it. Staff open the Roster tab. The page asks for change requests at offset 0 and then at offset 100. The Change requests list shows all 101 requests, including Player 101's.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R25</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">change_requests.test.jsx:114</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the page loads change requests, ask only for the first 100-row page.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGamePage.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">101</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 33</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">After the game changed, a player who paid with game credit and a card asked to leave with a refund to the original payment method. Staff open the request, type a reason, and click Remove and provide relief. The API answers 409 with "Game credit could not be restored. No player was removed; a Money Issue was created." The preview shows that message and loads again, now with the status Failed, and still offers Remove and provide relief so staff can try again. The Change requests list also shows the request as Failed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R22, R25, R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">change_requests.test.jsx:327</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When processing returns this error, show no message.<br>(2) When processing returns this error, do not load the preview again, so it still says Waiting for review.<br>(3) When processing returns this error, do not load the Change requests list again, so it still says Waiting for review.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>AdminOfficialGameChangeRemovalModal.jsx</code><br>(2) <code>AdminOfficialGameChangeRemovalModal.jsx</code><br>(3) —</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">102</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 33</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">After the game changed, a player who paid $15 by card asked to leave with a refund to the original payment method. The payment has no Stripe charge on record. Staff process the request, and the result says the player was removed, the refund failed, and a Money Issue was created. The preview shows "Player removed, refund needs Money Issue review".</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R22, R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">change_requests.test.jsx:358</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the processing result needs follow-up, show only the request's ordinary status.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGameChangeRemovalModal.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">103</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 32</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">After the game changed, a player asked to leave with a refund to the original payment method. Staff open the request, type a reason, and click Remove and provide relief. The server answers that a recent sign-in is required. Staff decline to confirm their identity. The page shows "Identity confirmation was cancelled." Only the first processing request was sent, no result appears, and Remove and provide relief stays enabled.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R17, R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">change_requests.test.jsx:249</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff decline identity confirmation, send the processing request anyway.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGamePage.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">104</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 28</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">After the game changed, a player with a guest asked to leave with a refund to the original payment method. Staff open the request, which shows a $30 card refund. The player then removes their guest. Staff type a reason and click Remove and provide relief. The API answers 409 with "The request's removal impact changed. Review the latest preview." The page shows that message and asks for the preview again. While the latest preview loads, the earlier $30 preview and its Remove and provide relief button are not shown. Then the page shows the latest preview with a $15 card refund.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R20, R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">change_requests.test.jsx:289</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When processing returns 409, show no message.<br>(2) When processing returns 409, keep the earlier $30 preview instead of loading the latest one.<br>(3) When processing returns 409, keep showing the earlier $30 preview with Remove and provide relief while the latest one loads.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>AdminOfficialGameChangeRemovalModal.jsx</code><br>(2) <code>AdminOfficialGameChangeRemovalModal.jsx</code><br>(3) —</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">105</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 32</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff open a change request's preview and paste a 1,001-character processing reason. The field keeps only the first 1,000 characters.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R17, R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">change_requests.test.jsx:271</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">In the change request preview, remove the reason's 1,000-character limit.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGameChangeRemovalModal.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">108</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 32</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">After the game changed, Player 1 asked to leave with a refund to the original payment method. Player 2 is also on the roster. Staff process the request, and the result says the refund is in progress. Staff close the preview. The Active roster lists only Player 2, and the Change requests list shows Player 1's request as "Refund in progress".</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R25, R26</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">change_requests.test.jsx:222</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) After processing succeeds, do not load the roster again, so Player 1 stays in the Active roster.<br>(2) After processing succeeds, do not load the Change requests list again, so it still says Waiting for review.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>AdminOfficialGamePage.jsx</code><br>(2) <code>AdminOfficialGamePage.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">116</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 65</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player asked to leave, and the game is now completed. Staff open the request's preview, and the server answers that it cannot be processed. The preview shows "Only requests for published active official games can be processed." and offers no Remove and provide relief button.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R53</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">change_requests.test.jsx:452</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">In the change request preview, offer Remove and provide relief for a request that cannot be processed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">AdminOfficialGameChangeRemovalModal.jsx</td>
    </tr>
  </tbody>
</table>

**Also retest:**

- **Game Details (F16):** changed-game submission, leave, and guest-return
  tests
- **This page, Group 4:** host overlap tests for the general game edit,
  backend rows 246 and 255
- **Admin Action Log (F27):** action-display tests
- **Game Checkout (F17):** refund outcome tests
- **Refund Detail (F47):** tests that exercise the shared refund retry, when
  available
- **Money Issues (F50):** tests that exercise the shared refund retry, when
  available
- **Migration checks**
- **Backend fields check**
- **Edit Official Game (F31):** it saves the changed details that let a player
  ask to leave, and removes no one and returns no money
- **General game edit (staff `PATCH /games/{id}`):** it saves the changed
  details that let a player ask to leave, and removes no one and returns no
  money
- **Community Game Detail (F33):** publish-fee refund outcome, for the shared
  refund updates

### Group 8 — Official host on Game Details

**Requirements:**

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">#</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Spec section</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Requirement</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">In the code?</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 30%; text-align: left;">What's missing</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R46</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.4; F16 Game Details 4.3</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When an official host leaves from Game Details, the host designation clears in the same change, the leave follows the usual cancellation terms, the game continues without a host, and other players are not notified</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R47</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.4; F16 Game Details 3.2, 4.3</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">An official host sees <b>Hosting</b> and has the same controls as any confirmed player, including <b>Edit Attendance</b> to leave, remove guests, or add guests through checkout</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
  </tbody>
</table>

**Backend tests:**

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">Test #</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Scenario</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 27%; text-align: left;">Expected result</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 8%; text-align: left;">Requirements</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Test</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 22%; text-align: left;">Failure check</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">File broken</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">117</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 19 (shared with F16)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff added the host to a $10 game without payment and made them host, so the host's own spot is free. Two days before the game, the host leaves from Game Details. The API returns 200 with "You left the game." Under the usual cancellation terms the leave is on time: the host's roster spot is cancelled as an on-time cancellation and the booking is cancelled. The same request also clears the host designation, and the game stays active without a host.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R46</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host_leaving.py:149</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When the host leaves from Game Details, refuse the leave because they are the game's host, as for a community game's host.<br>(2) When the host leaves, cancel their roster spot and booking but keep them as the game's host.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>game_roster_service.py</code><br>(2) <code>game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">118</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 19 (shared with F16)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">An official game has a host and three other confirmed players, all added by staff. Two days before the game, the host leaves from Game Details. None of the three other players receives a new notice.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R46</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host_leaving.py:179</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the host leaves, send a notice to every confirmed player in the game.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">119</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 19 (shared with F16)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff added a player with a saved card to a $10 game without payment and made them host, so the host's own spot is free. The host adds one guest through Game Checkout and pays by card, like any player adding a guest. The card is charged $10, only for the guest. The booking is paid with a $10 total, the guest is confirmed on the host's booking at $10, and the host's own spot stays free at $0.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R47</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host_leaving.py:193</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the host pays for the guest at checkout, also charge for the host's own spot, so the card is charged $20.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>checkout_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">120</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 19 (shared with F16)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff added the host to a $10 game without payment and made them host. The host then added one guest and paid $10 by card for the guest. Two days before the game, Game Details tells the host that leaving returns money. The host leaves and chooses a card refund. The guest's $10 is refunded to the original card as an approved player-cancellation refund. The host's free spot and the guest's spot are both cancelled, and the host designation clears.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R46, R47</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host_leaving.py:212</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When the host leaves with the card refund choice, skip the guest's $10 refund, so no refund is created.<br>(2) Make Game Details tell this host that leaving returns nothing, even though the guest's $10 is still due.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>game_roster_service.py</code><br>(2) <code>player_cancellation_return_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">196</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 58 (shared with F16)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot and has no guest. Staff made them host, which returned that $10 as game credit, so nothing on the booking is left to return. Two days before the game, the host opens Game Details, which says leaving returns nothing. The host leaves without choosing a refund or game credit. The leave succeeds and is marked not eligible for a refund. The host designation clears, and the booking and the host's roster spot are cancelled. No refund or new game credit is created, and the $10 host credit stays unchanged.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R46, R50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host_leaving.py:235</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) Leave Game Details saying leaving returns nothing. When the host leaves without a choice, require a refund-or-credit choice anyway, so the leave is refused.<br>(2) When working out what the booking can still return, ignore the $10 host credit, so Game Details says leaving returns money for the already credited spot.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>game_roster_service.py</code><br>(2) <code>booking_paid_value_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">200</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 58 (shared with F16)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $20 by card: $10 for their own spot and $10 for a guest. Staff made them host, which returned their own spot's $10 as game credit. Only the guest's $10 is left to return. Two days before the game, the host tries to leave in Game Details without choosing a refund or game credit. The API returns 422 with "Choose a refund or game credit.", the host stays host, and the booking and both spots stay confirmed. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R46, R50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host_leaving.py:255</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the host leaves without a choice, let the leave go ahead even though the guest's $10 is still due, so it succeeds instead of returning 422.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_roster_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">267</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 58 (shared with F16)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $20 by card: $10 for their own spot and $10 for a guest. Staff made them host, which returned their own spot's $10 as game credit. Only the guest's $10 is left to return. Two days before the game, the host leaves in Game Details and chooses a card refund. Only the guest's $10 goes back to the original card. Both spots are cancelled and the host designation clears. No game credit is returned for leaving, and the $10 host credit stays unchanged.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R46, R50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_host_leaving.py:278</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When working out what the booking can still return, ignore the $10 host credit, so leaving with the card refund choice refunds $20 instead of $10.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>booking_paid_value_service.py</code></td>
    </tr>
  </tbody>
</table>

**Frontend tests:**

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">Test #</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Scenario</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 27%; text-align: left;">Expected result</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 8%; text-align: left;">Requirements</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Test</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 22%; text-align: left;">Failure check</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">File broken</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">43</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 19 (shared with F16)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player is the official game's host. They open the game on Game Details. The page shows their Hosting status and an enabled Edit Attendance button. It shows no Edit Game link, no Manage Guests button, and no Cancel Game button.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R47</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">host_on_game_details.test.jsx:40</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When Game Details decides which controls to show, give the official host the community host's controls.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>gameDetailsViewModel.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">44</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 19 (shared with F16)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player is the official game's host. On Game Details they open Edit Attendance, add one guest, and choose Continue to Checkout. The page goes to Game Checkout to add one guest, as it does for any confirmed player.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R47</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">host_on_game_details.test.jsx:52</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When Game Details decides which controls to show, hide adding guests for the host.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>gameDetailsViewModel.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">45</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 19 (shared with F16)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player is the official game's host and has a paid guest, and Game Details says leaving returns money. Two days before the game, the host opens Edit Attendance. It asks "How would you like your money back?" with a refund or game credit choice. The host chooses Game credit and clicks Leave Game. The leave request is sent with the game credit choice.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R46, R47</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">host_on_game_details.test.jsx:64</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When the host leaves, offer no refund-or-credit choice.<br>(2) When the host clicks Leave Game, send the request without the game credit choice.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>gameDetailsViewModel.jsx</code><br>(2) <code>gameDetailsApi.js</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">98</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 58 (shared with F16)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player is the official game's host with no guest. Staff already returned their own spot as game credit, and Game Details says leaving returns no money. Before the game, the host opens Edit Attendance. No refund-or-credit choice is offered. The host clicks Leave Game, the leave request is sent with no choice, and the page shows "You left the game."</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R46, R50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">host_on_game_details.test.jsx:91</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When Game Details builds the leave step, offer the refund-or-credit choice based on the host's original paid spot, even though the server says leaving returns no money.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>gameDetailsViewModel.jsx</code></td>
    </tr>
  </tbody>
</table>

**Also retest:**

- **Game Details (F16):** leave, guest-return, and host-control tests,
  including the refusal when a community host tries to leave as a player
- **Game Checkout (F17):** guest-checkout tests covering the shared path
- **Profile (F12):** deleting the host's account clears the designation, and
  other players are not notified
- **Game Details (F16):** adding a guest to a paid official game without
  checkout is refused, for the host too

### Group 9 — Cancellation

**Requirements:**

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">#</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Spec section</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Requirement</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">In the code?</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 30%; text-align: left;">What's missing</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R33</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.9</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The cancellation preview shows the bookings, roster rows, and waitlist entries affected; cash refunds, credit restorations, and credit releases; and the result for each booking, with its payment status in readable words</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R34</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.9</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff enter a required reason of up to 500 characters and confirm the cancellation</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R35</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.9</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Only published, active games that have not started can be cancelled, with recent identity confirmation; otherwise <b>Cancel game</b> is disabled with the reason</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R36</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.9</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Cancelling cancels the roster, waitlist, and bookings, refunds or restores money according to the preview, archives the game chat, and notifies affected players; the result shows each booking's payment status in readable words; a refund Stripe has not confirmed yet shows as in progress with its amount and needs no Money Issue review; credit held for a guest still in checkout is released; a payment Stripe is still processing shows as processing, is refunded automatically if it succeeds, and needs no Money Issue review</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R37</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.9; F50 Money Issues 3.5</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">If credits cannot be restored or released, cancellation stops, the game stays active, and a Money Issue is created for each unresolved credit; a cancellation that succeeds after an earlier credit failure needs no Money Issue review because of it</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R38</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.9</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A refund that fails during cancellation creates a Money Issue for that refund</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R39</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.9; F04 Cancellation &amp; Refunds Policy 3.2</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Players' refund and credit terms follow the Cancellation &amp; Refunds Policy: cancellation returns eligible paid value through refund and restored credit, never value a player already got back</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R49</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.9</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Reject confirmation when the cancellation impact has changed. Require a refreshed preview and leave the game and money unchanged.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
  </tbody>
</table>

**Backend tests:**

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">Test #</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Scenario</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 27%; text-align: left;">Expected result</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 8%; text-align: left;">Requirements</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Test</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 22%; text-align: left;">Failure check</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">File broken</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">121</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 40</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game has 6 of 6 spots filled by three players who each paid by card for themselves and one guest, and one more player is on the waitlist. That gives 4 bookings, 7 roster rows, and 1 waitlist entry. Staff open the cancellation preview. It reports 4 bookings, 7 roster rows, and 1 waitlist entry affected. Opening it changes nothing. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R33</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_cancellation.py:141</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff open the cancellation preview, count the waitlist entries as 0.<br>(2) When staff open the cancellation preview, also cancel the waitlist entry.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>game_cancellation_service.py</code><br>(2) <code>game_cancellation_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">122</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 40</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game has three bookings: one player paid $10 by card; one paid $10 entirely with game credit; and one is in the middle of checkout, with $5 of game credit reserved and Stripe still waiting for the card to be confirmed. Staff open the cancellation preview. It shows $10 in card refunds, $10 in credit to restore, and $5 in reserved credit to release. For each booking it shows the result: a $10 card refund for the card-paid booking, $10 of credit restored for the credit-paid booking, and $5 of reserved credit released for the checkout hold.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R33</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_cancellation.py:161</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff open the cancellation preview, show no reserved credit to release.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_cancellation_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">123</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 40</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game has 6 of 6 spots filled by three players who each paid by card for themselves and one guest, and one more player is on the waitlist. One microsecond before the game starts, staff open the cancellation preview and confirm with a reason of 499 or 500 characters (one case for each) and a recent sign-in. The API returns 200. The game is cancelled with the reason as given. All four bookings, all seven roster rows, and the waitlist entry are cancelled.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R36</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_cancellation.py:198</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff confirm the cancellation, refuse a 500-character reason.<br>(2) When staff confirm the cancellation, leave a booking active.<br>(3) When staff confirm the cancellation, leave the roster rows active.<br>(4) When staff confirm the cancellation, leave the waitlist entry active.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>admin_official_game_schema.py</code><br>(2) <code>game_cancellation_service.py</code><br>(3) <code>game_cancellation_service.py</code><br>(4) <code>game_cancellation_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">124</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 40</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game has three bookings: one player paid $10 by card; one paid $10 entirely with game credit; and one is in the middle of checkout, with $5 of game credit reserved and Stripe still waiting for the card to be confirmed. Staff open the cancellation preview and confirm. For each booking, what the cancellation returns matches the preview: a $10 card refund for the card-paid booking, $10 of credit restored for the credit-paid booking, and $5 of reserved credit released for the checkout hold.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R36</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_cancellation.py:229</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff confirm the cancellation, skip the $10 card refund.<br>(2) When staff confirm the cancellation, skip restoring the $10 credit.<br>(3) When staff confirm the cancellation, skip releasing the $5 reserved credit.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>game_cancellation_service.py</code><br>(2) <code>game_cancellation_service.py</code><br>(3) <code>game_cancellation_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">125</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 40</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card and opened the game chat. Staff cancel the game. The API returns 200, and the game chat is archived (closed).</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R36</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_cancellation.py:285</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff cancel the game, leave the chat active.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_cancellation_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">126</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 40</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game has 6 of 6 spots filled: one player who paid by card for their own spot and a guest, and four players staff added. One more player is on the waitlist. Staff cancel the game. The booking owner, each staff-added player, and the waitlisted player each receive one game-cancelled notice; the owner's notice covers their guest. No one else receives a notice.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R36</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_cancellation.py:302</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff cancel the game, notify only confirmed players, so the waitlisted player gets no notice.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_cancellation_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">127</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 42</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game has 6 spots, five of them taken: one player paid by card, another paid entirely with game credit, and staff added three. Staff open the cancellation preview. Another player then books the last spot and pays by card, and one more player joins the waitlist, which changes what the cancellation affects. Staff confirm with the earlier preview. The API returns 409 with "Cancellation impact changed. Refresh the preview before cancelling." The game stays active. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R49</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_cancellation.py:324</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff confirm the cancellation, accept the earlier preview, so the game is cancelled.<br>(2) When staff confirm with the earlier preview, make the refunds or credit changes first and only then refuse, leaving them in place.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>game_cancellation_service.py</code><br>(2) <code>game_cancellation_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">128</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 44</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card, and staff opened the cancellation preview. Staff last signed in 24 hours ago. Staff confirm the cancellation. The API returns 403 with the code AUTH.RECENT_AUTH_REQUIRED and "Confirm your identity to continue." The game stays active. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R35</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_cancellation.py:353</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff confirm the cancellation, skip the recent sign-in check, so the game is cancelled.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>admin_official_game_routes.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">129</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 43</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card, and staff opened the cancellation preview. Staff confirm with no reason or with a reason of 501 characters (one case for each). The API returns 422. The game stays active. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R34</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_cancellation.py:379</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff confirm the cancellation, make the reason optional, so the request with no reason is accepted.<br>(2) When staff confirm the cancellation, allow a reason of up to 1,000 characters, so the 501-character reason is accepted.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>admin_official_game_schema.py</code>, <code>game_cancellation_service.py</code><br>(2) <code>admin_official_game_schema.py</code>, <code>game_schema.py</code>, <code>game_rules.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">130</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 43</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card. Staff confirm the cancellation with a reason made only of spaces. The API returns 400 with "reason is required." The game stays active. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R34</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_cancellation.py:403</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff confirm the cancellation, accept a reason made only of spaces.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_cancellation_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">131</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 41</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player booked their own spot and one guest in a $10 game, $20 in total, paying $4 with game credit and $16 by card. The player then removed their guest from Game Details and took the guest's $10 back as game credit, leaving $10 still returnable. Staff open the cancellation preview: it shows a $6 card refund and $4 of credit to restore for the booking. Staff confirm. The cancellation makes one $6 card refund and restores the $4 credit use. No new game credit is issued. Together with the guest's $10, the booking gets back exactly the $20 it paid.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R33, R39</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_cancellation.py:428</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff open the cancellation preview, ignore the $10 already returned for the guest, so it shows a $16 card refund.<br>(2) Leave the preview at a $6 card refund and $4 of credit. When staff cancel the game, ignore the $10 already returned for the guest, so $16 goes back to the card.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>game_cancellation_service.py</code><br>(2) <code>game_cancellation_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">132</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 41</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player held two $10 game credits and used both to pay $20 for their own spot and one guest. The player then removed their guest from Game Details and chose a refund to the original payment method, which restored one $10 credit use. Staff open the cancellation preview: for the booking it shows $10 of credit to restore and no card refund, and the preview's total credit to restore is $10, leaving out the credit use already restored. Staff confirm. The booking's result is credit restored with $10, and the cancellation's total credit restored is $10, counting only the credit this cancellation restored.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R33</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_cancellation.py:496</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff open the cancellation preview, count every credit use the booking redeemed, including the one already restored, so it shows $20 of credit to restore.<br>(2) When building the booking's result, count every restored credit use on the booking, so it shows $20.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) —<br>(2) <code>game_cancellation_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">133</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 46 (shared with F50)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Two players each paid $10 by card. Staff cancel the game, which creates a $10 refund for each booking, and Stripe then declines both refunds. Both refunds are marked failed, and each gets its own refund-failed Money Issue. Neither booking nor card payment is marked refunded; each booking's result says follow-up is needed because the Stripe refund failed, with $0 refunded. The game stays cancelled.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R38</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_cancellation.py:601</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When a cancellation refund fails, create no Money Issue.<br>(2) When a cancellation refund fails, show the booking's refund as completed.<br>(3) When a cancellation refund fails, undo the cancellation so the game is active again.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>refund_fulfillment_service.py</code><br>(2) <code>game_cancellation_service.py</code><br>(3) <code>refund_fulfillment_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">134</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 47</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">One player paid $10 by card and another paid $10 entirely with game credit. Staff open the cancellation preview and confirm, and restoring the credit fails. The API returns 409 with "Game credit could not be restored. The game was not cancelled and a Money Issue was created." The game stays active. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R37</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_cancellation.py:697</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When restoring the credit fails, ignore the failure and finish the cancellation.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_cancellation_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">135</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 47 (shared with F50)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid for their $10 spot with two $5 game credits. Staff open the cancellation preview and confirm, and restoring the credits fails. The API returns 409. Two credit-restore Money Issues are created, one for each $5 credit.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R37</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_cancellation.py:720</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When restoring the credits fails, create one combined Money Issue for both credits.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_cancellation_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">136</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 47 (shared with F50)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game has three bookings: one player paid $10 by card; one paid $10 entirely with game credit; and one is in the middle of checkout, with $5 of game credit reserved and Stripe still waiting for the card to be confirmed. Staff open the cancellation preview and confirm, and releasing the $5 reserved credit fails. The API returns 409 with "Game credit could not be released. The game was not cancelled and a Money Issue was created." The game stays active. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed. One credit-release Money Issue is created for the checkout hold's booking.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R37</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_cancellation.py:743</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When releasing the reserved credit fails, ignore the failure and finish the cancellation.<br>(2) When releasing the reserved credit fails, stop the cancellation but create no Money Issue.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>game_cancellation_service.py</code><br>(2) <code>game_cancellation_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">137</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 45</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game has 6 of 6 spots filled by three players who each brought one guest, and one player on the waitlist. Staff open the cancellation preview before the start. At the scheduled start, or one microsecond after it (one case for each), staff confirm with that preview. The API returns 409 with "Games cannot be cancelled after start time." No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R35</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_cancellation.py:768</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff confirm the cancellation, skip the start-time check, so the started game is cancelled.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_cancellation_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">138</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 45</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A game is already cancelled. Staff confirm a cancellation. The API returns 409 with "This game is already cancelled." No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R35</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_cancellation.py:926</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff confirm the cancellation, accept a game that is already cancelled.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_cancellation_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">139</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 45</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A game is completed, expired, or removed (one case for each). Staff confirm a cancellation. The API returns 409 with "Only active games can be cancelled." No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R35</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_cancellation.py:944</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff confirm the cancellation, accept any game status.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_cancellation_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">155</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 41</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player booked their own spot and one guest in a $10 game, paying $20 with one $20 game credit. The player then removed their guest from Game Details and took the guest's $10 back as game credit, leaving $10 still returnable. The $20 credit use is larger than the $10 left, so it cannot be restored. Staff open the cancellation preview: it shows $10 of credit and no card refund for the booking. Staff confirm. The $20 credit use is not restored, nothing is refunded or released, and the player receives one new $10 game credit with the official-game-cancelled reason. The booking's result shows $10 of credit returned.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R33, R39</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_cancellation.py:569</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff open the cancellation preview, leave out the $10 that no credit use fits, so it shows no credit.<br>(2) Leave the preview at $10 of credit. When staff cancel the game, return nothing for that $10, so no new credit is issued.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>game_cancellation_service.py</code><br>(2) <code>game_cancellation_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">179</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 55</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">An active staff member assigned themselves as host of a published official game that has not started, which added them as a confirmed player. They open the cancellation preview and confirm with a reason and a recent sign-in. The game and their booking are cancelled. The only new notice is one game-cancelled notice to them, linked to the game.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R36</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_cancellation.py:785</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff cancel the game, leave the staff member who is cancelling out of the notice recipients.<br>(2) When staff cancel the game, create the notice but then do not cancel the game.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) —<br>(2) <code>game_cancellation_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">198</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 58</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 for their own spot only, either by card or entirely with game credit they held (one case for each). Staff made them host, which returned that $10 as game credit, so nothing on the booking is left to return. Staff open the cancellation preview. For the booking it shows no card refund, no credit, and no follow-up. Staff confirm. The game and the booking are cancelled. Nothing is refunded, restored, or issued, and the $10 host credit stays unchanged and fully available. The booking's result says only that it was cancelled and needs no follow-up, and no Money Issue is created.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R39, R50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_cancellation.py:843</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff open the cancellation preview, ignore the $10 host credit, so the preview shows the host's own $10 as still returnable.<br>(2) Leave the preview showing nothing to return. When staff cancel the game, ignore the $10 host credit, so the host's own $10 is returned again.<br>(3) When building the booking's result, report it as still owing a refund.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>game_cancellation_service.py</code><br>(2) <code>game_cancellation_service.py</code><br>(3) <code>game_cancellation_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">203</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 58</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $20 by card: $10 for their own spot and $10 for a guest. Staff made them host, which returned their own spot's $10 as game credit. Only the guest's $10 is left to return. Staff open the cancellation preview. For the booking it shows a $10 card refund, no credit, and no follow-up. Staff confirm. The game and the booking are cancelled, and $10 goes back to the card. No game credit is issued or restored, and the $10 host credit stays unchanged and fully available.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R39, R50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_cancellation.py:874</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff open the cancellation preview, ignore the $10 host credit, so the preview shows a $20 card refund.<br>(2) Leave the preview at $10. When staff cancel the game, ignore the $10 host credit, so $20 goes back to the card.<br>(3) Leave the preview at $10. When staff cancel the game, refund nothing for the booking, leaving out the guest's $10.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>game_cancellation_service.py</code><br>(2) <code>game_cancellation_service.py</code><br>(3) <code>game_cancellation_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">204</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 58</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $20 entirely with one $20 game credit: $10 for their own spot and $10 for a guest. Staff made them host, which returned their own spot's $10 as game credit. Only the guest's $10 is left to return, and the $20 credit use is too large to restore for it. Staff open the cancellation preview. For the booking it shows $10 of credit, no card refund, and no follow-up. Staff confirm. The game and the booking are cancelled, and the player receives one $10 new game credit. Nothing is refunded, the $20 credit use is not restored, and the $10 host credit stays unchanged and fully available.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R39, R50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_cancellation.py:898</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff open the cancellation preview, ignore the $10 host credit, so the preview shows $20 of credit.<br>(2) Leave the preview at $10 of credit. When staff cancel the game, ignore the $10 host credit, so the whole $20 credit use is restored.<br>(3) Leave the preview at $10 of credit. When staff cancel the game, issue nothing for the booking, leaving out the guest's $10.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>game_cancellation_service.py</code><br>(2) <code>game_cancellation_service.py</code><br>(3) <code>game_cancellation_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">228</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 40</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot. Staff cancel the game, and Stripe has not yet confirmed the $10 refund. The API returns 200. The booking's result says its refund is in progress and shows the $10 going back, with $0 refunded so far. Neither the booking's result nor the whole answer says Money Issue review is needed, no Money Issue is listed, and none is created.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R36, R38</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_cancellation.py:258</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When building the booking's result, treat a refund still waiting for Stripe as needing follow-up.<br>(2) When building the whole answer, say Money Issue review is needed while the refund is only waiting for Stripe.<br>(3) When building the booking's result, leave out the $10 still going back.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>game_cancellation_service.py</code><br>(2) <code>game_cancellation_service.py</code><br>(3) <code>game_cancellation_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">230</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 46 (shared with F50)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $10 by card for their own spot, and the payment has no Stripe charge on record, so Stripe cannot be asked for the refund. Staff cancel the game. The API returns 200 and the game is cancelled. The $10 refund is saved as failed, and one Money Issue is created for the missing Stripe charge. The booking's result says follow-up is needed because the Stripe charge is missing, with $0 refunded. The answer says Money Issue review is needed and lists that issue. Neither the booking nor the card payment is marked refunded.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R38</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_cancellation.py:637</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When the payment has no Stripe charge, save the failed refund but create no Money Issue.<br>(2) When the payment has no Stripe charge, mark the booking refunded.<br>(3) When building the answer, say no Money Issue review is needed for the failed refund.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>game_cancellation_service.py</code><br>(2) <code>game_cancellation_service.py</code><br>(3) <code>game_cancellation_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">236</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 41</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player paid $20 by card for their own spot and one guest. The player then removed their guest from Game Details and chose a card refund, which Stripe has not yet confirmed. Staff open the cancellation preview. For the booking it shows a $10 card refund and no follow-up. Staff confirm, and $10 more goes back to the card. The booking's result says its refund is in progress, shows only this cancellation's $10 going back, and needs no follow-up. The whole answer says no Money Issue review is needed and lists no Money Issue.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R33, R36, R39</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_cancellation.py:461</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff open the cancellation preview, treat the guest's refund still waiting for Stripe as needing follow-up.<br>(2) When building the booking's result, also count the guest's earlier $10 as going back, so it shows $20.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>game_cancellation_service.py</code><br>(2) <code>game_cancellation_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">237</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 40</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A free game. A player booked their spot through checkout, paying nothing. Staff open the cancellation preview: the booking shows "Cancel only" with no follow-up. Staff confirm. The API returns 200, and the game and booking are cancelled. The booking's result is "cancelled" with no follow-up, and the whole answer says no Money Issue review is needed and lists no Money Issue. No refund, credit, or Money Issue is created.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R36, R39</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_cancellation.py:973</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When building a cancelled booking's result, treat a free booking marked paid with nothing collected as needing follow-up.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_cancellation_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">238</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 59</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game. A player paid $10 by card for their own spot and then started adding one guest: $5 of their game credit is held for the guest, and Stripe is still waiting for the card to confirm the other $5. Staff open the cancellation preview: the booking shows a $10 card refund and $5 of credit to release. Staff confirm. The API returns 200. The $10 card refund is made, the $5 held for the guest is released and available to the player again, and the guest is cancelled. The booking's result shows $10 going back to the card and $5 of credit released, with no follow-up, and the answer's total credit released is $5.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R33, R36</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_cancellation.py:1008</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff cancel the game, release held credit only for bookings still in their own checkout, so the guest's $5 stays held.<br>(2) When building the booking's result, leave out the credit released.<br>(3) When staff cancel the game, keep the guest's checkout hold time on the cancelled guest, so the cancellation cannot be saved.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>game_cancellation_service.py</code><br>(2) <code>game_cancellation_service.py</code><br>(3) <code>game_cancellation_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">241</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 60</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game. A player put $5 of game credit toward their place, and Stripe is still processing the $5 card payment for the rest. Staff open the cancellation preview: the booking shows "payment_processing" with $0 card refund, $5 of credit to release, and no follow-up, and the preview says no Money Issue review is needed. Staff confirm. The API returns 200, and the game and booking are cancelled. The payment is still processing, and the $5 credit is released and available to the player again. The booking's result is "payment_processing" with $5 of credit released and no follow-up, and the answer says no Money Issue review is needed and lists no Money Issue.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R33, R36</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_cancellation.py:1065</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff cancel the game, keep the held credit of a booking whose payment is processing, so the $5 is not released.<br>(2) When building the booking's result, treat the processing payment as needing follow-up.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>game_cancellation_service.py</code><br>(2) <code>game_cancellation_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">242</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 62</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game. A player paid for their place entirely with $10 of game credit. Staff confirm the cancellation, the credit cannot be restored, and the cancellation stops with a credit Money Issue. Staff open a new preview and confirm again, and the credit is restored. The API returns 200, the game is cancelled, the $10 is restored, and the Money Issue is resolved. The answer says no Money Issue review is needed and lists no Money Issue.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R37</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_cancellation.py:1108</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When a cancellation succeeds after an earlier credit failure, list the Money Issue it resolved among the issues needing review.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_cancellation_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">247</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 40</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game. A player paid $4 with game credit and $6 by card. Staff cancel the game, and Stripe has not yet confirmed the refund. The API returns 200. The $4 credit is restored and a $6 card refund is waiting for Stripe. The booking's result is "stripe_refund_in_progress_and_credit_restored", with $6 in progress, $0 refunded, $4 credit restored, and no follow-up. The answer says no Money Issue review is needed and lists no Money Issue.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R36</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_cancellation.py:1148</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When building the booking's result, describe a booking with a refund in progress and credit restored as only having its refund in progress.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_cancellation_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">259</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 40</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game. One player paid $10 by card. Stripe is still processing a second player's $10 card payment, and a third player's checkout is still waiting for their card to be confirmed. Staff cancel the game. Each of the three players receives one game-cancelled notice, and no one else receives one.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R36</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_cancellation.py:1040</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff cancel the game, notify only confirmed and waitlisted players, so the players whose payment is still processing or still waiting for card confirmation get no notice.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_cancellation_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">260</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 60</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game. A player books, and Stripe is still processing their $10 card payment. Staff cancel the game. Stripe then reports that the payment succeeded. The payment is marked succeeded, one $10 refund for that payment is created automatically as a refund for a booking that did not go ahead, the booking stays cancelled, and no Money Issue is created.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R36</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_cancellation.py:1178</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When Stripe reports that a payment succeeded for a booking the game cancellation already cancelled, keep the payment without creating a refund.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>stripe_webhook_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">266</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 47</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $5 game has one booking: the player paid for their own spot and one guest with two $5 game credits, then removed the guest in Game Details choosing a refund, and one $5 credit use went back onto its credit. Staff confirm the cancellation, and restoring the other $5 credit use fails. The API returns 409, and the game stays active. One credit Money Issue is created, for the credit whose use is still spent; none is created for the credit already restored.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R37</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_cancellation.py:1204</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When a credit return fails during the cancellation, create a credit Money Issue for every credit use on the booking, including the one already restored.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_cancellation_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">272</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 41</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game. A player paid $10 by card for their own spot, and staff later issued $4 of game credit to the player for that card payment from the money pages, linked to the payment only. Staff open the cancellation preview: for the booking it shows a $6 card refund, no credit, and no follow-up. Staff confirm. The cancellation makes one $6 card refund, no game credit is issued or restored, and the $4 credit is unchanged.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R33, R39</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_cancellation.py:531</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff open the cancellation preview, count only game credit linked to the booking, so it shows a $10 card refund.<br>(2) Leave the preview at $6. When staff cancel the game, count only game credit linked to the booking, so $10 goes back to the card.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) —<br>(2) <code>booking_paid_value_service.py</code></td>
    </tr>
  </tbody>
</table>

**Frontend tests:**

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">Test #</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Scenario</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 27%; text-align: left;">Expected result</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 8%; text-align: left;">Requirements</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Test</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 22%; text-align: left;">Failure check</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">File broken</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">46</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 40</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A $10 game has 6 of 6 spots filled by two bookings: one for three players, paid $25 by card and $5 with game credit, and one for three players in a checkout hold with $3 of game credit reserved. One more player is on the waitlist. Staff click Cancel game. The preview shows 3 bookings, 7 roster rows, and 1 waitlist row affected, $25 in card refunds, $5 of credit to restore, and $3 of credit to release. For each booking it shows the result: "Refund cash + restore credit" (Paid, $25 cash, $5 credit), "Release pending hold" (Requires Action, $0 cash, $3 credit), and "Cancel only" for the waitlisted player's booking (Unpaid, $0 cash, $0 credit). No cancel request is sent.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R33</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">cancellation.test.jsx:135</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When the page builds the cancellation preview, leave out the credit to release.<br>(2) In the cancellation preview, show the payment status as it is stored, such as requires_action.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) AdminOfficialGamePage.jsx<br>(2) —</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">47</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 43</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff open the cancellation preview. With an empty reason, the Cancel game confirm button is disabled. With a reason of only spaces, it stays disabled. After staff type "Field closed", it is enabled. No cancel request is sent.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R34</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">cancellation.test.jsx:233</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">In the cancellation preview, enable the confirm button while the reason is empty.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGamePage.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">48</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 43</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff open the cancellation preview and paste a 501-character reason. The field keeps only the first 500 characters.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R34</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">cancellation.test.jsx:205</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">In the cancellation preview, allow a reason of up to 1,000 characters, so all 501 characters are kept.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGamePage.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">49</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 40</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A game has one booking with a $15 card refund to make. Staff open the cancellation preview, type "Field closed", and confirm. The server answers that a recent sign-in is required. The page shows Confirm identity, and staff confirm. The page sends the cancel request again with the same preview token and reason. The "Official game cancelled" result appears, showing the booking as "Refund in progress" with the payment status Paid, $15 cash and $0 credit. Nothing says Money Issue review is required. Cancel game is now disabled.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R35, R36</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">cancellation.test.jsx:247</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When the server asks for a recent sign-in, skip the identity confirmation and do not send the cancel request again.<br>(2) When the page builds the cancellation result, show $0 cash for a refund still in progress.<br>(3) In the cancellation result, show the payment status as it is stored, such as paid.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) AdminOfficialGamePage.jsx<br>(2) AdminOfficialGamePage.jsx<br>(3) —</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 44</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff open the cancellation preview, type a reason, and confirm. The server answers that a recent sign-in is required. Staff decline to confirm their identity. The preview shows "Identity confirmation was cancelled." and stays open with Cancel game enabled. Only the first cancel request was sent. Staff click Keep game, and the Overview still shows the game as Active. No other cancel request is sent.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R35</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">cancellation.test.jsx:301</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff decline identity confirmation, send the cancellation anyway.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGamePage.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">51</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 46</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A game has one booking paid $15 by card, and the payment has no Stripe charge on record. Staff open the cancellation preview: the booking shows "Follow-up required" with the payment status Paid, $0 cash, $0 credit, and "Missing Stripe charge". Staff cancel the game, and the result says the $15 refund failed because the payment has no Stripe charge, and a Money Issue was created. The "Official game cancelled" result says "Money Issues were created for unresolved money state." It shows the booking as "Follow-up required" with the payment status Paid, $0 cash, $0 credit, and "Missing Stripe charge". The page status says "Official game cancelled. Money Issue review is required."</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R38</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">cancellation.test.jsx:319</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the cancellation result needs follow-up, show the ordinary cancelled notice instead.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGamePage.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">52</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 47</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A game has one booking paid entirely with $10 of game credit. Staff open the cancellation preview, type a reason, and confirm. The API answers 409 with "Game credit could not be restored. The game was not cancelled and a Money Issue was created." The preview shows that message and stays open. Staff click Keep game. The Overview still shows the game as Active, and Cancel game stays enabled.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R37</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">cancellation.test.jsx:424</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When the cancellation returns this error, show the game as cancelled.<br>(2) When the cancellation returns this error, show no message.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>AdminOfficialGamePage.jsx</code><br>(2) <code>AdminOfficialGamePage.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">53</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 45</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The game started an hour ago. Staff open the page. Cancel game is disabled, and the reason "Games cannot be cancelled after start time." is visible on the page and describes the button.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R35</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">overview.test.jsx:189</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the page decides whether Cancel game is enabled, ignore the start time, so the button stays enabled.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGamePage.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">54</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 45</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The game is cancelled. Staff open the page. Cancel game is disabled, and the reason "Game already cancelled." is visible on the page and describes the button.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R35</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">overview.test.jsx:200</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) Put the disabled reason only in a tooltip, so it is not visible on the page.<br>(2) For a cancelled game, leave Cancel game enabled.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>AdminOfficialGamePage.jsx</code><br>(2) <code>AdminOfficialGamePage.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">78</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 45</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The game is completed. Staff open the page. Cancel game is disabled, and the reason "Only active games can be cancelled." is visible on the page and describes the button.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R35</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">overview.test.jsx:214</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the game is completed, leave Cancel game enabled.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">AdminOfficialGamePage.jsx</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">79</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 45</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The game is expired. Staff open the page. Cancel game is disabled, and the reason "Only active games can be cancelled." is visible on the page and describes the button.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R35</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">overview.test.jsx:214</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the game is expired, leave Cancel game enabled.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">AdminOfficialGamePage.jsx</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">80</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 45</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The game is removed. Staff open the page. Cancel game is disabled, and the reason "Only active games can be cancelled." is visible on the page and describes the button.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R35</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">overview.test.jsx:214</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the game is removed, leave Cancel game enabled.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">AdminOfficialGamePage.jsx</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">84</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 45</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A published, active game starts in 60 seconds, and staff keep the page open. One millisecond before the start, Cancel game is enabled. At the start, without any staff action or new request, it becomes disabled, and the reason "Games cannot be cancelled after start time." is visible on the page and describes the button. No cancellation preview is requested.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R35</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">cancellation.test.jsx:50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">While the page stays open, do not update Cancel game when the start time arrives, so it stays enabled.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGamePage.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">95</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 42</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff open the cancellation preview, which shows 1 booking and $15 in card refunds, type "Field closed", and confirm. The API answers 409 with "Cancellation impact changed. Refresh the preview before cancelling." While the page asks for the preview again, the confirm button is disabled. The new preview then shows 2 bookings and $30 in card refunds, along with the visible message. Staff confirm again, and this cancel request uses the new preview's token. The "Official game cancelled" result appears.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R49</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">cancellation.test.jsx:364</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) After the 409, keep the earlier preview usable, so staff can confirm before the new preview loads.<br>(2) Load the new preview but send its confirmation with the earlier token.<br>(3) After the 409, show no message.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>AdminOfficialGamePage.jsx</code><br>(2) <code>AdminOfficialGamePage.jsx</code><br>(3) <code>AdminOfficialGamePage.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">109</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 40</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The roster has Player 1, who paid by card. Staff cancel the game and close the result. The Overview shows the status Cancelled and a roster count of 0. On the Roster tab, the Active roster is empty and History lists Player 1.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R36</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">cancellation.test.jsx:270</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">After the cancellation succeeds, do not load the roster again, so Player 1 stays in the Active roster.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGamePage.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">112</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 62</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A game has one booking paid entirely with $10 of game credit. Staff confirm the cancellation with the reason "Field closed", and the server answers that the credit could not be restored. The page loads the cancellation preview again by itself and keeps the reason. Staff click Cancel game again, and the server result shows the $10 restored with no follow-up and no Money Issue. The result does not say Money Issues were created, and the page status says exactly "Official game cancelled."</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R37</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">cancellation.test.jsx:446</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the page shows the cancellation result, say Money Issues were created whenever the result has no follow-up.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGamePage.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">113</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 60</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A game has one booking whose $15 card payment Stripe is still processing. Staff open the cancellation preview: the booking shows "Payment processing, refunded if it succeeds" with the payment status Processing, $0 cash and $0 credit, and no follow-up. Staff type "Field closed" and confirm, and the server result shows the booking the same way with no follow-up. The result does not say Money Issues were created, and the page status says exactly "Official game cancelled."</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R33, R36</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">cancellation.test.jsx:478</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) In the cancellation preview, describe the processing payment with its raw category name.<br>(2) When the page builds the cancellation result, say Money Issue review is required while a payment is processing.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>adminOfficialGameFinancialPresentation.js</code><br>(2) <code>AdminOfficialGamePage.jsx</code></td>
    </tr>
  </tbody>
</table>

**Also retest:**

- **Game Details (F16):** community host cancellation and recipient tests, for
  the shared cancellation service
- **Admin Action Log (F27):** its tests, for the review answer the
  cancellation action saves
- **Backend fields check**
- **Game Details (F16):** its cancel request is refused for official games
- **Staff game delete (`DELETE /games/{id}`):** refused for official games
- **Community Game Detail (F33):** its cancel action accepts community games
  only and still works, for the shared cancellation service
- **Profile (F12):** deleting an account cancels only the community games the
  person hosts, for the shared cancellation service
- **Edit Official Game (F31):** it cannot cancel the game
- **General game edit (staff `PATCH /games/{id}`):** it cannot cancel the game
- **Game Checkout (F17):** a payment that succeeds after the game was
  cancelled is refunded and confirms no spot
- **Money Issues (F50):** a credit retry is refused for an issue from a
  cancellation, so the credit cannot come back while the game stays active

### Group 10 — Chat, photos, and activity

**Requirements:**

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">#</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Spec section</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Requirement</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">In the code?</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 30%; text-align: left;">What's missing</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R30</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.8; F33 Community Game Detail 3.9</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The Chat tab shows the chat summary and the chat moderation of Community Game Detail, under its moderation rules</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R31</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.8</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The Photos tab shows the venue's primary and gallery photos</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R32</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.8</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The Activity tab shows admin actions on this game with target, admin, and time</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
  </tbody>
</table>

**Backend tests:**

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">Test #</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Scenario</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 27%; text-align: left;">Expected result</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 8%; text-align: left;">Requirements</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Test</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 22%; text-align: left;">Failure check</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">File broken</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">140</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 37</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Players in an active official game sent five chat messages: three ordinary messages and two that share a phone number, which the chat flags for review. Staff removed one ordinary message with a reason. Staff open the chat summary. It shows the chat as active, with 4 visible messages, 2 needing review, and 1 removed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R30</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_chat.py:151</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff open the chat summary, report 0 messages needing review.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>chat_moderation_admin_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">141</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 37 (shared with F33)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Players sent 28 chat messages: three ordinary messages and 25 that share a phone number and need review. Staff removed one ordinary message. Staff list the All, Needs review, and Removed views, 20 messages per page. All shows 28 in total (20, then 8) and lists every message. Needs review shows 25 in total (20, then 5) and lists only the 25 flagged messages. Removed shows 1 in total and lists only the removed message.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R30</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_chat.py:182</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff list the Needs review view, return every message instead of only those needing review.<br>(2) When staff list the Removed view, return every message instead of only the removed one.<br>(3) When staff ask for the second page, ignore the offset and return the first 20 messages again.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>chat_moderation_admin_service.py</code><br>(2) <code>chat_moderation_admin_service.py</code><br>(3) <code>chat_moderation_admin_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">142</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 37 (shared with F33)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player sent "Call me at 312-555-0199", which the chat flags for review. In the Needs review list the message shows as visible and needing review, with two medium flags: phone number and off-platform contact. Staff open the message. The API returns 200 with its full text, "Call me at 312-555-0199".</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R30</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_chat.py:226</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff open the message, return only the shortened excerpt instead of the full text.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>chat_moderation_admin_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">143</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 37 (shared with F33)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player sent a message that the chat flags for review. Staff mark it reviewed. The API returns 200, the message is marked reviewed, and the Needs review list is empty.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R30</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_chat.py:250</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff mark the message reviewed, leave it needing review.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>chat_moderation_admin_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">144</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 37 (shared with F33)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player sent "See you there", which does not need review. Staff mark it reviewed. The API returns 409 with "Only messages needing review can be marked reviewed." The message stays clear. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R30</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_chat.py:266</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff mark a message reviewed, accept any message, including one that does not need review.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>chat_moderation_admin_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">145</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 37 (shared with F33)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player sent a message that the chat flags for review, and another confirmed player has not read it. Staff remove the message with a reason. The API returns 200. The message is marked removed by an admin and reviewed. The other player no longer sees it in the chat, and their unread count is 0.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R30</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_chat.py:288</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff remove the message, leave it visible to the players.<br>(2) When staff remove the message, leave it needing review.<br>(3) When staff remove the message, keep counting it in the players' unread count.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>game_chat_service.py</code><br>(2) <code>chat_moderation_admin_service.py</code><br>(3) <code>game_chat_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">146</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 37 (shared with F33)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player sent a message that is visible. Staff try to remove it without a reason. The API returns 400 with "reason is required." The message stays visible. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R30</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_chat.py:322</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff remove a message, accept a request with no reason.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>chat_moderation_admin_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">147</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 37 (shared with F33)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player sent a message, and staff removed it with a reason. Staff restore it with the reason "Removed by mistake". The API returns 200. The message is visible again, and the sender sees it in the chat with its full text.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R30</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_chat.py:358</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff restore the message, leave it hidden.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>chat_moderation_admin_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">148</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 37 (shared with F33)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player sent "Wrong game, sorry" and then deleted it themselves. Staff try to restore it with a reason. The API returns 409 with "Only messages removed by an admin can be restored." The message stays removed. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R30</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_chat.py:390</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff restore a message, accept any removed message, including one its sender deleted.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>chat_moderation_admin_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">149</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 38</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The game's venue has a primary photo and two gallery photos. The venue's photos are requested. The API returns 200 with all three photos in order: the primary photo marked as primary, then both gallery photos, each with its role and image link.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R31</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_photos.py:118</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the venue's photos are listed, leave out the primary photo.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>venue_image_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">150</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 39</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff member Avery Staff added a player, made them host, and then removed the host designation. Staff open the game's activity. It lists "Official host assigned" and "Official host removed", each with Avery Staff as the admin, the game as the target, and a time.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R32</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_activity.py:44</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff assign or remove the host, save the action without the game as its target, so it does not appear in the game's activity.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_roster_service.py</code>, <code>admin_action_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">151</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 39</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff member Avery Staff added a player and then removed them. Staff open the game's activity. It lists exactly "Player added by admin" and "Player removed by admin", each with Avery Staff as the admin, the player's name as the target, and a time.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R32</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_activity.py:60</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff remove the player, save the action without the game as its target, so it does not appear in the game's activity.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_player_removal_service.py</code>, <code>admin_action_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">152</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 39</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff member Avery Staff cancels the game. Staff open the game's activity. It lists exactly one action, "Official game cancelled", with Avery Staff as the admin, the game as the target, and a time.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R32</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_activity.py:81</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff cancel the game, save the action without the game as its target, so it does not appear in the game's activity.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>game_cancellation_service.py</code>, <code>admin_action_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">208</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 37 (shared with F33)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff removed a player's message. Staff then try to restore it without a reason. The API returns 400 with "reason is required." The message stays removed. No game, booking, roster, waitlist, change request, money, chat, or notice record is added or changed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R30</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_chat.py:338</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff restore a message, accept a request with no reason.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>chat_moderation_admin_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">209</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 39</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A game has 52 recorded staff edits, each a minute apart, and another game has one action that is newer than all of them. Staff open the first game's activity. It returns the 50 newest actions for that game, newest first, and says older actions exist. Staff load older actions. The remaining 2 come back, and no more remain. Across both pages, every action of that game appears exactly once in order, and the other game's action never appears.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R32</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_activity.py:93</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff load older actions, ignore the saved position and return the newest 50 again.<br>(2) When staff open the game's activity, return every game's actions instead of only this game's.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>admin_action_display_service.py</code><br>(2) <code>admin_action_display_service.py</code></td>
    </tr>
  </tbody>
</table>

**Frontend tests:**

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">Test #</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Scenario</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 27%; text-align: left;">Expected result</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 8%; text-align: left;">Requirements</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Test</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 22%; text-align: left;">Failure check</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">File broken</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">55</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 37</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The chat has two visible messages, one of which needs review: Player 1's message, a long one that the list shortens to an excerpt ending in "...", needs review with the flag Harassment: Medium. Player 2's message is ordinary. Staff open Chat. The summary shows the game setting Enabled, the room Active, 2 visible, 1 needing review, and 0 removed. The message list shows Player 1 and Player 2; Player 1's message shows the excerpt and "Needs review · Harassment: Medium".</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R30</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">chat.test.jsx:113</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the page builds the Chat tab, show the summary without the message list.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminChatModerationPanel.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">56</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 37 (shared with F33)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The chat has 25 messages: Player 1's, the newest, needs review, and staff removed Player 25's, the oldest. Staff open Chat. The filters are All messages, Needs review, and Removed. All messages shows 20 messages, "1-20 of 25", and a disabled Previous button. Staff click Next: the page shows "21-25 of 25" with Players 21 to 25. Staff click Previous: it shows "1-20 of 25" again. Staff choose Needs review, which shows only Player 1's message, and then Removed, which shows only Player 25's message. The page asks for each view and offset in turn, 20 at a time: All at 0, All at 20, All at 0, Needs review at 0, and Removed at 0.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R30</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">chat.test.jsx:134</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff click Next, ask for the same offset again instead of the next 20 messages.<br>(2) When staff choose Needs review or Removed, keep asking for all messages.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>AdminChatModerationPanel.jsx</code><br>(2) <code>AdminChatModerationPanel.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">57</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 37 (shared with F33)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Player 1's message, a long one that the list shortens to an excerpt ending in "...", needs review with the flag Harassment: Medium. Staff click View on it. The Message Details dialog shows the message's full text, the visibility Visible, the review status Needs Review, and the flag Harassment: Medium.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R30</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">chat.test.jsx:202</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">In the Message Details dialog, show only the excerpt instead of the full text.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminChatModerationPanel.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">58</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 37 (shared with F33)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Player 1's message, a long one that the list shortens to an excerpt ending in "...", needs review with the flag Harassment: Medium. Staff open it and click Mark reviewed. One review request is sent. The summary then shows 0 needing review, and the message no longer says Needs review.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R30</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">chat.test.jsx:220</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff click Mark reviewed, send no request.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminChatModerationPanel.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">59</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 37 (shared with F33)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff open a visible message and choose Remove, or open a message staff removed and choose Restore (one case for each). Staff click Confirm without a reason: the dialog shows "Reason is required." and no request is sent. Staff type "Off topic" and confirm: one request is sent with that reason.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R30</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">chat.test.jsx:246</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) When staff confirm Remove without a reason, send the request anyway.<br>(2) When staff confirm Restore without a reason, send the request anyway.<br>(3) When staff confirm with a typed reason, send the request without it.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>AdminChatModerationPanel.jsx</code><br>(2) <code>AdminChatModerationPanel.jsx</code><br>(3) <code>AdminChatModerationPanel.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">60</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 37 (shared with F33)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A message was removed by its sender, not by staff. Staff open it. The Message Details dialog shows the visibility Removed and offers no Restore button.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R30</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">chat.test.jsx:278</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">In the Message Details dialog, offer Restore for every removed message, including one its sender removed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminChatModerationPanel.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">61</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 38</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The game's venue has a primary photo and two gallery photos. Staff open Photos. The first card, headed Primary, shows only the primary photo. The second card shows both gallery photos.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R31</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">photos_and_activity.test.jsx:66</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the page builds the Photos tab, show only the primary photo.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGamePage.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">62</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 39</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The game has two admin actions; the newest is "Player removed by admin" with the target Player 4. Staff open Activity. The page asks for this game's actions, and the tab shows both. The first shows "Player removed by admin", the target Player 4, the admin Staff Admin under Changed by, and the time.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R32</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">photos_and_activity.test.jsx:115</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the page builds an activity card, leave out the admin.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGameAuditTab.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">63</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 39</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The game has 51 admin actions: staff created it, then edited it 50 times. The first page holds the newest 50 actions and a cursor to the next page, and the second holds "Official game created". Staff open Activity, which shows 50 actions and a Load older activity button. Staff click it. The page asks for this game's next page with that cursor. The tab then shows all 51 actions, newest first, ending with "Official game created", and the button is gone.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R32</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">photos_and_activity.test.jsx:135</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">In the Activity tab, offer no way to load older actions.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGameAuditTab.jsx</code></td>
    </tr>
  </tbody>
</table>

**Also retest:**

- **Community Game Detail (F33):** shared chat moderation callers; any
  existing moderation tests for list, reveal, review, remove, and restore
- **Need a Sub Post (F35):** shared chat moderation callers; any existing
  moderation tests for list, reveal, review, remove, and restore
- **Game Details (F16):** players see no text of a message staff removed, and
  it no longer counts as unread

### Group 11 — Historical game content

**Requirements:**

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">#</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Spec section</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Requirement</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">In the code?</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 30%; text-align: left;">What's missing</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R42</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.11</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Cancelled, completed, expired, and removed games and the existing content in all their tabs remain viewable for history</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Yes</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">—</td>
    </tr>
  </tbody>
</table>

**Backend tests:**

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">Test #</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Scenario</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 27%; text-align: left;">Expected result</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 8%; text-align: left;">Requirements</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Test</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 22%; text-align: left;">Failure check</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">File broken</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">8</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">For each status (cancelled, completed, expired, and removed), staff open an official game with that status. The API returns 200 with the game and its status.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R42</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_game_and_lists.py:473</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff open a game, answer 404 for any game that is not active.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>official_game_service.py</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">167</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">For each status (cancelled, completed, expired, and removed), a $10 game has two saved roster rows: one player's current row (cancelled for the cancelled game, otherwise confirmed) and an earlier player's removed row. Staff read the roster. The API returns 200 with both rows, each with its status, joined date, and cancelled date. The game's status hides no rows.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R12, R42</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_game_and_lists.py:489</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff read the roster of a game that is not active, refuse the request or leave out its rows.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">official_game_service.py</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">168</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">For each status (cancelled, completed, expired, and removed), a game has a saved two-player booking (cancelled for the cancelled game). Staff read Bookings. The API returns 200 with the booking and its booking status, payment status, party size, total, booked time, created time, and cancelled time.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R27, R42</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_game_and_lists.py:528</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff read the bookings of a game that is not active, refuse the request.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">official_game_service.py</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">169</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">For each status (cancelled, completed, expired, and removed), a 3v3 game with 6 of 6 spots filled has three waiting parties, and the last has a saved waitlist entry at position 3 for a party of two, with a $20 authorization on a Visa card ending 4242 (cancelled for the cancelled game, otherwise expired). Staff read Waitlist. The API returns 200 with the entry and its player, position, party size, status, card, authorized amount, auto-charge consent time, and joined time.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R28, R42</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_game_and_lists.py:574</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff read the waitlist of a game that is not active, refuse the request.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">official_game_service.py</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">170</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">In a $10 game, one player paid $6 by card and $4 with game credit, and staff removed them, refunding the $6 and restoring the $4 credit. Another player paid $10 by card and left on time, choosing game credit, and got $10 in new game credit. The game then becomes cancelled, completed, expired, or removed (one case for each). Staff read Money. The API returns 200 with both card payments, the $6 refund, the $10 new game credit, and the first booking's credit uses.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R29, R42</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_game_and_lists.py:639</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff read Money for a game that is not active, refuse the request or leave out its records.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">official_game_service.py</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">171</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player sent a message that the chat flags for review. The game then becomes cancelled, completed, expired, or removed (one case for each), and its chat is closed. Staff list the chat messages. The API returns 200 with the message, still visible and needing review.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R30, R42</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_chat.py:102</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff list the chat messages of a game that is not active, refuse the request or hide its messages.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">chat_moderation_admin_service.py</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">172</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A player sent a message that the chat flags for review. The game then becomes cancelled, completed, expired, or removed (one case for each), and its chat is closed. Staff open the chat summary. The API returns 200 with the chat closed, 1 visible message, 1 needing review, and 0 removed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R30, R42</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_chat.py:124</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff open the chat summary of a game that is not active, refuse the request or reset its counts.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">chat_moderation_admin_service.py</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">173</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff member Avery Staff added a player to the game. The game then becomes cancelled, completed, expired, or removed (one case for each). Staff open the game's activity. It lists exactly "Player added by admin", and for the cancelled game also "Official game cancelled". "Player added by admin" shows Avery Staff as the admin, the player's name as the target, and the time it was saved.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R32, R42</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">test_activity.py:138</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff open the activity of a game that is not active, leave out the game or its actions.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">admin_action_display_service.py</td>
    </tr>
  </tbody>
</table>

**Frontend tests:**

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">Test #</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Scenario</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 27%; text-align: left;">Expected result</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 8%; text-align: left;">Requirements</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Test</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 22%; text-align: left;">Failure check</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">File broken</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">14</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Staff cancelled the game with the reason "Field closed". Staff open the page. The summary appears, the Overview shows the status Cancelled, and all eight tabs are offered: Overview, Roster, Bookings, Waitlist, Money, Chat, Photos, and Activity.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R42</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">overview.test.jsx:140</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the game is cancelled, hide the summary and tabs.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGamePage.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">75</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The game is completed. Staff open the page. The summary appears, the Overview shows the status Completed, and all eight tabs are offered: Overview, Roster, Bookings, Waitlist, Money, Chat, Photos, and Activity.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R42</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">overview.test.jsx:156</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the game is completed, hide the summary and tabs.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">AdminOfficialGamePage.jsx</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">76</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The game is expired. Staff open the page. The summary appears, the Overview shows the status Expired, and all eight tabs are offered: Overview, Roster, Bookings, Waitlist, Money, Chat, Photos, and Activity.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R42</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">overview.test.jsx:156</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the game is expired, hide the summary and tabs.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">AdminOfficialGamePage.jsx</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">77</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The game is removed. Staff open the page. The summary appears, the Overview shows the status Removed, and all eight tabs are offered: Overview, Roster, Bookings, Waitlist, Money, Chat, Photos, and Activity.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R42</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">overview.test.jsx:156</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When the game is removed, hide the summary and tabs.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">AdminOfficialGamePage.jsx</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">88</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The game is cancelled, completed, expired, or removed (one case for each). Its roster has Player 1 and their guest, plus Player 3, who staff removed earlier; for the cancelled game, Player 1 and the guest were still on the game when staff cancelled it. Staff open the Roster tab. For the completed, expired, and removed games, the Active roster lists Player 1 and the guest. In History, Player 3 appears as Removed with the date; for the cancelled game, Player 1 and the guest also appear in History as Game cancelled with the date the game was cancelled.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R12, R42, R54</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">roster.test.jsx:88</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) Once the game is no longer active, hide the roster content.<br>(2) Label the players who were on the game when staff cancelled it as Removed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>AdminOfficialGameRosterPanel.jsx</code><br>(2) <code>AdminOfficialGameRosterPanel.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">89</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The game is cancelled, completed, expired, or removed (one case for each), and Player 1 has a saved paid booking for one player (cancelled for the cancelled game). Staff open Bookings. The booking card shows Player 1, the booking status (Cancelled, or Confirmed for the other games), the payment status (Refunded for the cancelled game, or Paid for the other games), a party of 1 player, and the timeline (the cancelled time, or the booked time for the other games).</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R27, R42</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">ledgers.test.jsx:116</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Once the game is no longer active, show the Bookings tab button but hide the booking cards.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">AdminOfficialGamePage.jsx</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">90</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The game is cancelled, completed, expired, or removed (one case for each), and all 6 spots of its 3v3 roster were taken. Player 1 has a saved waitlist entry at position 1 for a party of 2, with a $30 authorization on a card Stripe saved as visa ending 4242 (cancelled for the cancelled game, otherwise expired). Staff open Waitlist. The row shows Player 1, #1, the cancelled or expired status, the party of 2, Visa ending 4242 with the auto-charge consent version, $30, and the cancelled or expired time.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R28, R42</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">ledgers.test.jsx:218</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) Once the game is no longer active, hide the waitlist entries.<br>(2) Show the card brand as Stripe saves it, in lower case.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">(1) <code>AdminOfficialGameWaitlistTab.jsx</code><br>(2) <code>AdminOfficialGameWaitlistTab.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">91</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The game is cancelled, completed, expired, or removed (one case for each), and before that Player 1 paid for a $15 spot with $10 by card and $5 of a game credit staff gave them, then left on time for a refund. Staff open Money. Payments shows Player 1's $10 payment, Refunds the $10 player-cancellation refund, Credit grants the $5 admin credit with $5 available, and Credit usage the $5 restore (restored) and then the $5 redeem (redeemed).</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R29, R42</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">ledgers.test.jsx:301</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Once the game is no longer active, hide the money records.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"><code>AdminOfficialGamePage.jsx</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">92</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The game is cancelled, completed, expired, or removed (one case for each), and its chat is closed with one message: Player 1's message, a long one that the list shortens to an excerpt ending in "...", needs review with the flag Harassment: Medium. Staff open Chat. The summary shows the room Closed, 1 visible, 1 needing review, and 0 removed. The message list shows Player 1's message with the excerpt and "Needs review · Harassment: Medium". The page asks for the message list once.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R30, R42</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">chat.test.jsx:70</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Once the game is no longer active, hide the chat content.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">AdminOfficialGamePage.jsx</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">93</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The game is cancelled, completed, expired, or removed (one case for each), and its venue has a primary photo and a gallery photo. Staff open Photos. The first card, headed Primary, shows the primary photo, and the second card shows the gallery photo. The page asks for the venue's photos once.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R31, R42</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">photos_and_activity.test.jsx:41</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Once the game is no longer active, hide the venue photos.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">AdminOfficialGamePage.jsx</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">94</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 50</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">The game is cancelled, completed, expired, or removed (one case for each), and it has the saved action "Player added by admin", with the target Player 1; the cancelled game also has "Official game cancelled", which is newer. Staff open Activity. The page asks for this game's actions, and the tab shows exactly those actions, newest first. "Player added by admin" shows the target Player 1, Staff Admin under Changed by, and the time.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R32, R42</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">photos_and_activity.test.jsx:86</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Once the game is no longer active, hide its actions.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">AdminOfficialGamePage.jsx</td>
    </tr>
  </tbody>
</table>

**Also retest:** —

## 2. Blocked

- **Suspension not blocked by a host assignment (R9; backend row 154).** *Dependency:* User Detail (F40) must remove the `future_official_host` blocker from user suspension, against User Detail Sections 3.5 and 3.12. *Remaining:* write the test and its failure check, and set R9 to Yes. The rest of the suspended-host behavior (R10, R11) is not blocked: its tests set the account to suspended directly.

**Requirements:**

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">#</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Spec section</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Requirement</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">In the code?</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 30%; text-align: left;">What's missing</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">R9</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">3.4; F40 User Detail 3.5, 3.12</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">Suspension does not remove a host designation or booking, and a host assignment does not block suspension</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">No</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">User suspension (owned by User Detail, F40) refuses to suspend a user who hosts a future official game. See Blocked</td>
    </tr>
  </tbody>
</table>

**Backend tests:**

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">Test #</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Scenario</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 27%; text-align: left;">Expected result</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 8%; text-align: left;">Requirements</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Test</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 22%; text-align: left;">Failure check</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">File broken</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">154</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">F30 - Scenario 18 (shared with F40)</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">A user is the host of a future official game and has a confirmed booking in it. Staff suspend the user. The suspension succeeds. The game still names the person as host, and their booking stays confirmed.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">R9</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"></td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">When staff suspend the user, refuse because they host a future official game.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"></td>
    </tr>
  </tbody>
</table>

**Frontend tests:** None.
