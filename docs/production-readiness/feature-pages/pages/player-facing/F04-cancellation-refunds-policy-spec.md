# F04 — Cancellation & Refunds Policy

## 1. Existing Route(s)

- `/policies/cancellation-refunds`

## 2. Purpose

This page explains the current published summary of cancellation, refund, credit, waitlist, guest, and weather rules for Pickup Lane games.

## 3. Functional Requirements

### 3.1. Read the Policy

Visitors can read the policy by topic. The footer links here; [Game Details](F16-game-details-spec.md) shows a game-specific summary and opens the same policy content in a modal.

No account is required. This page explains rules; it does not cancel a booking, issue a refund, or change game status. Those actions and outcomes belong to the game and booking workflows.

### 3.2. Current Policy Summary

The policy covers these topics:

- Official game cancellation at least 24 hours before start lets the player choose a refund to the original payment method or game credit for the cancelled places; later cancellation may not be refunded. See [Game Details](F16-game-details-spec.md#43-host-and-player-changes). A player for whom changed official-game details no longer work may request removal and choose a refund to the original payment method or game credit, including after that cutoff. The booking remains confirmed until the removal and corresponding request are processed; the edit or request alone issues no refund or credit.
- Pickup Lane cancellation of an official game returns eligible paid value through refund and/or restoration of used game credit.
- Community host payments occur outside Pickup Lane, directly between players and the organizer. A game's organizer-provided cancellation/refund terms apply when available; without them, players must confirm payment and refund arrangements with the organizer. Any payment dispute or refund remains between the players and the original organizer, including when a community game is cancelled because staff removed a suspended host. Pickup Lane does not process or guarantee those refunds.
- Waitlisted players pay only if confirmed; guest cancellation follows the relevant game policy.
- Unsafe weather or field conditions may cause an outdoor game to be cancelled.

The page explicitly states that the policy is a working development version awaiting final legal review.

### 3.3. Leave the Page

The brand opens Landing. The Back control returns to a supplied origin when available, otherwise to Landing.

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
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open the policy directly while signed out or signed in.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Both viewers can read every current section without a sign-in gate.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">2</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open the full policy from the footer and the Game Details modal.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Both surfaces show the same cancellation and refund policy content.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">3</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Read the policy without a game context.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The general policy remains readable; no booking or refund action is offered.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">4</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Read official, community, waitlist, guest, and weather sections.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Each topic appears with the current policy summary and development notice.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">5</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Read the rule for a player unable to accept changed official-game details.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The policy explains the request-to-leave choice and original-method refund or game credit, including after the usual cutoff; value is returned when removal and the corresponding request are processed, not merely when the game is edited.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">6</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Read the community-game payment and refund summary.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">It identifies organizer-provided terms when available and does not promise a refund when none were provided; players are directed to confirm arrangements with the organizer.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">7</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Read the community-game summary for a game cancelled after staff removed its suspended host.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The policy states that payment disputes and refunds remain between the players and the original organizer, and that Pickup Lane does not process or guarantee them.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">8</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Select the brand or Back control.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">The brand opens Landing; Back returns to a supplied origin when present.</td>
    </tr>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">9</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Open the policy without origin state.</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">Back opens Landing.</td>
    </tr>
  </tbody>
</table>

## 5. Open Items to Resolve

- **Launch cancellation policy — unresolved content:** The current wording explicitly awaits final legal review. Evidence: `frontend/src/features/legal/legalPolicies.js:88-89`.
- **Policy text missing current rules — implementation gap:** The page's Official games and Community games sections do not yet state the request to leave after changed official-game details, organizer-provided cancellation and refund terms, or that payment disputes and refunds remain between the players and the original organizer, including after staff remove a suspended host. Evidence: `frontend/src/features/legal/legalPolicies.js:64-75`.
