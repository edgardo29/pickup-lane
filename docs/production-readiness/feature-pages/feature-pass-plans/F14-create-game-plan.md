# F14 — Create Game Feature Pass Plan

**Page specification:** `docs/production-readiness/feature-pages/pages/player-facing/F14-create-game-spec.md`  
**Endpoints:** `GET /user-payment-methods`, `GET /community-games/publish-fee` (new), `POST /community-games/publish`, `GET /community-games/publish-attempts/{attempt_id}`; email verification uses the shared [Email Verification](../pages/player-facing/F11-email-verification-spec.md) flow. `GET /host-publish-fees/me` is no longer called once the publish-fee check replaces it.

## 1. Page requirements

| # | Spec section | Requirement | In the code? | What's missing |
|---|---|---|---|---|
| R1 | 3.1 | Four-step form (game, location, notes and payment, review) with a shorter live preview | Yes | — |
| R2 | 3.1 | Game setup: date, start and end time, player group, format, skill level, indoor or outdoor, total spots, player price | Yes | — |
| R3 | 3.1 | Location requires venue name, street, city, state, and ZIP; neighborhood, parking notes, game notes, and host rules are optional | Yes | — |
| R4 | 3.1 | A paid game needs at least one host payment method, a free game none, and at most two are listed | Yes | — |
| R5 | 3.1 | Back moves through the form and keeps entered values | Yes | — |
| R6 | 3.1 | Cancel asks before discarding changes, returns to Browse Games when nothing needs saving, and leaving publishes or saves nothing | Yes | — |
| R7 | 3.2 | An unverified host sees the email-verification blocker and a Verify Email action to request or resend a link | Yes | — |
| R8 | 3.2 | An expired or invalid link leads back to resending; a verified account returns to Create Game with entered information where applicable and without signing in again | Yes | — |
| R9 | 3.2 | Review shows the player price, the off-app host payment details, and a verified publish fee | Yes | — |
| R10 | 3.2, 4.2 | Each account's first published community game has its fee waived once; later publications cost $4.99 | Yes | — |
| R11 | 3.2 | If publication history cannot be checked, review shows an error and Retry and does not assume a free publication | Yes | — |
| R12 | 3.2 | Publish can require saved-card authentication and may stay pending while the fee outcome is checked | Yes | — |
| R13 | 3.2 | A completed publish shows a success state linking to the new Game Details page | Yes | — |
| R14 | 4.1 | Only an active, email-verified account eligible to host can publish | Yes | — |
| R15 | 4.1 | Suspension and an administrative hosting restriction block new publication; managing games already hosted stays with Edit Game and Game Details | Yes | — |
| R16 | 4.1 | A host has at most one active published community game on a local calendar date | Yes | — |
| R17 | 4.1 | The start is in the future, no more than 21 days ahead in the game's local calendar, and the end is after the start | Yes | — |
| R18 | 4.1 | Formats run from 3v3 through 11v11; capacity fits the format and is at most 99 | Yes | — |
| R19 | 4.2 | The fee belongs to the host, is charged only when publishing, and is verified from publication history before it is shown or publication is enabled | Yes | — |
| R20 | 4.2 | The amount charged matches the verified amount shown, even if eligibility changes before submission | Yes | — |
| R21 | 4.2 | A paid publish needs a usable saved card, the default card when available | Yes | — |
| R22 | 4.2 | Player payments for paid community games stay between host and players; Pickup Lane does not charge players | Yes | — |
| R23 | 4.2 | Publication creates the game, its venue association, the host's roster place, and community details as one workflow | Yes | — |
| R24 | 4.2 | A failed or still-pending publish fee is never presented as a published game | Yes | — |
| R25 | 4.3 | New community games allow guests and waitlisting; the host guest limit follows the format | Yes | — |
| R26 | 4.3 | The title is the venue name and format; the host does not type one | Yes | — |
| R27 | 4.1 | The form reads and shows the date and times in the game's time zone, America/Chicago at launch; today and the 21-day limit use that calendar | Yes | — |

## 2. Test scenarios

One row per specified case from Sections 3–5 of the page specification.

- **Test #**: the row's number in its table.
- **Scenario**: the page's Section 5 scenario, written as the tests tag it (`F13-9` is scenario 9); "Section 4.1" names a spec rule the result also comes from.
- **Expected result**: the spec's own words for the part this test proves.
- **Requirements**: the Section 1 requirements the test proves.
- **Failure check** and **File broken**: the temporary break that made the test fail, and the file it was made in.

### 2.1 Backend tests

