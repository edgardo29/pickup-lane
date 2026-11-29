# F06 — Finish Profile Feature Pass Plan

**Page specification:** `docs/production-readiness/feature-pages/pages/player-facing/F06-finish-profile-spec.md`

**Endpoints:** `GET /auth/me`, `POST /auth/sync-user`, `PATCH /users/me`, and `DELETE /auth/unfinished-account`. Connected signup reads `GET /auth/email-availability`; saved destinations use `GET /games/{game_id}`, `GET /need-a-sub/posts/{sub_post_id}`, and, for game editing, `GET /community-game-details/games/{game_id}/host-edit`. Firebase creates email identities; Google signup arrives with an existing Firebase identity.

## 1. Page requirements

| # | Spec section | Requirement | In the code? | What's missing |
|---|---|---|---|---|
| R1 | 3.1, scenario 3 | Show profile fields, available prefills, and the minimum age | Yes | — |
| R2 | 4.2, scenarios 5–6; backend-structure.md Request Contracts | Validate names and a real, age-eligible birthday before signup | Yes | — |
| R3 | 4.2, scenarios 5–6; F12 4.2 | Enforce submitted profile details and the Chicago age rule in the API | Yes | — |
| R4 | 3.2, 4.1, scenario 1 | Create the email identity and app account only after valid submission | Yes | — |
| R5 | 3.2, 4.1, scenario 2 | Complete Google signup using its existing Firebase identity | Yes | — |
| R6 | 4.1, scenarios 1–2, 10 | Save profile details only to the authenticated account | Yes | — |
| R7 | 3.2, scenarios 1–2, 10; F07 4.2 | Continue to the available saved destination or game discovery after saving | Yes | — |
| R8 | 3.2, scenario 4; F05 4.1 | Return email signup to Create Account without creating an identity | Yes | — |
| R9 | 3.2, 4.1–4.2, scenarios 4, 8 | Clean up unfinished Google signup before Back and retain recovery on failure | Yes | — |
| R10 | 4.2, scenario 7 | Return visitors without signup context or a signed-in identity to Create Account | Yes | — |
| R11 | 4.2, scenario 8; frontend-standards.md Sections 4–6 | Keep account creation and profile-save failures recoverable | Yes | — |
| R12 | scenario 9; frontend-standards.md Sections 5–7 | Disable pending actions and prevent duplicate submission or cleanup | Yes | — |
| R13 | 4.2, scenarios 8–10; frontend-standards.md Sections 4–6 | Ignore obsolete signup, save, and cleanup results after leaving or switching accounts | Yes | — |
| R14 | 4.2, scenarios 5, 8; frontend-standards.md Section 9 | Associate field errors and announce failure feedback | Yes | — |

## 2. Test scenarios

One row per specified case from Sections 3–5 of the page specification.

- **Test #**: the row's number in its table.
- **Scenario**: the page's Section 5 scenario, written as the tests tag it (`F06-1` is scenario 1); "Section 4.1" names a spec rule the result also comes from.
- **Expected result**: the spec's own words for the part this test proves.
- **Requirements**: the Section 1 requirements the test proves.
- **Failure check** and **File broken**: the temporary break that made the test fail, and the file it was made in.

### 2.1 Backend tests

