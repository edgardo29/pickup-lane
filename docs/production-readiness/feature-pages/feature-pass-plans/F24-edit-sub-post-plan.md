# F24 — Edit Sub Post Feature Pass Plan

**Page specification:** `docs/production-readiness/feature-pages/pages/player-facing/F24-edit-sub-post-spec.md`

**Endpoints:** `GET /need-a-sub/posts/{sub_post_id}`, `PATCH /need-a-sub/posts/{sub_post_id}`. The saved-content checks also render Post Detail and use `GET /need-a-sub/posts/{sub_post_id}/requests`, `GET /need-a-sub/my-requests`, and `GET /need-a-sub/posts/{sub_post_id}/chat`.

## 1. Page requirements

| # | Spec section | Requirement | In the code? | What's missing |
|---|---|---|---|---|
| R1 | 3.1, scenario 1 | Saved details in the five-step form | Yes | — |
| R2 | 3.1, 4.1, scenarios 1, 8 | Locked local game date | Yes | — |
| R3 | 3.1, scenario 15; F21 4.1 | Load, display, and save in the post’s time zone | Yes | — |
| R4 | 3.1, 4.3, scenario 14; F21 4.1 | Explain and enforce the 14-day calendar limit | Yes | — |
| R5 | 3.1, scenario 2 | Review and save eligible facts, then show updated detail and confirmation | Yes | — |
| R6 | 3.1 | Unchanged Cancel or header Back returns without saving | Yes | — |
| R7 | 3.1, scenario 4 | Keep or discard unsaved changes | Yes | — |
| R8 | 4.1, scenario 6 | Sign-in and owner-only editing | Yes | — |
| R9 | 4.1, scenario 7; F22 4.1 | Reject inaccessible, inactive, and started posts | Yes | — |
| R10 | 4.1, scenario 13; F40 4.10 | Suspended owners may edit an existing arrangement | Yes | — |
| R11 | 4.1; F22 4.1 | Verified email for saving | Yes | — |
| R12 | 4.2, scenario 9 | Preserve requested position and player group | Yes | — |
| R13 | 4.2, scenario 10 | Spots cannot fall below pending plus confirmed requests | Yes | — |
| R14 | 4.2–4.3, scenario 3; F21 4.2 | Eligible sub-need changes and creation limits | Yes | — |
| R15 | 4.2, scenario 2 | Notify active requesters when key facts change | Yes | — |
| R16 | 4.2, scenario 5 | Save optional notes without a key-fact notice | Yes | — |
| R17 | 4.3, scenario 11 | Recheck current restrictions and save the post and needs atomically | Yes | — |
| R18 | 4.3, scenario 12; frontend-standards.md 6, 9; backend-structure.md Error Responses | Safe validation and failure feedback without false success | Yes | — |
| R19 | 4.1, 4.3, scenarios 6, 11–12; frontend-standards.md 2, 4, 6, 8 | Only the current account and destination control the form and save feedback | Yes | — |
| R20 | 3.1, scenarios 4, 12; frontend-standards.md 7, 9 | Accessible loading, saving, and discard interaction | Yes | — |

## 2. Test scenarios

One row per specified case from Sections 3–5 of the page specification.

- **Test #**: the row's number in its table.
- **Scenario**: the page's Section 5 scenario, written as the tests tag it (`F24-1` is scenario 1); "Section 4.1" names a spec rule the result also comes from.
- **Expected result**: the spec's own words for the part this test proves.
- **Requirements**: the Section 1 requirements the test proves.
- **Failure check** and **File broken**: the temporary break that made the test fail, and the file it was made in.

### 2.1 Backend tests