| Test # | Scenario | Expected result | Requirements | Test | Failure check | File broken |
|---|---|---|---|---|---|---|
| 1 | F14-2 | A valid free game with no host payment method publishes with its setup, venue, notes, and host rules saved | R2, R3, R4 | `test_a_free_game_with_no_host_payment_method_publishes_with_its_details` | Publishing dropped the game notes | `community_game_publish_service.py` |
| 2 | F14-2, Section 4.2 | Publication creates the game, its venue association, the host's confirmed roster place, and its community details together | R23 | `test_publication_creates_the_game_venue_host_place_and_details_together` | Publishing did not add the host's roster place | `community_game_publish_service.py` |
| 3 | F14-3, Section 4.2 | A paid game publishes with up to two host payment methods, which players pay outside Pickup Lane | R4, R22 | `test_a_paid_game_publishes_with_two_host_payment_methods_paid_outside_the_app` | Publishing saved no host payment methods | `community_game_publish_service.py` |
| 4 | F14-3 | A paid game with no host payment method is not published | R4 | `test_a_paid_game_with_no_host_payment_method_is_not_published` | Removed the "paid game needs a host payment method" check | `community_game_publish_service.py` |
| 5 | F14-3 | A game with more than two host payment methods is not published | R4 | `test_a_game_with_more_than_two_host_payment_methods_is_not_published` | Allowed three host payment methods | `community_game_publish_schema.py` |
| 6 | F14-4, Section 4.2 | The host's first publication has its fee waived | R10 | `test_the_hosts_first_publication_has_its_fee_waived` | The first-game waiver was recorded as a staff waiver | `community_game_publish_service.py` |
| 7 | F14-4, Section 4.2 | A later publication charges $4.99 to the host's saved card, and success creates the game with its fee paid | R10, R19, R21 | `test_a_later_publication_charges_the_fee_to_the_saved_card_then_publishes` | Failed before the change | — |
| 8 | F14-4, Section 4.2 | The publish-fee check reports the waiver before the first publication and $4.99 after it, without changing anything | R9, R10, R19 | `test_the_fee_check_reports_the_waiver_then_the_fee_without_changing_anything` | The fee check reported $4.99 to a host who had never published | `community_game_publish_service.py` |
| 9 | F14-6 | A signed-out visitor cannot publish | R14 | `test_a_signed_out_visitor_cannot_publish` | The publish route let signed-out requests in and reported success | `community_game_publish_routes.py` |
| 10 | F14-6 | A host whose email is not verified cannot publish, and nothing is created | R14 | `test_a_host_whose_email_is_not_verified_cannot_publish` | The verified-email check accepted unverified emails | `auth_service.py` |
| 11 | F14-6, Section 4.1 | A host whose hosting is restricted cannot publish a new community game | R15 | `test_a_host_whose_hosting_is_restricted_cannot_publish` | Hosting access accepted restricted hosts | `hosting_access_service.py` |
| 12 | F14-6, Section 4.1 | A suspended host cannot publish a new community game | R15 | `test_a_suspended_host_cannot_publish` | Publishing accepted suspended accounts | `community_game_publish_routes.py`, `community_game_publish_service.py` |
| 13 | F14-7, Section 4.1 | A start in the past is refused and no game is published | R17 | `test_a_start_in_the_past_is_not_published` | Removed the "start must be in the future" check | `game_rules.py` |
| 14 | F14-7, Section 4.1 | An end at or before the start is refused and no game is published | R17 | `test_an_end_at_or_before_the_start_is_not_published` | Removed the "end after start" check and moved the stored end past the start | `game_rules.py`, `community_game_publish_service.py` |
| 15 | F14-7, Section 4.1 | Capacity below the format's minimum is refused and no game is published | R18 | `test_capacity_below_the_formats_minimum_is_not_published` | Removed the format's minimum capacity check | `game_rules.py` |
| 16 | F14-7, Section 4.1 | Capacity above 99 is refused and no game is published | R18 | `test_capacity_above_99_is_not_published` | Allowed 100 spots | `community_game_publish_schema.py`, `game_rules.py` |
| 17 | F14-7, Section 4.1 | A format outside 3v3 through 11v11 is refused and no game is published | R18 | `test_a_format_outside_3v3_to_11v11_is_not_published` | The publish request accepted any format text | `community_game_publish_schema.py` |
| 18 | F14-7 | A blank or spaces-only venue name, street, city, state, or ZIP is refused and no game is published | R3 | `test_a_blank_required_location_field_is_not_published` | Required location fields accepted blank text | `community_game_publish_schema.py` |
| 19 | F14-7 | A venue field longer than its stored limit is refused as invalid instead of failing on the server | R3 | `test_a_location_field_longer_than_its_stored_length_is_refused_as_invalid` | Over-long location fields were cut to fit instead of refused | `community_game_publish_schema.py` |
| 20 | F14-7 | An unknown player group, skill level, or indoor or outdoor value is refused as invalid | R2 | `test_an_unknown_setup_choice_is_refused_as_invalid` | Unknown setup choices were accepted and stored as a default | `community_game_publish_schema.py`, `game_rules.py`, `community_game_publish_service.py` |
| 21 | F14-7 | A negative or over-limit player price is refused as invalid and no game is published | R2 | `test_a_negative_or_over_limit_player_price_is_refused_as_invalid` | The publish request accepted any price | `community_game_publish_schema.py`, `game_rules.py`, `community_game_publish_service.py` |
| 22 | F14-8, Section 4.1 | A second active game on the same local date is refused with the existing-date message, and the first game is unchanged | R16 | `test_a_second_game_on_the_same_local_date_is_refused_and_the_first_is_unchanged` | Removed the same-date check before the fee | `community_game_publish_service.py` |
| 23 | F14-8, Section 4.2 | A paid publication on a date that already has the host's game is refused before any fee is charged | R16, R19 | `test_a_paid_publication_on_a_date_with_the_hosts_game_is_refused_before_any_charge` | Removed the same-date check before the fee | `community_game_publish_service.py` |
| 24 | F14-9 | A fee that needs card authentication returns that requirement and creates no game yet | R12, R24 | `test_a_fee_that_needs_card_authentication_returns_that_step_and_no_game` | A fee needing authentication was reported as processing | `community_game_publish_service.py` |
| 25 | F14-9 | A pending fee creates no game; once Stripe reports success, the attempt shows as published with the new game | R12, R24 | `test_a_pending_fee_creates_no_game_until_stripe_reports_success` | Failed before the change | — |
| 26 | F14-10 | A fee-bearing publication without a saved card is refused and nothing is charged | R21 | `test_a_fee_bearing_publication_without_a_saved_card_is_refused` | Charged the fee without a saved card | `community_game_publish_service.py` |
| 27 | F14-10, Section 4.2 | An expired card cannot pay the fee, and nothing is charged | R21 | `test_an_expired_card_cannot_pay_the_fee` | Removed both expired-card checks | `payment_method_service.py` |
| 28 | F14-10, Section 4.2 | A card no longer linked to the host at Stripe cannot pay the fee, and nothing is charged | R21 | `test_a_card_no_longer_linked_at_stripe_cannot_pay_the_fee` | Removed the check that Stripe still links the card to the host | `payment_method_service.py` |
| 29 | F14-10 | A declined card fails the attempt and publishes no game | R24 | `test_a_declined_card_fails_the_attempt_and_publishes_no_game` | A declined card was reported as processing | `community_game_publish_service.py` |
| 30 | F14-12 | Submitting the same free publication twice creates one game; the repeat is refused with the existing-date message and charges no fee | R16, R23 | `test_submitting_the_same_free_publication_twice_creates_one_game_and_no_fee` | Removed the same-date check before the fee | `community_game_publish_service.py` |
| 31 | F14-12 | A second paid submission while the first fee is pending is refused, leaving one payment | R19, R23 | `test_a_second_paid_submission_while_the_first_fee_is_pending_is_refused` | A new paid submission expired the pending one and charged again | `community_game_publish_service.py` |
| 32 | F14-13, Section 4.1 | A start exactly 21 days ahead in the game's local calendar publishes | R17 | `test_a_start_late_on_the_21st_local_day_ahead_publishes` | Set the scheduling limit to 20 days | `game_rules.py` |
| 33 | F14-13, Section 4.1 | A start 22 days ahead in the game's local calendar is refused | R17 | `test_a_start_early_on_the_22nd_local_day_ahead_is_refused` | Set the scheduling limit to 22 days | `game_rules.py` |
| 34 | F14-15, Section 4.2 | A publication whose shown fee no longer matches the fee due is refused before any charge or game, and the response gives the corrected fee | R20 | `test_a_fee_other_than_the_one_shown_is_refused_before_any_charge` | Removed the check of the fee shown | `community_game_publish_service.py` |
| 35 | F14-16 | A newly verified account can publish a game and also create a Need a Sub post | R8, R14 | `test_a_newly_verified_account_can_publish_and_create_a_sub_post` | Verification no longer made the account eligible to host | `hosting_access_service.py` |
| 36 | F14-17, Section 4.3 | The published game's title is the venue name and format | R26 | `test_the_published_games_title_is_the_venue_name_and_format` | The title was the venue name only | `community_game_publish_service.py` |
| 37 | F14-2, Section 4.3 | A new community game allows guests and waitlisting, with the host guest limit set by the format | R25 | `test_a_new_game_allows_guests_and_waitlisting_with_a_host_guest_limit_by_format` | New games had waitlisting off | `community_game_publish_service.py` |