| Test # | Scenario | Expected result | Requirements | Test | Failure check | File broken |
|---|---|---|---|---|---|---|
| 1 | F06-1, F06-2, Section 4.1 | A verified Firebase identity gains one app account and its initial settings and stats. | R4, R5 | `test_a_new_identity_gains_one_account_with_its_context` | Skipped initial settings and stats creation | `auth_account_service.py` |
| 2 | F06-1, F06-2, F06-9, Section 4.1 | Repeated synchronization reuses the same account, settings, and stats without creating duplicates. | R4, R5, R12 | `test_sync_reuses_the_account_and_context` | Deleted and recreated the existing account during synchronization | `auth_account_service.py` |
| 3 | F06-1, F06-2, F06-10, Section 4.1 | Submitted profile details are saved only to the authenticated account; another account remains unchanged. | R6 | `test_profile_details_save_only_to_the_authenticated_account` | Saved the submitted profile to a different account | `user_service.py` |
| 4 | F06-5, Section 4.2 | An explicitly blank, null, or overlong submitted name is rejected with validation feedback and no profile changes. | R3 | `test_invalid_submitted_names_leave_the_profile_unchanged` | Accepted blank and null names; accepted and truncated overlong names before saving | `user_schema.py, user_service.py` |
| 5 | F06-5, Section 4.2 | An invalid or explicitly null birthday is rejected without changing the profile. | R3 | `test_invalid_birthdays_leave_the_profile_unchanged` | Accepted null birthdays and replaced malformed dates with an accepted date | `user_schema.py, user_service.py` |
| 6 | F06-5, Section 4.2 | A future birthday is rejected with clear validation feedback and no profile changes. | R3 | `test_future_birthday_leaves_the_profile_unchanged` | Skipped birthday validation before saving | `user_service.py` |
| 7 | F06-5, F06-6, Section 4.2 | The backend rejects an underage birthday immediately before the 18th birthday in Chicago, including February 29 before March 1, without changing the profile. | R3 | `test_chicago_underage_boundary_leaves_the_profile_unchanged` | Skipped birthday validation before saving | `user_service.py` |
| 8 | F06-6, Section 4.2 | The backend accepts the exact 18th birthday in Chicago, including March 1 for a February 29 birthday in a non-leap year, and saves that birthday. | R3 | `test_chicago_eighteenth_birthday_is_saved` | Rejected age-eligible birthdays | `user_service.py` |
| 9 | F06-4, Section 4.1 | Successful unfinished-signup cleanup removes the incomplete Firebase identity and any incomplete app account, settings, and stats. | R9 | `test_cleanup_removes_the_unfinished_identity_and_context` | Skipped deleting the Firebase identity and unfinished account | `auth_account_service.py` |
| 10 | F06-8, Section 4.2 | Failed Firebase cleanup returns an error and preserves the incomplete app account and its related records for recovery. | R9, R11 | `test_failed_cleanup_preserves_the_unfinished_records` | Committed account deletion after Firebase cleanup failed | `auth_account_service.py` |
| 11 | F06-4, Section 4.1 | Unfinished-signup cleanup cannot delete an already completed account. | R9 | `test_cleanup_cannot_remove_a_completed_account` | Allowed unfinished-signup cleanup to delete completed accounts | `auth_account_service.py` |
| 12 | F06-7, Section 4.1 | Without authentication, profile synchronization, profile saving, and unfinished-account cleanup are refused without creating or changing account records. | R6 | `test_account_changes_require_authentication` | Used an existing account without an Authorization header | `auth_service.py` |
| 13 | F06-8, Section 4.1 | An identity cannot claim an app account belonging to another Firebase identity; the conflict leaves both accounts unchanged. | R6, R11 | `test_sync_cannot_claim_another_identitys_account` | Assigned another account to the requesting Firebase identity | `auth_account_service.py` |

### 2.2 Frontend tests