| Test # | Scenario | Expected result | Requirements | Test | Failure check | File broken |
|---|---|---|---|---|---|---|
| 1 | F24-1, Section 3.1 | The owner can read the saved game, sub needs, location, and notes without changing the post or requests. | R1 | `test_owner_reads_saved_details_without_changes` | Read returns an incorrect saved venue | `need_a_sub_post_service.py` |
| 2 | F24-2, F24-13, Sections 3.1, 4.1, 4.3 | Eligible edits by an active or suspended owner save the revised post and sub needs together, preserve its date and existing requests, and schedule expiry for the saved start. | R2, R5, R10, R17 | `test_eligible_owner_saves_facts_and_expiry_atomically` | Update reports success without persisting edits | `need_a_sub_post_service.py` |
| 3 | F24-2, Section 4.2 | Changed key game facts generate an update notice for active requesters; finished requesters and the owner do not receive that requester notice. | R15 | `test_key_fact_edits_notify_only_active_requesters` | Key-fact edit omits requester notices | `need_a_sub_post_service.py` |
| 4 | F24-3, Section 4.2 | Adding or changing an unrequested need saves the revised requirements and total spots without changing other requests. | R14, R17 | `test_unrequested_need_changes_save_total_and_keep_requests` | Need changes report success without changing the saved requirements | `need_a_sub_post_service.py` |
| 5 | F24-5 | Changing only optional notes saves the revised notes. | R16 | `test_optional_notes_are_saved` | Update reports success without persisting edits | `need_a_sub_post_service.py` |
| 6 | F24-5 | No key-fact update notice is generated solely by a notes change. | R16 | `test_notes_alone_send_no_key_fact_notice` | Notes-only edit incorrectly sends a key-fact notice | `need_a_sub_post_service.py` |
| 7 | F24-6, Section 4.1 | A signed-out save is rejected with 401 and leaves the prior post and requests unchanged. | R8, R17 | `test_signed_out_edit_is_refused` | Signed-out request is allowed using the post owner | `need_a_sub_post_service.py`, `sub_post_routes.py` |
| 8 | F24-6, Section 4.1 | A non-owner save is rejected with 403 and leaves the prior post and requests unchanged, including when the non-owner is an administrator. | R8, R17 | `test_non_owner_edit_is_refused` | Non-owner edit bypasses the owner check | `need_a_sub_post_service.py` |
| 9 | F24-6 | A save for a missing post returns 404 without creating or changing a post. | R8, R18 | `test_missing_post_edit_is_not_found` | Missing target incorrectly updates an existing post | `need_a_sub_post_service.py` |
| 10 | F24-7, Section 4.1 | Cancelled, completed, expired, and removed posts cannot be edited; the prior post, requests, notices, and expiry work remain unchanged. | R9, R17 | `test_inactive_post_cannot_be_edited` | Inactive posts are changed back to active and edited | `need_a_sub_post_service.py` |
| 11 | F24-7, Section 4.1; F22 4.1 | An edit at or after game start is rejected without changing the post or requests. | R9, R17 | `test_started_post_cannot_be_edited` | Started edit bypasses both start guards | `need_a_sub_post_service.py` |
| 12 | F24-6, F24-7, Section 4.1; F22 4.1 | A staff-hidden post is inaccessible to an owner edit request and no post, request, or notice changes. | R9, R17 | `test_hidden_post_cannot_be_edited` | Hidden post bypasses the visibility check and is edited | `need_a_sub_post_service.py` |
| 13 | F24-8, Section 4.1 | Changing the date, including by moving the start or time zone across the original local-day boundary, is rejected and the prior post remains in effect. | R2, R17 | `test_edit_cannot_change_local_date` | Date changes bypass the lock with a valid end after the moved start | `need_a_sub_post_service.py` |
| 14 | F24-12, Section 4.1; F22 4.1 | An unverified owner’s edit is rejected with 403 without changing the post or requests. | R11, R17 | `test_unverified_owner_cannot_save` | Unverified email is accepted by the shared email gate | `auth_service.py` |
| 15 | F24-9, Section 4.2 | Removing a need with pending, confirmed, or waitlisted requests, or changing its position or player group, is rejected with the requirement and requests intact. | R12, R17 | `test_requested_need_cannot_be_removed_or_repurposed` | Current requests are deleted so unsafe need changes are accepted | `need_a_sub_post_service.py` |
| 16 | F24-10, Section 4.2 | Reducing spots below pending plus confirmed requests is rejected with existing requests and spots intact. | R13, R17 | `test_spots_cannot_fall_below_pending_and_confirmed` | Current requests are deleted so unsafe need changes are accepted | `need_a_sub_post_service.py` |
| 17 | F24-10, Section 4.2 | Keeping spots at exactly pending plus confirmed requests is permitted and preserves those requests. | R13, R17 | `test_exact_pending_and_confirmed_minimum_is_saved` | Update reports success without persisting edits | `need_a_sub_post_service.py` |
| 18 | F24-11, Section 4.3 | When request state changes after the form loads, a now-unsafe edit is rejected against current restrictions without losing those requests. | R12, R13, R17 | `test_stale_edit_rechecks_current_requests` | Current requests are deleted so unsafe need changes are accepted | `need_a_sub_post_service.py` |
| 19 | F24-12, Section 4.3; F21 4.1 | Invalid future-start, end-order, game-choice, or time-zone input is rejected without changing the post. | R17, R18 | `test_invalid_game_input_is_refused` | Invalid request input is silently replaced with valid values and accepted | `sub_post_schema.py` |
| 20 | F24-12, Section 4.3; F21 3.1, 4.3 | Invalid required location, optional price, or notes input is rejected without changing the post. | R17, R18 | `test_invalid_location_price_or_notes_is_refused` | Invalid request input is silently replaced with valid values and accepted | `sub_post_schema.py` |
| 21 | F24-3, F24-12, Section 4.3; F21 4.2 | Too many spots or rows, duplicate position/group pairs, incompatible groups, or Any mixed with Men/Women for one position are rejected without changing the post or requests. | R14, R17 | `test_invalid_needs_are_refused` | Invalid request input is silently replaced with valid values and accepted | `sub_post_schema.py` |
| 22 | F24-14, Section 4.3; F21 4.1 | A bypassed edit beyond the 14-day local-calendar limit is rejected without changing the post. | R4, R17 | `test_bypassed_schedule_limit_is_refused` | Scheduling beyond the last local calendar day is accepted | `need_a_sub_post_service.py` |
| 23 | F24-14, Section 4.3; F21 4.1 | A valid edit starting on the 14th local-calendar day is accepted, including a late start on that day. | R4, R5 | `test_last_local_calendar_day_is_permitted` | Update reports success without persisting edits | `need_a_sub_post_service.py` |
| 24 | F24-12, Section 4.3; backend-structure.md Error Responses | An owner/date conflict discovered during save returns the existing safe conflict message and leaves the earlier post, requests, notices, and expiry work in effect. | R17, R18 | `test_date_conflict_returns_safe_feedback_and_no_changes` | Conflict feedback exposes the raw database exception instead of the safe message | `need_a_sub_post_service.py` |
| 25 | F24-12, Section 4.3; backend-standards.md 4 | A failed save after post or need changes rolls back those changes and their notices and expiry work together. | R17, R18 | `test_failure_rolls_back_post_needs_notices_and_jobs` | Changes commit before expiry scheduling fails, so rollback is incomplete | `need_a_sub_post_service.py` |
| 26 | F24-15, Section 3.1 | Saving unchanged local date and times preserves their instants and the post’s time zone. | R2, R3 | `test_unchanged_schedule_keeps_instants_and_zone` | Unchanged save shifts both persisted and returned start/end times | `need_a_sub_post_service.py` |
| 27 | F24-3, Section 4.2 | Needs with only finished requests can be removed or repurposed while those requests and their original position and player group remain intact. | R14, R17 | `test_finished_requests_do_not_block_need_changes` | Failed before the change: finished requests made need edits return 500 | — |
| 28 | F24-3, Section 4.2; F22 4.2 | A removed need cannot receive a new request; the prior post and requests remain unchanged. | R14, R17 | `test_removed_need_cannot_receive_new_requests` | A new request to a retired need is accepted | `need_a_sub_request_service.py` |
| 29 | F24-3, Section 4.2; F20 3.1; F22 3.1; F35 3.1 | Removed needs no longer appear as current openings or keep a fully staffed post unfilled. | R14 | `test_removed_need_is_excluded_from_current_availability` | Retired needs are included in current needs and fullness | `need_a_sub_post_service.py`, `need_a_sub_lifecycle_service.py`, `admin_need_a_sub_service.py` |
| 30 | F24-3; F19-1, Sections 3.1–3.2, 4.1–4.2 | Owned and confirmed My Games cards show the current needs and counts after an eligible edit, in Upcoming and History. | R14 | `test_my_games_cards_use_current_needs_after_an_edit` | My Games cards include retired needs and their obsolete counts | `need_a_sub_post_service.py` |