### 2.2 Frontend tests

| Test # | Scenario | Expected result | Requirements | Test | Failure check | File broken |
|---|---|---|---|---|---|---|
| 1 | F14-1 | The four-step form loads with the game, location, notes and payment, and review steps plus a live preview | R1 | `F14-1: the four-step form loads with its steps and a live preview` | The live preview was not shown | `CreateGameLayout.jsx` |
| 2 | F14-17, Section 4.3 | The form has no title field, and the live preview is headed by the venue name | R26 | `F14-17: the form has no title field, and the preview is headed by the venue name` | The preview was always headed "Community Game" | `CreateGamePreview.jsx` |
| 3 | F14-2 | Review of a free game shows the full setup, venue, optional notes and rules, a Free player price, and no required host payment method | R2, R3, R9 | `F14-2: review of a free game shows the setup, venue, notes and rules, a Free price, and no required payment method` | Review never showed the host's rules | `CreateGameReviewStep.jsx` |
| 4 | F14-3 | Review of a paid game shows the player price and up to two host payment methods | R4, R9 | `F14-3: review of a paid game shows the player price and up to two host payment methods` | Review showed only the first host payment method | `createGameFormatters.js` |
| 5 | F14-3 | Publishing a paid game without a complete host payment method returns to the notes step with an error | R4 | `F14-3: publishing a paid game without a complete host payment method returns to the notes step with an error` | Removed the incomplete payment method check | `createGameValidation.js` |
| 6 | F14-3 | A third host payment method cannot be added | R4 | `F14-3: a third host payment method cannot be added` | Allowed three host payment methods | `createGameData.js` |
| 7 | F14-4 | Review shows the verified first-game waiver, and success links to the new game | R9, R10, R13 | `F14-4: review shows the verified first-game waiver, and success links to the new game` | Review did not show the first-game waiver | `CreateGameReviewStep.jsx` |
| 8 | F14-4, Section 4.2 | Review shows the verified $4.99 fee, and Publish sends that amount | R10, R19, R20 | `F14-4: review shows the verified $4.99 fee, and Publish sends that amount` | Publish always sent a free fee | `createGamePayloads.js` |
| 9 | F14-5 | Values stay available while moving back through the steps | R5 | `F14-5: values stay available while moving back through the steps` | Going back cleared the venue name | `CreateGamePage.jsx` |
| 10 | F14-5 | Cancel after editing offers Keep editing or Discard; Discard returns to Browse Games without publishing | R6 | `F14-5: Cancel after editing offers Keep editing or Discard, and Discard returns to Browse Games without publishing` | Cancel left without asking | `CreateGamePage.jsx` |
| 11 | F14-5 | Cancel with nothing entered returns to Browse Games without asking | R6 | `F14-5: Cancel with nothing entered returns to Browse Games without asking` | Cancel always asked | `CreateGamePage.jsx` |
| 12 | F14-5 | The discard dialog takes focus, and Escape keeps editing | R6 | `F14-5: the discard dialog takes focus, and Escape keeps editing` | The dialog took no focus and ignored Escape | `CreateGameDiscardModal.jsx` |
| 13 | F14-6 | A signed-out visitor is sent to Sign In | R14 | `F14-6: a signed-out visitor is sent to Sign In` | The guard let signed-out visitors through | `RouteGuards.jsx` |
| 14 | F14-6 | An unverified host sees the verification path instead of the form | R7 | `F14-6: an unverified host sees the verification path instead of the form` | Unverified hosts were shown the form | `CreateGamePage.jsx` |
| 15 | F14-6, Section 4.1 | A host whose hosting is restricted sees why and is not offered the form | R15 | `F14-6: a host whose hosting is restricted sees why and is not offered the form` | Restricted hosts were shown the form | `CreateGameLayout.jsx` |
| 16 | F14-6, Section 4.1 | A suspended host is sent to Account Suspended | R15 | `F14-6: a suspended host is sent to Account Suspended` | The guard let suspended accounts through | `RouteGuards.jsx` |
| 17 | F14-7 | Missing game setup fields keep the host on the game step with an error | R2 | `F14-7: missing game setup fields keep the host on the game step with an error` | Removed the missing game fields check | `createGameValidation.js` |
| 18 | F14-7 | An end time at or before the start time keeps the host on the game step with an error | R17 | `F14-7: an end time at or before the start time keeps the host on the game step with an error` | Removed the end-after-start check | `createGameValidation.js` |
| 19 | F14-7 | Missing location fields keep the host on the location step with an error | R3 | `F14-7: missing location fields keep the host on the location step with an error` | Removed the missing location fields check | `createGameValidation.js` |
| 20 | F14-8 | A publication refused for an existing game on that date shows the existing-date message and keeps the form | R16 | `F14-8: a publication refused for an existing game on that date shows the message and keeps the form` | A refused publish showed a generic message instead of the server's | `useCreateGamePublish.js` |
| 21 | F14-9 | A fee needing authentication opens card authentication and shows the game link only after publication succeeds | R12, R13, R24 | `F14-9: a fee needing authentication opens card authentication and links to the game only after publication succeeds` | Skipped card authentication | `useCreateGamePublish.js` |
| 22 | F14-9 | A fee still pending when the page stops waiting shows that it is confirming, offers Check again, and claims no publication | R12, R24 | `F14-9: a fee still pending when the page stops waiting offers Check again and claims no publication` | The pending attempt was not kept for Check again | `useCreateGamePublish.js` |
| 23 | F14-10, Section 4.2 | With a fee due and no usable saved card, review explains that a card is needed, links to Payment Methods, and Publish is unavailable | R21 | `F14-10: with a fee due and no usable saved card, review explains a card is needed and Publish is unavailable` | Publish stayed available without a usable card | `CreateGameLayout.jsx` |
| 24 | F14-10, Section 4.2 | After a card is added, Check again shows the card that will be charged and makes Publish available | R21 | `F14-10: after a card is added, Check again shows the card that will be charged and makes Publish available` | Check again did not apply the new card list | `useCreateGameContext.js` |
| 25 | F14-10 | A failed card authentication shows the error and keeps the form for retry | R24 | `F14-10: a failed card authentication shows the error and keeps the form for retry` | A failed authentication was ignored | `useCreateGamePublish.js` |
| 26 | F14-10 | A failed publish request shows the error and keeps the form for retry without a false success | R24 | `F14-10: a failed publish request shows the error and keeps the form for retry without a false success` | A failed publish was shown as published | `useCreateGamePublish.js` |
| 27 | F14-11 | A failed load of the host's saved cards shows a load error and does not offer publication | R19, R21 | `F14-11: a failed load of the saved cards shows a load error and does not offer publication` | A failed card list was treated as no cards | `createGameApi.js` |
| 28 | F14-12 | A double click on Publish sends one request, and Publish stays unavailable while it is pending | R23 | `F14-12: a double click on Publish sends one request, and Publish stays unavailable while it is pending` | Publish stayed available while publishing | `CreateGameLayout.jsx` |
| 29 | F14-13, Section 4.1 | The date picker allows a date 21 days ahead in the game's calendar and not 22 | R17, R27 | `F14-13: the date picker allows a date 21 days ahead in the game calendar and not 22` | Set the date limit to 22 days | `createGameSchedule.js` |
| 30 | F14-14 | A failed fee check shows an error and Retry, keeps Publish unavailable, and a successful retry shows the verified fee | R11, R19 | `F14-14: a failed fee check shows an error and Retry, keeps Publish unavailable, and a retry shows the verified fee` | A failed fee check was shown as a free publication | `useCreateGameContext.js` |
| 31 | F14-15 | When the server reports a changed fee, review shows the corrected fee and nothing is published until the host publishes again | R20 | `F14-15: when the server reports a changed fee, review shows the corrected fee and nothing is published` | The fee was not reloaded after a changed-fee refusal | `useCreateGamePublish.js` |
| 32 | F14-16 | An unverified host can request another verification email that returns to Create Game | R7, R8 | `F14-16: an unverified host can request another verification email that returns to Create Game` | The verification link returned to Browse Games | `CreateGamePage.jsx` |
| 33 | F14-16 | A verified return restores the entered form without another sign-in | R8 | `F14-16: a verified return restores the entered form without another sign-in` | The return did not restore the saved form | `useCreateGameContext.js` |
| 34 | F14-18, Section 4.1 | On a device in another time zone, the typed date and times are published as the game's local date and times | R27 | `F14-18: on a device in another time zone, the typed date and times are published as the game local date and times` | Publish times were read in the device's time zone | `createGameSchedule.js` |
| 35 | F14-18, Section 4.1 | On a device whose calendar is already on the next day, the date picker's today follows the game's calendar | R27 | `F14-18: on a device whose calendar is already on the next day, the date picker's today follows the game calendar` | Today followed the device's calendar | `createGameSchedule.js` |

## 3. Work to do

None. All work is done.