| Test # | Scenario | Expected result | Requirements | Test | Failure check | File broken |
|---|---|---|---|---|---|---|
| 1 | F06-3, Section 3.1 | First name, last name, and birthday fields appear with the minimum age of 18. | R1 | `F06-3: profile fields show the minimum age` | Displayed a minimum age of 19 | `FinishProfileForm.jsx` |
| 2 | F06-3, Section 3.1 | Available saved name and birthday values prefill the fields. | R1 | `F06-3: saved values prefill the profile` | Left saved name and birthday prefills empty | `useFinishProfileForm.js` |
| 3 | F06-3, Section 3.1 | An available Firebase display name prefills missing name values. | R1 | `F06-3: Firebase names prefill missing details (%s)` | Left Firebase name prefills empty | `useFinishProfileForm.js` |
| 4 | F06-3, Section 3.1 | Missing name and birthday values remain empty rather than being invented. | R1 | `F06-3: missing details remain empty` | Invented a first name when none was available | `useFinishProfileForm.js` |
| 5 | F06-1, Section 4.1 | A valid email signup creates its Firebase identity and app account once, after valid profile submission. | R4 | `F06-1: email identity and account are created once after valid details` | Skipped creating the email signup’s app account | `authProviderCredentialActions.js` |
| 6 | F06-1, Section 4.1 | Email signup saves the submitted profile details to the signed-in account. | R4, R6 | `F06-1: email signup saves the entered profile (%s, %s)` | Sent a different first name in the profile update | `finishProfileApi.js` |
| 7 | F06-1, Section 3.2 | Completed email signup continues to the preserved destination when available or game discovery when no destination was supplied. | R7 | `F06-1: email completion uses its destination (%s)` | Sent completed signup to Profile instead of its destination | `useFinishProfileForm.js` |
| 8 | F06-2, Section 4.1 | New Google signup gains an app profile without creating a second Firebase identity. | R5 | `F06-2: Google gains an app account without another Firebase identity` | Skipped creating the Google identity’s app account | `useFinishProfileForm.js` |
| 9 | F06-2, Section 4.1 | Google signup saves the submitted profile details to the signed-in account. | R5, R6 | `F06-2: Google signup saves the entered profile` | Sent a different first name in the profile update | `finishProfileApi.js` |
| 10 | F06-2, Section 3.2 | Completed Google signup continues to the preserved destination, or game discovery when none was supplied. | R7 | `F06-2: Google completion uses its destination (%s)` | Sent completed signup to Profile instead of its destination | `useFinishProfileForm.js` |
| 11 | F06-10, Section 4.1 | A previously incomplete signed-in account saves its remaining details without creating a new identity or replacing another account. | R6 | `F06-10: an existing partial account saves without creating another identity` | Sent a different first name in the profile update | `finishProfileApi.js` |
| 12 | F06-4, Section 4.1 | Back during email signup returns to Create Account without creating a Firebase identity or app account and retains the return destination. | R8 | `F06-4: email Back returns without creating an identity` | Discarded the return destination when going Back | `useFinishProfileForm.js` |
| 13 | F06-4, Section 4.1 | Back during unfinished Google signup waits for cleanup before returning to Create Account with the destination retained. | R9 | `F06-4: Google Back waits for cleanup before returning` | Returned to Create Account without awaiting cleanup | `useFinishProfileForm.js` |
| 14 | F06-5, Section 4.2 | A missing name gives the relevant field error and profile completion does not proceed. | R2 | `F06-5: a missing name prevents completion (%s)` | Allowed blank submitted names to proceed | `useFinishProfileForm.js` |
| 15 | F06-5, Section 4.2; backend-structure.md Request Contracts | A name exceeding the API’s existing 100-character limit is rejected before creating an email identity or saving the profile. | R2 | `F06-5: an overlong name prevents identity creation (%s)` | Allowed names longer than 100 characters to proceed | `useFinishProfileForm.js` |
| 16 | F06-5, Section 4.2 | A missing or invalid birthday gives the relevant field error and profile completion does not proceed. | R2 | `F06-5: an incomplete or invalid birthday prevents completion (%s)` | Skipped the birthday validation result | `useFinishProfileForm.js` |
| 17 | F06-5, Section 4.2 | A future birthday gives the relevant field error and profile completion does not proceed. | R2 | `F06-5: a future birthday prevents completion` | Skipped the birthday validation result | `useFinishProfileForm.js` |
| 18 | F06-5, F06-6, Section 4.2 | The form rejects the day immediately before the 18th birthday in Chicago, including February 29 before March 1, without creating an identity or saving the profile. | R2 | `F06-5, F06-6: the Chicago underage boundary prevents creation (%s)` | Skipped the birthday validation result | `useFinishProfileForm.js` |
| 19 | F06-6, Section 4.2 | The form accepts the exact 18th birthday in Chicago, including March 1 for a February 29 birthday in a non-leap year. | R2 | `F06-6: the Chicago eighteenth birthday permits completion (%s)` | Blocked valid birthdays from completing signup | `useFinishProfileForm.js` |
| 20 | F06-7, Section 4.2 | A visitor without a pending signup or signed-in identity returns to Create Account. | R10 | `F06-7: no signup context returns to Create Account` | Sent visitors without signup context to Profile | `useFinishProfileForm.js` |
| 21 | F06-8, Section 4.2 | Firebase account-creation failure shows an error and leaves entered profile details available for a successful retry. | R11 | `F06-8: Firebase creation failure retains details and permits retry` | Cleared entered profile details after a failed request | `useFinishProfileForm.js` |
| 22 | F06-8, Section 4.2 | If app synchronization fails after the Firebase identity exists, retry uses that identity and can finish email or Google signup without creating it again. | R4, R11 | `F06-8: a failed app sync retries the same Firebase identity (%s)` | Tried creating an email identity when a Firebase identity already existed | `useFinishProfileForm.js` |
| 23 | F06-8, Section 4.2 | A failed profile save preserves entered details, shows an error, and allows retry without claiming completion or creating another identity. | R11 | `F06-8: a failed profile save retains details and permits retry (%s)` | Cleared entered profile details after a failed request | `useFinishProfileForm.js` |
| 24 | F06-8, Section 4.2 | A failed cleanup keeps the unfinished Google account and form available with feedback; retry can complete cleanup before returning. | R9, R11 | `F06-8: cleanup failure retains the account and permits retry` | Cleared entered profile details after cleanup failed | `useFinishProfileForm.js` |
| 25 | F06-9, Section 4.2 | The profile fields, Continue, and Back are disabled while a save or cleanup is pending. | R12 | `F06-9: pending actions disable profile controls (%s)` | Left controls enabled during pending saves and cleanup | `useFinishProfileForm.js` |
| 26 | F06-9, Section 4.1 | Repeated save or Back attempts cannot start overlapping identity creation, account synchronization, profile saving, or cleanup. | R12 | `F06-9: repeated actions start no overlapping request (%s)` | Removed the pending-operation guard from submit and Back | `useFinishProfileForm.js` |
| 27 | F06-10, Section 3.2; F07 4.2 | The original game or post destination survives sign-in and profile completion; the flow opens it only after the profile save succeeds. | R7 | `F06-10: the sign-in destination waits for profile completion (%s)` | Discarded the sign-in destination after saving the profile | `useFinishProfileForm.js` |
| 28 | F06-1, F06-2, F06-10, Section 3.2; F07 4.2 | A destination that becomes unavailable during profile completion falls back to game discovery. | R7 | `F06-1, F06-2, F06-10: an unavailable destination falls back (%s)` | Sent unavailable destinations to Profile instead of game discovery | `AuthReturnGuard.jsx` |
| 29 | F06-1, F06-2, Section 3.2; F07 4.2 | An unsupported or external destination uses the established game-discovery fallback. | R7 | `F06-1, F06-2: an unsupported destination falls back (%s)` | Sent unsupported destinations to Profile instead of game discovery | `authHelpers.js` |
| 30 | F06-8, F06-10, Section 4.2; frontend-standards.md Sections 4–6 | A signup or save result arriving after leaving or switching accounts cannot replace the current session, overwrite its form, show an obsolete error, or navigate away. | R13 | `F06-8, F06-10: late completion cannot affect the current page or account (%s, %s, %s)` | Navigated to Create Account when an obsolete signup or save request settled | `useFinishProfileForm.js` |
| 31 | F06-5, Section 4.2; frontend-standards.md Section 9 | Validation identifies the invalid name or birthday control and associates its message with that control. | R14 | `F06-5: validation is associated with its field (%s)` | Removed the name and birthday error associations | `FinishProfileForm.jsx` |
| 32 | F06-8, Section 4.2; frontend-standards.md Section 9 | Account-creation, profile-save, and cleanup errors are announced without claiming success. | R14 | `F06-8: operational failures are announced (%s)` | Removed the live-region role from error feedback | `FormErrorMessage.jsx` |
| 33 | F06-8, Section 4.2; frontend-standards.md Sections 4–6 | A Back cleanup result arriving after leaving or switching accounts cannot clear the new session, navigate away, or show an obsolete error. | R13 | `F06-8: late Back cleanup cannot affect the current page or account (%s, %s, %s)` | Cleared a newer session after sign-out and navigated when obsolete cleanup settled | `authProviderAccountActions.js, useFinishProfileForm.js` |
| 34 | F06-5, F06-8, Section 4.2; frontend-standards.md Sections 4–6, 9 | Switching accounts clears the previous account’s error and invalid-field indicators. | R13, R14 | `F06-5, F06-8: switching accounts clears previous feedback (%s)` | Kept the previous account’s error and invalid-field indicators after switching | `useFinishProfileForm.js` |

## 3. Work to do

None. All work is done.
