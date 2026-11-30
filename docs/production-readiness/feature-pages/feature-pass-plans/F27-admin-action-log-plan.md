# F27 — Admin Action Log Feature Pass Plan

**Page specification:** `docs/production-readiness/feature-pages/pages/admin/F27-admin-action-log-spec.md`  
**Endpoints:** `GET /admin/actions/log`, `GET /admin/actions/{admin_action_id}`, `GET /admin/actions/admins` (new, Section 3 item 5); also `POST /admin/actions`, `POST /admin/actions/{admin_action_id}/notes` (retired, Section 4.5)

## 1. Page requirements

| # | Spec section | Requirement | In the code? | What's missing |
|---|---|---|---|---|
| R1 | 3.1 | The page opens with the most recent recorded actions, newest first, with no row selected | Yes | — |
| R2 | 3.1 | Actions load in batches of 50; **Load More** adds the next batch in order | Yes | — |
| R3 | 3.1 | Each row shows the readable action, the admin, the main affected record, a reason preview when one was given, and the time | Yes | — |
| R4 | 3.2 | Admin filter: three or more characters search current and former administrators with recorded actions by name or email; one can be chosen | Yes | — |
| R5 | 3.2 | Former administrators are clearly identified in the filter | Yes | — |
| R6 | 3.2 | Clearing the chosen admin removes the filter | Yes | — |
| R7 | 3.2 | Action type filter: one readable action name, or **All actions** | Yes | — |
| R8 | 3.2 | Changing a filter reloads the list from the beginning | Yes | — |
| R9 | 3.3 | Selecting a row opens a read-only detail window with action name, admin, admin email when available, time, reason when present, and the affected record's type and name | Yes | — |
| R10 | 3.3 | **Open admin page** goes to the affected record's admin page when it has one | Yes | — |
| R11 | 3.3 | Closing the window returns to the same place in the list | Yes | — |
| R12 | 4.1 | Only successful recorded actions appear, including an action still waiting for Stripe to finish; rejected or failed attempts do not | Yes | — |
| R13 | 4.1 | The log includes changes such as cancellations, refunds, suspensions, administrator access changes, deletion-failure resolutions, notice publication, and recorded sensitive views | Partly | Administrator access grants and revocations and deletion-failure resolutions do not exist yet (owned by User Detail, see Blocked) |
| R14 | 4.2 | A sensitive view recorded by another admin page appears in the log for that admin and record | Yes | — |
| R15 | 4.3 | Rows, detail, and filters show readable names, not raw identifiers, technical keys, or raw data | Yes | — |
| R16 | 4.3 | A former administrator (administrator access removed) stays identifiable in the filter and history without regaining administrative access; a deleted administrator's actions remain under "Deleted User" and the account is not found in the filter | Yes | — |
| R17 | 4.3 | When the affected record no longer exists, the row and detail still appear with a fallback label of the record type and its identifier | Yes | — |
| R18 | 4.4 | No date filter, page-size choice, or total count | Yes | — |
| R19 | 4.5 | Entries cannot be edited, deleted, or added from this page | Yes | — |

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
| 1 | F27-1 | Recent admin actions load newest first | R1 | `test_recent_actions.py::test_recent_actions_load_newest_first` | Listed oldest first | `admin_action_display_service.py` |
| 2 | F27-2, Section 4.3 | Each row shows the readable action, admin, affected record, and time | R3, R15 | `test_recent_actions.py::test_a_row_shows_the_readable_action_admin_record_and_time` | The row showed the record type instead of its name | `admin_action_display_service.py` |
| 3 | F27-2 | A reason preview appears only when a reason exists | R3 | `test_recent_actions.py::test_a_reason_preview_appears_only_when_a_reason_exists` | A row without a reason showed "No reason" | `admin_action_display_service.py` |
| 4 | F27-3 | Choosing an admin returns only that admin's actions | R4 | `test_filters.py::test_choosing_an_admin_returns_only_that_admins_actions` | Ignored the chosen admin | `admin_action_display_service.py` |
| 5 | F27-3, Section 3.2 | Three or more characters of a name find an administrator with recorded actions | R4 | `test_admin_search.py::test_a_name_finds_an_admin_with_recorded_actions` | The search matched email only | `admin_action_display_service.py` |
| 6 | F27-3, Section 3.2 | Three or more characters of an email find an administrator with recorded actions | R4 | `test_admin_search.py::test_an_email_finds_an_admin_with_recorded_actions` | The search matched names only | `admin_action_display_service.py` |
| 7 | F27-10 | A search shorter than three characters returns no admins | R4 | `test_admin_search.py::test_a_search_shorter_than_three_characters_returns_no_admins` | Searched from two characters | `admin_action_display_service.py` |
| 8 | F27-11 | A name with no match among recorded actors returns no admins | R4 | `test_admin_search.py::test_a_name_with_no_match_among_recorded_actors_returns_no_admins` | Ignored the search words | `admin_action_display_service.py` |
| 9 | F27-11, Section 3.2 | A current administrator with no recorded actions is not offered | R4 | `test_admin_search.py::test_a_current_admin_with_no_recorded_actions_is_not_offered` | Searched accounts without recorded actions | `admin_action_display_service.py` |
| 10 | F27-5 | Choosing an action type returns only that action type | R7 | `test_filters.py::test_choosing_an_action_type_returns_only_that_type` | Ignored the chosen action type | `admin_action_display_service.py` |
| 11 | F27-5, Section 4.3 | Action type options use readable names sorted alphabetically | R7, R15 | `test_filters.py::test_action_type_options_are_readable_names_sorted_alphabetically` | Sorted options by technical key | `admin_action_display_service.py` |
| 12 | F27-6 | The next 50 actions continue in order without duplicates | R2 | `test_recent_actions.py::test_the_next_actions_continue_in_order_without_duplicates` | The next batch started at the last shown time, repeating it | `admin_action_display_service.py` |
| 13 | F27-14 | Actions sharing the same time keep a stable order across batches without duplicates or gaps | R2 | `test_recent_actions.py::test_actions_sharing_a_time_keep_a_stable_order_across_batches` | Reversed the tie-breaker in the next batch | `admin_action_display_service.py` |
| 14 | Section 3.1 | A changed Load More position is refused | R2 | `test_recent_actions.py::test_a_changed_load_more_position_is_refused` | Skipped the signature check | `pagination_cursor.py` |
| 15 | F27-13 | Filters with no matching actions return no actions and no next batch | R2, R8 | `test_recent_actions.py::test_filters_with_no_matching_actions_return_no_actions` | Ignored the chosen action type | `admin_action_display_service.py` |
| 16 | F27-7 | The detail returns the action name, admin, admin email, time, reason, and the affected record's type, name, and admin page | R9, R10 | `test_action_detail.py::test_the_detail_returns_the_action_and_the_records_admin_page` | The detail dropped the admin page | `admin_action_display_service.py` |
| 17 | F27-7 | A record with no admin page has no admin page link | R10 | `test_action_detail.py::test_a_record_with_no_admin_page_has_no_admin_page_link` | Gave venue photos an admin page link | `admin_action_display_service.py` |
| 18 | F27-12 | A row whose affected record was deleted still appears with the record type and its identifier | R17 | `test_action_detail.py::test_a_row_whose_record_was_deleted_shows_its_type_and_identifier` | Named deleted records as if they existed | `admin_action_display_service.py` |
| 19 | F27-12 | The detail of an action whose affected record was deleted shows the fallback label and no admin page link | R17 | `test_action_detail.py::test_the_detail_of_a_deleted_record_shows_the_fallback_and_no_link` | Named deleted records as if they existed | `admin_action_display_service.py` |
| 20 | F27-9, Section 4.2 | Opening a sensitive admin record records a matching view for that admin and record | R13, R14 | `test_sensitive_views.py::test_opening_a_sensitive_record_records_a_matching_view` | Opening bookings recorded no view | `admin_game_sensitive_read_service.py` |
| 21 | F27-17, Section 4.1 | A rejected admin action leaves no entry | R12 | `test_outcomes.py::test_a_rejected_admin_action_leaves_no_entry` | The refused cancellation recorded an action | `game_cancellation_service.py` |
| 22 | Section 4.1 | An action recorded as failed is not listed | R12 | `test_outcomes.py::test_an_action_recorded_as_failed_is_not_listed` | Showed failed actions | `admin_action_display_service.py` |
| 23 | Section 4.1 | An action recorded as failed does not open in detail | R12 | `test_outcomes.py::test_an_action_recorded_as_failed_does_not_open_in_detail` | Showed failed actions | `admin_action_display_service.py` |
| 24 | F27-18 | Every action type has a readable name, not a technical key | R3, R15 | `test_readable_names.py::test_every_action_type_has_a_readable_name` | Removed the review case view's name | `admin_action_display_service.py` |
| 25 | F27-18 | A sensitive-view row names the record instead of showing its identifier | R3, R15 | `test_readable_names.py::test_a_sensitive_view_row_names_the_record` | Sensitive views showed the record identifier | `admin_action_display_service.py` |
| 26 | F27-18 | A sensitive-view detail names the record instead of showing its identifier | R9, R15 | `test_readable_names.py::test_a_sensitive_view_detail_names_the_record` | Sensitive views showed the record identifier | `admin_action_display_service.py` |
| 27 | F27-18 | A payment event target shows a readable name | R15 | `test_readable_names.py::test_a_payment_event_target_shows_a_readable_name` | Payment events showed their identifier | `admin_action_display_service.py` |
| 28 | F27-19, Section 3.2 | A former administrator with recorded actions is found and labeled as former | R4, R5, R16 | `test_admin_search.py::test_a_former_admin_with_recorded_actions_is_found_and_labeled_former` | No account was marked former | `admin_action_display_service.py` |
| 29 | F27-19 | Choosing a former administrator isolates their actions | R4, R16 | `test_filters.py::test_choosing_a_former_admin_isolates_their_actions` | Ignored the chosen admin | `admin_action_display_service.py` |
| 30 | F27-19, Section 4.3 | The filter does not restore a former administrator's admin access | R16 | `test_admin_search.py::test_the_filter_does_not_restore_a_former_admins_access` | The search gave found accounts the admin role | `admin_action_display_service.py` |
| 31 | Section 4.4 | A date filter or page-size choice is refused | R18 | `test_recent_actions.py::test_a_date_filter_or_page_size_choice_is_refused` | Accepted unsupported filters | `admin_action_routes.py` |
| 32 | Section 4.4 | The list carries no total count | R18 | `test_recent_actions.py::test_the_list_carries_no_total_count` | Added a total count | `admin_action_schema.py` |
| 33 | Section 4.5 | Adding an entry or a note is refused and nothing is recorded | R19 | `test_read_only.py::test_adding_an_entry_or_a_note_is_refused` | Adding an entry or a note succeeded | `admin_action_routes.py` |
| 34 | Section 4.5 | Editing or deleting an entry is refused and the entry is unchanged | R19 | `test_read_only.py::test_editing_or_deleting_an_entry_is_refused` | Added an edit and delete route | `admin_action_routes.py` |
| 35 | F27-20 | A completed administrator access grant or revocation appears with its actor, affected account, access change, reason, and time | R13 | Blocked | | |
| 36 | F27-20 | A completed deletion-failure resolution appears with its actor, affected account, decision, reason, and time | R13 | Blocked | | |
| 37 | F27-20, Section 4.1 | A rejected access change or deletion-failure resolution does not appear as a successful change | R12, R13 | Blocked | | |
| 38 | F27-21, Section 4.1 | An action still waiting for Stripe to finish is listed | R12 | `test_outcomes.py::test_an_action_waiting_for_stripe_is_listed` | Hid pending actions | `admin_action_display_service.py` |
| 39 | F27-21, Section 4.1 | An action still waiting for Stripe to finish opens in detail | R12 | `test_outcomes.py::test_an_action_waiting_for_stripe_opens_in_detail` | Hid pending actions | `admin_action_display_service.py` |
| 40 | F27-18 | An account or administrator with no name is shown by email, not an identifier | R3, R15 | `test_readable_names.py::test_an_account_or_admin_with_no_name_is_shown_by_email` | Dropped the email fallback | `admin_action_display_service.py` |
| 41 | F27-18 | A venue photo with no caption or alt text is shown as "Venue photo", not an identifier | R15 | `test_readable_names.py::test_a_venue_photo_with_no_caption_is_shown_as_venue_photo` | Photos without a caption showed their identifier | `admin_action_display_service.py` |
| 42 | F27-22, Section 4.3 | An action by an administrator whose account was deleted stays listed with the admin shown as "Deleted User" | R16 | `test_readable_names.py::test_a_deleted_admins_action_stays_listed_as_deleted_user` | A deleted admin showed a partial identifier | `admin_action_display_service.py` |
| 43 | F27-22, Section 4.3 | An administrator whose account was deleted is not found by the admin search | R4, R16 | `test_admin_search.py::test_an_admin_whose_account_was_deleted_is_not_found` | Searched deleted accounts | `admin_action_display_service.py` |
| 44 | F27-18 | A waitlist entry target shows a readable name | R15 | `test_readable_names.py::test_a_waitlist_entry_target_shows_a_readable_name` | Waitlist entries showed their identifier | `admin_action_display_service.py` |
| 45 | Section 3.1 | A Load More position from another filter is refused | R2 | `test_recent_actions.py::test_a_load_more_position_from_another_filter_is_refused` | Skipped the filter check | `pagination_cursor.py` |
| 46 | F27-3, Section 3.2 | A name whose words are shorter than three characters is found when the search has three or more characters | R4 | `test_admin_search.py::test_a_name_whose_words_are_short_is_found_by_a_full_search` | Dropped words shorter than three characters | `admin_action_display_service.py` |
| 47 | F27-19, Section 4.3 | A former administrator's past actions still show their name in the history | R16 | `test_filters.py::test_a_former_admins_past_actions_still_show_their_name` | A former admin showed a partial identifier | `admin_action_display_service.py` |