### 2.2 Frontend tests

| Test # | Scenario | Expected result | Requirements | Test | Failure check | File broken |
|---|---|---|---|---|---|---|
| 1 | F24-1, Section 3.1 | The five-step form shows saved game choices, sub needs, location, and notes for the owner, including a suspended owner’s existing post; local dates and times are covered separately below. | R1, R10 | `F24-1, F24-13: the %s owner sees saved details in all five steps` | Saved format hydrates as a different game format | `needASubPayloads.js` |
| 2 | F24-1, F24-8, Section 4.1 | The game date remains locked. | R2 | `F24-1, F24-8: the saved game date is locked` | Saved date control is unlocked | `NeedASubGameDetailsSection.jsx` |
| 3 | F24-2, Section 3.1 | Review shows the revised eligible game facts before saving. | R5 | `F24-2: Review shows revised eligible game facts` | Review displays the original format instead of the entered format | `NeedASubCreateReview.jsx` |
| 4 | F24-2, Section 3.1 | Successful saving returns to Post Detail showing the revised content. | R5 | `F24-2: successful saving returns to real Post Detail with revised content` | Saving submits the original venue instead of the revised venue | `needASubPayloads.js` |
| 5 | F24-2, Section 3.1 | Successful saving shows the Post updated confirmation notice on Post Detail. | R5 | `F24-2: successful saving shows the confirmation on real Post Detail` | Successful navigation omits the update confirmation | `NeedASubEditPage.jsx` |
| 6 | F24-3, Section 4.2 | Adding or changing an unrequested need shows and submits the revised requirements and total spots. | R14 | `F24-3: %s an unrequested need shows and submits its new total` | Changed needs submit an incorrect total | `needASubPayloads.js` |
| 7 | Section 3.1 | Cancel or header Back returns to Post Detail without saving when unchanged. | R6 | `F24-4: unchanged %s returns to detail without saving` | Unchanged exit navigates away from Post Detail | `NeedASubEditPage.jsx` |
| 8 | F24-4, Section 3.1 | Leaving with unsaved changes offers a keep-editing or discard choice. | R7 | `F24-4: changed %s offers keep or discard` | Dirty exit skips the discard choice | `NeedASubEditPage.jsx` |
| 9 | F24-4 | Keeping the changes preserves the entered form. | R7 | `F24-4: keep editing through %s preserves entered values` | Keeping changes resets the entered venue | `NeedASubEditPage.jsx` |
| 10 | F24-4 | Discarding returns to Post Detail without saving. | R7 | `F24-4: discard returns to detail without saving` | Discard incorrectly saves before leaving | `NeedASubEditPage.jsx` |
| 11 | F24-5 | Saving only optional notes shows the revised notes on Post Detail. | R16 | `F24-5: notes-only saving shows revised notes on real Post Detail` | Notes save submits the previous notes | `needASubPayloads.js` |
| 12 | F24-6, Section 4.1 | A signed-out visitor reaches Sign In before an edit form or private saved details appear. | R8, R19 | `F24-6: signed-out visitors reach Sign In without private details` | Signed-out edit bypasses the route guard | `AppRoutes.jsx` |
| 13 | F24-6, Section 4.1 | A non-owner sees ownership feedback without an editable form or a save request. | R8 | `F24-6: a non-owner gets ownership feedback without a form` | Non-owner is allowed to see the edit form | `NeedASubEditPage.jsx` |
| 14 | F24-6 | A missing or inaccessible post shows not-found/unavailable feedback without an editable form. | R9, R18 | `F24-6: missing or inaccessible posts have no edit form` | Not-found load is incorrectly treated as a service error | `NeedASubEditPage.jsx` |
| 15 | F24-7, Section 4.1 | Cancelled, completed, expired, removed, or already-started posts show an unavailable edit form and no save control. | R9 | `F24-7: %s posts have no edit form or save` | Not-found load is incorrectly treated as a service error; Inactive and started posts are rendered as editable | `NeedASubEditPage.jsx` |
| 16 | F24-9, Section 4.2 | A need with pending, confirmed, or waitlisted requests cannot be removed or repurposed through the form. | R12 | `F24-9: %s needs cannot be removed or repurposed` | Requested needs can be changed and spots below held requests can be selected | `needASubSelectors.js` |
| 17 | F24-10, Section 4.2 | Spots cannot be selected below pending plus confirmed requests. | R13 | `F24-10: spots cannot be selected below pending plus confirmed` | Requested needs can be changed and spots below held requests can be selected | `needASubSelectors.js` |
| 18 | F24-11 | A rejected stale edit reports the backend restriction, retains the entered changes, and does not claim success. | R17, R18 | `F24-11: stale restrictions retain changes and show no success` | Save errors lose the specific backend feedback | `useNeedASubEditForm.js` |
| 19 | F24-12, Section 4.3; F21 3.1, 4.1–4.2 | Invalid content identifies the affected step before save and sends no update request. | R14, R18 | `F24-12: invalid %s identifies the affected step without submitting` | Invalid fields bypass step and final validation | `needASubValidation.js` |
| 20 | F24-12 | A failed save shows an error, keeps the entered form, and does not navigate to a successful update. | R18 | `F24-12: save failure %s keeps entered values and claims no success` | Save errors lose the specific backend feedback | `useNeedASubEditForm.js` |
| 21 | F24-12 | A failed load shows the relevant error without an invented post or an editable form. | R18, R19 | `F24-12: a failed initial load announces its error without a form` | Failed load is not announced as an alert | `NeedASubEditPage.jsx` |
| 22 | F24-12, Section 4.1 | A verified-email rejection is shown without claiming a successful update or discarding the form. | R11, R18 | `F24-12: unverified-email rejection preserves the form without success` | Save errors lose the specific backend feedback | `useNeedASubEditForm.js` |
| 23 | F24-14, Section 3.1 | The form explains the 14-day scheduling limit. | R4 | `F24-14: the form explains the 14-day limit` | Schedule hint states the wrong limit | `NeedASubGameDetailsSection.jsx` |
| 24 | F24-14, Section 4.3 | A locked date or proposed start beyond the 14-day limit is blocked before submission. | R4 | `F24-14: a locked date beyond the limit cannot proceed or save` | Out-of-range date bypasses the limit | `needASubValidation.js` |
| 25 | F24-14, Section 4.3; F21 4.1 | A valid edited start on the 14th local-calendar day can reach Review and be submitted. | R4, R5 | `F24-14: a valid last-day start in %s can be reviewed and saved` | Valid last local day is incorrectly excluded | `needASubData.js` |
| 26 | F24-15, Section 3.1 | On a device in another time zone, the form shows the post’s local date. | R2, R3 | `F24-15: the local date loads in the saved %s zone on a Tokyo device` | Hydration shifts the saved local date by one day | `needASubPayloads.js` |
| 27 | F24-15, Section 3.1 | On a device in another time zone, the form shows the post’s local start and end times, including early, overnight, and off-increment saved times. | R3 | `F24-15: the local times load in the saved %s zone on a Tokyo device (%s to %s)` | Hydration uses Tokyo times instead of the saved zone | `needASubPayloads.js` |
| 28 | F24-15, Section 3.1 | An unchanged save keeps the post’s date, exact time instants, and time zone on a device using another time zone, including seconds, an overnight end, and a repeated daylight-saving time. | R3 | `F24-15: unchanged saving preserves instants and the saved %s zone for %s on a Tokyo device` | Unchanged submission moves the saved start forward one minute | `needASubPayloads.js` |
| 29 | F24-12; frontend-standards.md 6, 9 | Loading is announced and no edit form appears before the saved post is known. | R18, R20 | `F24-12: pending load is announced before the form appears` | Pending load lacks the loading announcement | `NeedASubSkeleton.jsx` |
| 30 | F24-12; frontend-standards.md 7 | While saving, the pending state is shown and repeated clicks cannot send another save. | R20 | `F24-12: pending saving prevents repeated saves` | Save button and submission guard allow duplicate attempts | `NeedASubCreateFlow.jsx`, `useNeedASubEditForm.js` |
| 31 | F24-6, F24-12; frontend-standards.md 2, 4, 6, 8 | Changing the post or account removes the previous form and private content, including when the new load fails. | R8, R19 | `F24-6, F24-12: changing %s clears the previous form even if the next load fails` | Previous form survives destination and account changes, including sign-out | `AppRoutes.jsx`, `NeedASubEditPage.jsx` |
| 32 | F24-12; frontend-standards.md 4, 6 | An obsolete load result or failure cannot replace the current destination’s result. | R18, R19 | `F24-12: obsolete load %s cannot replace the current missing destination` | Obsolete requests can replace the current load result | `NeedASubEditPage.jsx` |
| 33 | F24-12; frontend-standards.md 4, 6 | A save that finishes after leaving the post or changing account cannot navigate or show success for the previous destination. | R19 | `F24-12: late saving cannot navigate after changing %s` | An obsolete save can navigate after leaving the form | `useNeedASubEditForm.js` |
| 34 | F24-4; frontend-standards.md 9 | The discard dialog receives and contains keyboard focus and restores focus when dismissed. | R7, R20 | `F24-4: discard keyboard focus enters, stays inside, and returns` | Discard dialog has no focus entry or containment | `NeedASubEditDiscardModal.jsx` |
| 35 | F24-2, F24-15, Section 3.1 | Changing a start or end time saves that chosen time while preserving the other instant and the post’s time zone. | R3, R5 | `F24-2, F24-15: changing %s saves the selected time and preserves the other instant` | Changed time is ignored and the original instant is submitted | `needASubPayloads.js` |

## 3. Work to do

None. All work is done.
