# F21 — Create Sub Post Feature Pass Plan

**Page specification:** `docs/production-readiness/feature-pages/pages/player-facing/F21-create-sub-post-spec.md`  
**Endpoints:** `GET /need-a-sub/posts/cards` (the first step's date check, My Posts for the chosen date), `POST /need-a-sub/posts`; email verification uses the shared [Email Verification](../pages/player-facing/F11-email-verification-spec.md) flow. Edit Sub Post's time-zone check also uses `GET /need-a-sub/posts/{sub_post_id}` and `PATCH /need-a-sub/posts/{sub_post_id}`.

## 1. Page requirements

| # | Spec section | Requirement | In the code? | What's missing |
|---|---|---|---|---|
| R1 | 3.1 | Five-step form (Game, Subs, Location, Notes, Review) with a preview, on the Need a Sub URL | Yes | — |
| R2 | 3.1 | Game details: date, start and end time, format, skill level, player group, indoor or outdoor | Yes | — |
| R3 | 3.1, 4.1 | The start is in the future and no more than 14 days ahead in the post's local calendar; the date control and form validation explain and enforce the limit, and the backend rejects a bypassed limit | Yes | — |
| R4 | 3.1 | One or more field-player or goalkeeper needs, each with a compatible player group and a spot count; the form shows the total subs needed | Yes | — |
| R5 | 3.1 | Location requires venue name, street, city, state, and ZIP; neighborhood, price due at the venue, and notes are optional | Yes | — |
| R6 | 3.2 | Back moves through the steps, and Review shows the full post before publishing | Yes | — |
| R7 | 3.2 | The first step checks whether the host already has an active post on that date | Yes | — |
| R8 | 3.2 | A successful publication opens Sub Post Published | Yes | — |
| R9 | 3.2 | Cancel returns to browse; changed entries ask to keep editing or discard | Yes | — |
| R10 | 4.1 | Creating a post requires a signed-in, active account with a verified email | Yes | — |
| R11 | 4.1 | An unverified owner sees the requirement and Verify Email action; verification preserves entered information and unlocks both creation flows | Yes | — |
| R12 | 4.1 | Suspension blocks new posts without cancelling existing ones; a suspended owner sees why instead of the form | Yes | — |
| R13 | 4.1 | Posts publish directly; no drafts are saved | Yes | — |
| R14 | 4.1 | One active post per owner per local game date | Yes | — |
| R15 | 4.1 | The end is later than the start; formats run from 3v3 through 11v11 | Yes | — |
| R16 | 4.1 | The form reads, shows, and sends the date and times in the post's time zone (America/Chicago at launch); today and the 14-day limit follow that calendar | Yes | — |
| R17 | 4.1 | A request with an unknown time zone is refused | Yes | — |
| R18 | 4.2 | At most 11 subs across six rows; unique position and group pairs; no Any row with Men or Women rows for one position; every row fits the game's player group; the total equals the sum of the rows | Yes | — |
| R19 | 4.3 | A stated price is due at the venue; Need a Sub does not collect it | Yes | — |
| R20 | 4.3 | Exact street and owner-only information are withheld from public browse cards | Yes | — |
| R21 | 4.3 | Publication creates the post and its sub needs together | Yes | — |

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
| 1 | F21-3, Section 4.3 | Publishing a complete post creates one active post with its game, venue, and requested sub needs | R2, R4, R5, R13, R21 | `test_publishing_a_complete_post_creates_one_active_post_with_its_sub_needs` | Publishing saved only the first sub need | `need_a_sub_post_service.py` |
| 2 | F21-3, Section 4.3 | Optional neighborhood, venue price, and notes are saved when given and left empty when not; no payment is collected | R5, R19 | `test_optional_neighborhood_price_and_notes_are_saved_when_given_and_empty_when_not` | Publishing dropped the venue price | `need_a_sub_post_service.py` |
| 3 | F21-3, Section 4.3 | The new post's public card shows no street address or notes | R20 | `test_the_new_posts_public_card_shows_no_street_address_or_notes` | The public card included the street and notes | `sub_post_schema.py`, `need_a_sub_post_service.py` |
| 4 | F21-5 | A signed-out visitor cannot publish, and no post is created | R10 | `test_a_signed_out_visitor_cannot_publish` | The publish route let signed-out requests in and reported success | `sub_post_routes.py` |
| 5 | F21-5 | An owner whose email is not verified cannot publish, and no post is created | R10, R11 | `test_an_owner_whose_email_is_not_verified_cannot_publish` | The verified-email check accepted unverified emails | `auth_service.py` |
| 6 | F21-11, Section 4.1 | A suspended owner with an active post cannot create another; the existing post and its requests are unchanged | R12 | `test_a_suspended_owner_cannot_create_another_post_and_the_existing_one_is_unchanged` | The publish route accepted suspended accounts | `sub_post_routes.py` |
| 7 | F21-6, Section 4.1 | A start in the past or at the current moment is refused and no post is created | R3 | `test_a_start_in_the_past_or_now_is_not_published` | Removed the "start must be in the future" check | `need_a_sub_post_service.py` |
| 8 | F21-14, Section 4.1 | A start at 11:59 PM on the 14th day ahead in the local calendar publishes | R3, R16 | `test_a_start_at_the_end_of_the_14th_local_day_ahead_publishes` | Counted the limit as 14 × 24 hours from now | `need_a_sub_post_service.py` |
| 9 | F21-14, Section 4.1 | A start at 12:00 AM on the 15th day ahead in the local calendar is refused | R3, R16 | `test_a_start_at_the_beginning_of_the_15th_local_day_ahead_is_refused` | Set the scheduling limit to 15 days | `need_a_sub_rules.py` |
| 10 | F21-6, Section 4.1 | An end at or before the start is refused and no post is created | R15 | `test_an_end_at_or_before_the_start_is_not_published` | Removed the "end after start" check and moved the stored end past the start | `need_a_sub_post_service.py` |
| 11 | F21-6 | A blank or spaces-only venue name, street, city, state, or ZIP is refused and no post is created | R5 | `test_a_blank_required_location_field_is_not_published` | Required location fields accepted blank text | `sub_post_schema.py`, `need_a_sub_post_service.py` |
| 12 | F21-6, Section 4.1 | An unsupported format, skill level, player group, or indoor or outdoor value is refused | R2, R15 | `test_an_unsupported_game_choice_is_not_published` | Unknown game choices were accepted and stored as a default | `sub_post_schema.py`, `need_a_sub_post_service.py` |
| 13 | F21-7, Section 4.2 | More than 11 subs in total are refused | R18 | `test_more_than_11_subs_in_total_are_not_published` | Allowed up to 99 subs | `sub_post_schema.py`, `need_a_sub_post_service.py` |
| 14 | F21-7, Section 4.2 | More than six requirement rows are refused | R18 | `test_more_than_six_requirement_rows_are_not_published` | Allowed any number of rows and stored each distinct row once | `sub_post_schema.py`, `need_a_sub_post_service.py` |
| 15 | F21-7, Section 4.2 | A repeated position and player group pair is refused | R18 | `test_a_repeated_position_and_player_group_is_not_published` | Repeated rows were merged instead of refused | `need_a_sub_post_service.py` |
| 16 | F21-7, Section 4.2 | An Any row combined with a Men or Women row for the same position is refused | R18 | `test_an_any_row_with_a_men_or_women_row_for_one_position_is_not_published` | Removed the Any-with-Men-or-Women check | `need_a_sub_post_service.py` |
| 17 | F21-7, Section 4.2 | A total that differs from the sum of the rows is refused | R18 | `test_a_total_that_differs_from_the_rows_is_not_published` | Removed the check that the rows add up to the total | `need_a_sub_post_service.py` |
| 18 | F21-8, Section 4.2 | A sub group that does not fit the game's player group is refused and no post is created | R18 | `test_a_sub_group_that_does_not_fit_the_games_player_group_is_not_published` | Removed the game player group check for sub needs | `need_a_sub_post_service.py` |
| 19 | F21-9, Section 4.1 | A second active post on the same local date is refused with the existing-date message, and the first post is unchanged | R14 | `test_a_second_post_on_the_same_local_date_is_refused_and_the_first_is_unchanged` | The date check cancelled the earlier post instead of refusing the new one | `need_a_sub_post_service.py` |
| 20 | F21-9, Section 4.1 | Two posts for the same date saved at the same moment leave one post, and the other gets the existing-date message | R14 | `test_two_posts_for_the_same_date_saved_at_once_leave_one_post` | The database's refusal returned its own error text | `need_a_sub_post_service.py` |
| 21 | F21-9, Section 3.2 | The first step's date check finds the owner's active post on that date and none on another date | R7 | `test_the_date_check_finds_the_owners_active_post_on_that_date_only` | My Posts ignored the chosen date | `need_a_sub_post_service.py` |
| 22 | F21-13, Section 4.1 | A post starting late in the evening in Chicago is filed under its Chicago date, not the next UTC date | R16 | `test_a_late_evening_chicago_start_is_filed_under_its_chicago_date` | Filed posts under their UTC date | `need_a_sub_rules.py` |
| 23 | F21-6, Section 4.1 | A request with an unknown time zone is refused and no post is created | R17 | `test_a_request_with_an_unknown_time_zone_is_not_published` | Accepted any time zone name and filed an unknown one under UTC | `sub_post_schema.py`, `need_a_sub_rules.py` |
| 24 | F21-9, Section 4.1 | A cancelled, completed, expired, or removed post on the same local date does not block a new post | R14 | `test_a_post_that_is_no_longer_active_leaves_its_date_free` | The date check counted posts of every status | `need_a_sub_post_service.py` |
| 25 | F21-5, Section 4.1 | An owner whose account is pending deletion cannot publish, and no post is created | R10 | `test_an_owner_whose_account_is_pending_deletion_cannot_publish` | Sign-in found accounts pending deletion and the active-account check let them through | `auth_service.py` |

### 2.2 Frontend tests

| Test # | Scenario | Expected result | Requirements | Test | Failure check | File broken |
|---|---|---|---|---|---|---|
| 1 | F21-1 | Create Post opens the five-step form and preview at the same URL | R1 | `F21-1: Create Post opens the five-step form and preview at the same URL` | The preview was not shown | `NeedASubCreateFlow.jsx` |
| 2 | F21-2 | Review shows the game, venue, each position and group with its count, the total subs, and the venue price and notes | R2, R4, R5, R6, R19 | `F21-2: review shows the game, venue, each need with its count, the total, and the venue price and notes` | Review never showed the notes | `NeedASubCreateReview.jsx` |
| 3 | F21-2, Section 3.1 | The Subs step shows the total subs needed as rows change | R4 | `F21-2: the Subs step shows the total subs needed as rows change` | The total counted rows instead of spots | `useNeedASubCreateForm.js` |
| 4 | F21-2, Section 3.2 | Back moves through the steps and keeps the entered values | R6 | `F21-2: Back moves through the steps and keeps the entered values` | Going back cleared the venue name | `NeedASubCreateFlow.jsx` |
| 5 | F21-3 | Publishing sends the post with its sub needs and opens its success page | R8, R13 | `F21-3: publishing sends the post with its sub needs and opens its success page` | Publishing returned to browse instead of the success page | `useNeedASubCreateForm.js` |
| 6 | F21-3 | A double click on Publish sends one request | R13 | `F21-3: a double click on Publish sends one request` | Publish stayed available while publishing | `NeedASubCreateFlow.jsx` |
| 7 | F21-4 | Cancel with nothing changed returns to browse without asking | R9 | `F21-4: Cancel with nothing changed returns to browse without asking` | Cancel always asked | `NeedASubPage.jsx` |
| 8 | F21-4 | Cancel after changes offers Keep editing or Discard; Discard returns to browse and creates no post | R9, R13 | `F21-4: Cancel after changes offers Keep editing or Discard, and Discard returns to browse without a post` | Cancel left without asking | `NeedASubPage.jsx` |
| 9 | F21-4 | The discard dialog takes focus, Escape keeps editing, and focus returns to Cancel | R9 | `F21-4: the discard dialog takes focus, Escape keeps editing, and focus returns to Cancel` | The dialog took no focus and ignored Escape | `NeedASubCreateDiscardModal.jsx` |
| 10 | F21-5 | A signed-out visitor is asked to sign in, and Sign In returns to the create panel | R10 | `F21-5: a signed-out visitor is asked to sign in, and Sign In returns to the create panel` | Sign In returned to browse | `NeedASubPage.jsx` |
| 11 | F21-5 | An unverified owner sees the verification requirement and Verify Email action instead of the form | R11 | `F21-5: an unverified owner sees the verification requirement and Verify Email action instead of the form` | Unverified owners were shown the form | `NeedASubPage.jsx` |
| 12 | F21-12 | After verifying, the entered post details are restored and the post publishes without another verification | R11 | `F21-12: after verifying, the entered post details are restored and the post publishes without another verification` | The return did not restore the saved form | `useNeedASubCreateForm.js` |
| 13 | F21-11, Section 4.1 | A suspended owner sees why they cannot post instead of the form | R12 | `F21-11: a suspended owner sees why they cannot post instead of the form` | Suspended owners were shown the form | `NeedASubPage.jsx` |
| 14 | F21-6 | A start in the past keeps the owner on the Game step with an error | R3 | `F21-6: a start in the past keeps the owner on the Game step with an error` | Removed the future-start check | `needASubValidation.js` |
| 15 | F21-6, Section 3.1 | The date control explains the 14-day limit and allows the 14th day but not the 15th; a later date keeps the owner on the Game step with an error | R3 | `F21-6: the date control explains the 14-day limit and allows the 14th day but not the 15th` | Removed the 14-day check | `needASubValidation.js` |
| 16 | F21-6 | An end at or before the start keeps the owner on the Game step with an error | R15 | `F21-6: an end at or before the start keeps the owner on the Game step with an error` | Removed the end-after-start check | `needASubValidation.js` |
| 17 | F21-6 | Missing location fields keep the owner on the Location step with an error | R5 | `F21-6: missing location fields keep the owner on the Location step with an error` | Removed the missing location fields check | `needASubValidation.js` |
| 18 | F21-7, Section 4.2 | No further row can be added once the rows ask for 11 subs or no position and group pair is left (the form cannot reach six valid rows; backend row 14 proves the six-row limit) | R18 | `F21-7: no further row can be added at 11 subs or when no position and group pair is left` | Add Sub ignored the sub and row limits | `NeedASubRequirementsSection.jsx` |
| 19 | F21-7, Section 4.2 | Any cannot be chosen for a position that already has a Men or Women row | R18 | `F21-7: Any cannot be chosen for a position that already has a Men row` | Any was allowed beside a Men row | `needASubData.js` |
| 20 | F21-8, Section 4.2 | A sub group that does not fit the game's player group cannot be chosen | R18 | `F21-8: a sub group that does not fit the game player group cannot be chosen` | A men's game offered every sub group | `needASubData.js` |
| 21 | F21-9 | The date check finds an existing post on that date and keeps the owner on the Game step with the message | R7, R14 | `F21-9: the date check finds an existing post on that date and keeps the owner on the Game step` | The date check ignored an existing post | `useNeedASubCreateForm.js` |
| 22 | F21-9 | A publication refused for the same date shows the message and keeps the form | R14 | `F21-9: a publication refused for the same date shows the message and keeps the form` | A refused publish showed a generic message instead of the server's | `useNeedASubCreateForm.js` |
| 23 | F21-10 | A failed date check shows a clear error, keeps the values, and stays on the Game step | R7 | `F21-10: a failed date check shows a clear error, keeps the values, and stays on the Game step` | A failed date check was treated as no post on that date | `useNeedASubCreateForm.js` |
| 24 | F21-10 | A failed publication shows the error, keeps the values, and claims no publication | R8 | `F21-10: a failed publication shows the error, keeps the values, and claims no publication` | A failed publish was shown as published | `useNeedASubCreateForm.js` |
| 25 | F21-13, Section 4.1 | On a device in another time zone, the typed date and times are published as the market's local date and times | R16 | `F21-13: on a device in another time zone, the typed date and times are published as the market local date and times` | Publish times were read in the device's time zone | `needASubPayloads.js` |
| 26 | F21-13, Section 4.1 | On a device whose calendar is already on the next day, the date control's today and 14-day limit follow the market calendar | R3, R16 | `F21-13: on a device whose calendar is already on the next day, the date control's today and limit follow the market calendar` | Today followed the device's calendar | `needASubData.js` |
| 27 | F24-15 | On a device in another time zone, Edit Sub Post shows the post's local date and times, and an unchanged save keeps them | R16 | `F24-15: the local date loads in the saved %s zone on a Tokyo device`; `F24-15: the local times load in the saved %s zone on a Tokyo device (%s to %s)`; `F24-15: unchanged saving preserves instants and the saved %s zone for %s on a Tokyo device` | Saved times loaded in the device's time zone | `needASubPayloads.js` |

## 3. Work to do

None. All work is done.