### 2.2 Frontend tests

| Test # | Scenario | Expected result | Requirements | Test | Failure check | File broken |
|---|---|---|---|---|---|---|
| 1 | F27-1 | Recent admin actions load newest first without a row being selected | R1 | `recent_actions.test.jsx` — F27-1: recent admin actions load newest first without a row being selected | Listed the rows in reverse | `AdminAuditLogPage.jsx` |
| 2 | F27-2 | A row shows the readable action, admin, affected record, time, and its reason preview | R3 | `recent_actions.test.jsx` — F27-2: a row shows the readable action, admin, affected record, time, and its reason preview | The row left out the affected record | `AdminAuditLogPage.jsx` |
| 3 | F27-2 | A row without a reason shows no reason preview | R3 | `recent_actions.test.jsx` — F27-2: a row without a reason shows no reason preview | A row without a reason showed "No reason given" | `AdminAuditLogPage.jsx` |
| 4 | F27-3 | Selecting a searched admin shows only that admin's actions, restarting from the first batch | R4, R8 | `filters.test.jsx` — F27-3: selecting a searched admin shows only that admin's actions, restarting from the first batch | The list ignored the selected admin | `AdminAuditLogPage.jsx` |
| 5 | F27-4 | Clearing the selected admin shows actions from all admins again | R6, R8 | `filters.test.jsx` — F27-4: clearing the selected admin shows actions from all admins again | Clearing kept the admin filter | `AdminAuditLogPage.jsx` |
| 6 | F27-5 | Choosing an action type reloads the list for that action type from the first batch | R7, R8 | `filters.test.jsx` — F27-5: choosing an action type reloads the list for that action type from the first batch | The list ignored the action type | `AdminAuditLogPage.jsx` |
| 7 | F27-6 | **Load More** appends the next actions in order | R2 | `recent_actions.test.jsx` — F27-6: Load More appends the next actions in order | Load More replaced the list | `AdminAuditLogPage.jsx` |
| 8 | F27-7 | The read-only detail window shows only populated fields | R9 | `action_detail.test.jsx` — F27-7: the read-only detail window shows only populated fields | Always showed the admin email field | `AdminAuditLogPage.jsx` |
| 9 | F27-7 | The detail window offers **Open admin page** when the record has an admin page | R10 | `action_detail.test.jsx` — F27-7: the detail window offers Open admin page when the record has an admin page | Never offered the link | `AdminAuditLogPage.jsx` |
| 10 | F27-7 | The detail window offers no admin page link when the record has none | R10 | `action_detail.test.jsx` — F27-7: the detail window offers no admin page link when the record has none | Always offered a link | `AdminAuditLogPage.jsx` |
| 11 | F27-8 | Closing the detail window keeps the list at the same position, with focus back on the opened row | R11 | `action_detail.test.jsx` — F27-8: closing the detail window keeps the list at the same position, with focus back on the opened row | Focus did not return to the row | `AdminAuditLogPage.jsx` |
| 12 | F27-10 | Fewer than three characters run no admin search | R4 | `filters.test.jsx` — F27-10: fewer than three characters run no admin search | Searched from two characters | `AdminAuditLogPage.jsx` |
| 13 | F27-11 | "No matching admins found" appears and the filter is unchanged | R4 | `filters.test.jsx` — F27-11: "No matching admins found" appears and the filter is unchanged | Showed other text for no match | `AdminAuditLogPage.jsx` |
| 14 | F27-12 | An action whose record was deleted still appears in the row and detail with its fallback label | R17 | `action_detail.test.jsx` — F27-12: an action whose record was deleted still appears in the row and detail with its fallback label | The detail showed the record type instead of its label | `AdminAuditLogPage.jsx` |
| 15 | F27-13 | "No admin actions found" appears with no Load More control | R2, R8 | `recent_actions.test.jsx` — F27-13: filters with no matching actions show "No admin actions found" and no Load More | Showed other empty-state text | `AdminAuditLogPage.jsx` |
| 16 | F27-15 | A late response for the earlier filter does not change the list | R8 | `filters.test.jsx` — F27-15: a late response for the earlier filter does not change the list | Applied every answer, including late ones | `AdminAuditLogPage.jsx` |
| 17 | F27-16 | A failed list request shows an error and no actions | R1 | `recent_actions.test.jsx` — F27-16: a failed list request shows an error and no actions | No list error shown | `AdminAuditLogPage.jsx` |
| 18 | F27-16 | A failed detail request shows an error and no stale or partial detail | R9 | `action_detail.test.jsx` — F27-16: a failed detail request shows an error and no stale or partial detail | No detail error shown | `AdminAuditLogPage.jsx` |
| 19 | F27-18 | An admin option without an email shows no raw identifier | R15 | `filters.test.jsx` — F27-18: an admin option without an email shows no raw identifier | Showed the account identifier when there was no email | `AdminAuditLogPage.jsx` |
| 20 | F27-19 | A former administrator is labeled as former in the search and once selected | R5, R16 | `filters.test.jsx` — F27-19: a former administrator is labeled as former in the search and once selected | No former label | `AdminAuditLogPage.jsx` |
| 21 | Section 4.4 | The page offers no date filter, page-size choice, or total count | R18 | `recent_actions.test.jsx` — F27 Section 4.4: the page offers no date filter, page-size choice, or total count | Added a date filter | `AdminAuditLogPage.jsx` |
| 22 | Section 4.5 | The detail window offers no way to edit, delete, or add an entry | R19 | `action_detail.test.jsx` — F27 Section 4.5: the detail window offers no way to edit, delete, or add an entry | Added an Edit button to the window | `AdminAuditLogPage.jsx` |
| 23 | F27-7 | Opening a row moves focus into the detail window | R9 | `action_detail.test.jsx` — F27-7: opening a row moves focus into the detail window | Focus stayed on the row | `AdminAuditLogPage.jsx` |
| 24 | F27-7 | Tab keeps focus inside the detail window while it is open | R9 | `action_detail.test.jsx` — F27-7: Tab keeps focus inside the detail window while it is open | Tab left the window | `AdminAuditLogPage.jsx` |
| 25 | F27-18 | An administrator whose name is its email shows the email once | R15 | `filters.test.jsx` — F27-18: an administrator whose name is its email shows the email once | Showed the email twice | `AdminAuditLogPage.jsx` |

## 3. Work to do

None. All work is done.

## Blocked

- **Scenario 20 (rows 2.1-35 to 2.1-37):** granting or revoking administrator access, and resolving a deletion-failure issue, are User Detail actions (User Detail Sections 3.10, 3.11, 4.11, 4.12; database architecture Section 3.1) that do not exist yet. The log will show them once User Detail records them.
