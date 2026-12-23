# F07 — Sign In Feature Pass Plan

**Page specification:** `docs/production-readiness/feature-pages/pages/player-facing/F07-sign-in-spec.md`

## 1. Page requirements

| # | Spec section | Requirement | In the code? | What's missing |
|---|---|---|---|---|
| R1 | 3.1, 4.1 | Sign in with email and password through Firebase | Yes | — |
| R2 | 3.1, scenario 2 | Sign in with Google using the existing application profile | Yes | — |
| R3 | 3.1 | Show and hide the password without changing it | Yes | — |
| R4 | 3.1, 4.2 | Open Forgot Password and retain return context when switching to Create Account | Yes | — |
| R5 | 3.2 | Send complete active accounts to their saved destination or game discovery | Yes | — |
| R6 | 3.2, 4.2; F06 3.2 | Complete an unfinished profile before returning to the original destination | Yes | — |
| R7 | 3.2 | Show confirmation after a successful password reset | Yes | — |
| R8 | 4.1, scenario 9 | Redirect accounts already signed in according to account and profile state | Yes | — |
| R9 | 4.1, 4.2 | Keep incorrect-credential errors from revealing account existence | Yes | — |
| R10 | 4.2 | Reject invalid email and missing password before authentication | Yes | — |
| R11 | 4.2 | Keep cancellation and connection failures recoverable | Yes | — |
| R12 | Scenario 10; frontend-standards.md Sections 5–7 | Prevent duplicate sign-in while either method is pending | Yes | — |
| R13 | 4.2, scenario 11 | Use game discovery when a saved destination is unavailable | Yes | — |
| R14 | 3.2, scenarios 9, 12; F40 3.5, 3.12 | Let suspended accounts authenticate and see their notice and restrictions while retaining existing commitments | Yes | — |
| R15 | 4.2; frontend-standards.md Sections 7–8 | Keep authentication return destinations within supported application routes | Yes | — |
| R16 | 4.2; frontend-standards.md Section 9 | Associate validation errors with fields and announce sign-in feedback | Yes | — |
| R17 | 4.1, 4.2; frontend-standards.md Sections 4, 6, 8 | Keep pending authentication results attached to the current account | Yes | — |

## 2. Test scenarios

One row per specified case from Sections 3–5 of the page specification.

- **Test #**: the row's number in its table.
- **Scenario**: the page's Section 5 scenario, written as the tests tag it (`F07-1` is scenario 1); "Section 4.1" names a spec rule the result also comes from.
- **Expected result**: the spec's own words for the part this test proves.
- **Requirements**: the Section 1 requirements the test proves.
- **Failure check** and **File broken**: the temporary break that made the test fail, and the file it was made in.

### 2.1 Backend tests

| Test # | Scenario | Expected result | Requirements | Test | Failure check | File broken |
|---|---|---|---|---|---|---|
| 1 | F07-1, F07-2, F07-3, Section 4.1 | Pickup Lane returns the authenticated active or suspended account’s own profile and completion state; deleted and deleting accounts cannot load an application profile. | R1, R2, R6 | `test_account.py::test_current_account_belongs_to_authenticated_firebase_user` | Loaded another Firebase account’s application profile. | `auth_service.py` |
| 2 | F07-2, Section 4.1 | Signing in to an existing complete account does not create another application profile. | R2 | `test_account.py::test_existing_account_sync_does_not_create_a_second_profile` | Created a second application profile with distinct identity fields during existing-account sync. | `auth_account_service.py` |
| 3 | F07-3, Section 4.2; F06 3.2 | Completing the signed-in account's profile saves its details to that account without changing another account. | R6 | `test_account.py::test_profile_completion_updates_only_the_signed_in_account` | Discarded the first name when completing the profile. | `user_service.py` |
| 4 | F07-12, Section 3.2; F40 3.12 | A suspended account can load its signed-in account state without cancelling or changing its existing commitments. | R14 | `test_suspension.py::test_suspended_account_load_preserves_existing_commitments` | Required an active account when reading signed-in account state. | `auth_routes.py` |
| 5 | F07-12, Section 3.2; F40 3.5 | Only the suspended player can read the suspension notice linked to their account without using Inbox or receiving another account's notice or private staff reason. | R14 | `test_suspension.py::test_suspension_notice_is_own_linked_notice_not_inbox_or_staff_reason` | Returned unrelated account notices without checking suspension or its linked notice. | `account_suspension_service.py` |
| 6 | F07-12, Section 4.1; F40 3.5 | A signed-out request cannot read a private suspension notice. | R14 | `test_suspension.py::test_signed_out_request_cannot_read_suspension_notice` | Removed authentication before reading a suspended account’s notice. | `account_suspension_routes.py` |
| 7 | F07-12, Section 3.2; F40 3.12 | Successful authentication does not grant a suspended account permission to create a game or post, join a game, add checkout guests, or initiate a Sub Post request; rejected actions create nothing. | R14 | `test_new_participation.py::test_suspended_sign_in_grants_no_new_participation` | Silently reactivated a suspended account at the new-participation gate. | `auth_service.py` |
| 8 | F07-12, Section 3.2; F40 3.12 | Previously accepted game and Need a Sub commitments remain accessible to the suspended account without changing those commitments. | R14 | `test_suspension.py::test_existing_game_and_sub_commitments_remain_accessible` | Blocked suspended accounts from the existing-commitment lists. | `auth_service.py` |

### 2.2 Frontend tests

| Test # | Scenario | Expected result | Requirements | Test | Failure check | File broken |
|---|---|---|---|---|---|---|
| 1 | F07-1, F07-2, Section 3.1 | Visitors can choose email/password or Google sign-in. | R1, R2 | `methods_and_errors.test.jsx`: `F07-1, F07-2: visitors can choose either sign-in method` | Removed the Google sign-in choice. | `SignInPage.jsx` |
| 2 | F07-1, Section 3.1 | The password visibility control shows and hides the entered password without changing its value. | R3 | `methods_and_errors.test.jsx`: `F07-1: password visibility keeps the entered value` | Kept the password hidden after Show password. | `SignInForm.jsx` |
| 3 | F07-1, Section 3.2 | A complete active account signing in with email/password opens its saved destination, or game discovery when none was supplied. | R1, R5 | `methods_and_errors.test.jsx`: `F07-1: email sign-in opens its saved destination or discovery (%s)` | Sent complete accounts and invalid destinations to Profile. | `authHelpers.js` |
| 4 | F07-2, Section 3.2 | A complete active account signing in with Google opens its saved destination, or game discovery when none was supplied. | R2, R5 | `methods_and_errors.test.jsx`: `F07-2: Google sign-in opens its saved destination or discovery (%s)` | Sent complete accounts and invalid destinations to Profile. | `authHelpers.js` |
| 5 | F07-2, Section 4.1 | Google sign-in to an existing complete account reuses its Firebase identity without requesting Firebase account creation. | R2 | `methods_and_errors.test.jsx`: `F07-2: existing Google sign-in reuses the Firebase identity` | Requested Firebase account creation during existing Google sign-in. | `authProviderGoogleActions.js` |
| 6 | F07-3, Section 3.2 | An incomplete account goes to Finish Profile first with its original destination retained, or without inventing a destination when none was supplied. | R6 | `return_navigation.test.jsx`: `F07-3: incomplete sign-in retains its destination through Finish Profile (%s, %s)` | Skipped Finish Profile for incomplete accounts. | `authHelpers.js` |
| 7 | F07-3, Section 4.2; F06 3.2 | Completing the profile returns to the retained destination when available, or game discovery when no destination was supplied. | R6 | `return_navigation.test.jsx`: `F07-3: saving the profile returns to its destination or discovery (new account=%s, %s)` | Sent the completed profile to Profile instead of its destination. | `useFinishProfileForm.js` |
| 8 | F07-3, Section 4.2 | Protected-page entry preserves the requested destination through authentication and profile completion. | R6 | `return_navigation.test.jsx`: `F07-3: protected entry survives sign-in and profile completion` | Replaced the protected page’s saved destination with Profile. | `RouteGuards.jsx` |
| 9 | F07-4, Section 3.1 | Forgot? opens Forgot Password. | R4 | `methods_and_errors.test.jsx`: `F07-4: Forgot opens Forgot Password` | Sent Forgot? to Create Account. | `SignInForm.jsx` |
| 10 | F07-4, Section 4.2; F05 4.3 | Create Account opens with the return context, which remains intact when switching back to Sign In. | R4 | `methods_and_errors.test.jsx`: `F07-4: switching to Create Account and back retains the destination` | Replaced the destination when switching to Create Account. | `SignInPage.jsx` |
| 11 | F07-5, Section 3.2; frontend-standards.md Section 9 | Sign In shows and announces the password-changed confirmation after a successful reset. | R7, R16 | `methods_and_errors.test.jsx`: `F07-5: password-changed confirmation is announced` | Removed the confirmation status and field-error association. | `SignInForm.jsx` |
| 12 | F07-6, Section 4.2; frontend-standards.md Section 9 | Invalid email receives inline feedback associated with the email field before any sign-in request. | R10, R16 | `methods_and_errors.test.jsx`: `F07-6: invalid email has associated inline feedback without authentication` | Removed the confirmation status and field-error association. | `SignInForm.jsx` |
| 13 | F07-6, Section 4.2; frontend-standards.md Section 9 | Missing password receives inline feedback associated with the password field before any sign-in request. | R10, R16 | `methods_and_errors.test.jsx`: `F07-6: missing password has associated inline feedback without authentication` | Removed the confirmation status and field-error association. | `SignInForm.jsx` |
| 14 | F07-7, Section 4.1 | Unknown email and wrong password show the same general incorrect-credentials message without disclosing whether the account exists. | R9 | `methods_and_errors.test.jsx`: `F07-7: incorrect credentials use the same non-disclosing error (%s)` | Suppressed sign-in errors after Firebase or account-read failures. | `SignInForm.jsx` |
| 15 | F07-8, Section 4.2 | Cancelling Google sign-in leaves the page available with a recoverable error and no success. | R11 | `methods_and_errors.test.jsx`: `F07-8: Google cancellation is recoverable without success` | Suppressed sign-in errors after Firebase or account-read failures. | `SignInForm.jsx` |
| 16 | F07-8, Section 4.2 | A Firebase or account-read connection failure shows recoverable feedback and permits another attempt without claiming sign-in succeeded. | R11, R16 | `methods_and_errors.test.jsx`: `F07-8: connection failure allows a successful retry (%s)` | Suppressed sign-in errors after Firebase or account-read failures. | `SignInForm.jsx` |
| 17 | F07-9, Section 4.1 | An already signed-in complete active account goes to its saved destination or game discovery. | R5, R8 | `return_navigation.test.jsx`: `F07-9: an already signed-in complete account uses its destination or discovery (%s)` | Sent complete accounts and invalid destinations to Profile. | `authHelpers.js` |
| 18 | F07-9, Section 4.1 | An already signed-in incomplete account goes to Finish Profile with any original destination retained. | R6, R8 | `return_navigation.test.jsx`: `F07-9: an already signed-in incomplete account keeps its destination (%s)` | Skipped Finish Profile for incomplete accounts. | `authHelpers.js` |
| 19 | F07-10; frontend-standards.md Sections 5–7 | The pending sign-in action and the alternative sign-in method remain disabled until the request settles. | R12 | `methods_and_errors.test.jsx`: `F07-10: both sign-in methods stay disabled during a pending action (%s)` | Left both authentication controls enabled while pending. | `SignInPage.jsx`, `SignInForm.jsx` |
| 20 | F07-10; frontend-standards.md Sections 5–7 | Repeated submission while sign-in is pending does not start another authentication operation or duplicate the success transition. | R12 | `methods_and_errors.test.jsx`: `F07-10: repeated pending submission starts only one authentication operation` | Allowed another submission while the first Firebase request was pending. Navigated twice after one successful Firebase sign-in. | `useSignInForm.js` |
| 21 | F07-11, Section 4.2 | A destination that becomes unavailable during authentication sends the player to game discovery without showing unavailable or unauthorized record content. | R13 | `return_navigation.test.jsx`: `F07-11: an unavailable destination falls back after authentication (%s, %s)` | Showed a retry error instead of the unavailable-destination fallback. | `AuthReturnGuard.jsx` |
| 22 | F07-11, Section 4.2; F06 3.2 | A destination that becomes unavailable during profile completion sends the player to game discovery. | R6, R13 | `return_navigation.test.jsx`: `F07-11: a destination lost during profile completion falls back to discovery` | Showed a retry error instead of the unavailable-destination fallback. | `AuthReturnGuard.jsx` |
| 23 | F07-12, Section 3.2; F40 3.12 | A suspended account can authenticate with either sign-in method and reaches Account Suspended instead of its saved destination, regardless of profile completeness. | R1, R2, R14 | `suspension.test.jsx`: `F07-12: suspension takes priority after sign-in (%s, complete=%s)` | Used ordinary profile/destination routing for suspended accounts. | `authHelpers.js` |
| 24 | F07-9, Section 4.1 | A suspended account already signed in reaches Account Suspended instead of the ordinary return destination. | R8, R14 | `suspension.test.jsx`: `F07-9: an already signed-in suspended account reaches its registered restricted page` | Used ordinary profile/destination routing for suspended accounts. | `authHelpers.js` |
| 25 | F07-12, Section 3.2; F40 3.5 | Account Suspended displays the account's suspension notice even when Inbox is unavailable. | R14 | `suspension.test.jsx`: `F07-12: suspension notice is available without Inbox` | Omitted the linked suspension notice’s body. | `AccountSuspendedPage.jsx` |
| 26 | F07-12, Section 3.2; F40 3.12 | Account Suspended explains the restrictions and retains access to existing commitments without offering prohibited new participation. | R14 | `suspension.test.jsx`: `F07-12: restrictions retain existing commitments without new participation` | Replaced existing-commitment access with new game creation. | `AccountSuspendedPage.jsx` |
| 27 | F07-12, Section 3.2; frontend-standards.md Section 6 | A suspension-notice request failure leaves the restrictions visible, reports the failure, and offers recovery without claiming the notice loaded. | R11, R14, R16 | `suspension.test.jsx`: `F07-12: notice failure keeps restrictions visible and offers a working retry` | Removed the notice-load error announcement. | `AccountSuspendedPage.jsx` |
| 28 | F07-12, Section 3.2; F40 3.5 | A missing suspension notice does not display an invented notice or another account's notice. | R14 | `suspension.test.jsx`: `F07-12: an absent notice is stated honestly` | Treated a missing notice as a technical error. | `AccountSuspendedPage.jsx` |
| 29 | F07-1, F07-3, F07-9, Section 4.2; frontend-standards.md Sections 7–8 | An external, malformed, authentication-loop, or unsupported return destination uses game discovery. | R5, R6, R8, R13, R15 | `return_navigation.test.jsx`: `F07-1, F07-3, F07-9: an invalid saved destination uses discovery (%s, %s)` | Sent complete accounts and invalid destinations to Profile. | `authHelpers.js` |
| 30 | F07-1, F07-3, F07-9, Section 4.2 | A supported return destination retains the page context needed to resume the requested action, including its query parameters. | R5, R6, R8, R15 | `return_navigation.test.jsx`: `F07-1, F07-3, F07-9: a supported destination keeps its query (%s, %s)` | Discarded query parameters from supported destinations. Omitted the Firebase token when opening the hosted game editor after authentication. | `authHelpers.js`, `createGameApi.js` |
| 31 | F07-1, F07-2, Section 4.1; frontend-standards.md Sections 4, 6, 8 | A late account-load response cannot replace the current account or restore a session that signed out. | R17 | `session_changes.test.jsx`: `F07-1, F07-2: late account reads cannot replace the current session (%s, %s)` | Applied an old account response after sign-out or an account switch, ignoring the current Firebase identity. | `AuthProvider.jsx` |
| 32 | F07-3, Section 4.2; frontend-standards.md Sections 4, 6, 8 | A late Finish Profile save cannot replace a different account, restore a signed-out session, or navigate that session to the earlier account's destination. | R6, R17 | `session_changes.test.jsx`: `F07-3: a late profile save cannot replace or navigate the current session (%s)` | Failed before the change | — |
| 33 | F07-11, Section 4.2; F24 4.1 | An expired post's saved Edit destination uses game discovery after sign-in or profile completion. | R6, R13 | `return_corrections.test.jsx`: `F07-11: an expired post editor falls back to discovery (%s)` | Failed before the change | — |
| 34 | F07-1, F07-3, F07-9, Section 4.2; F23 3.1, 4.1–4.2 | Returning to an available post's publication URL without a new publication opens ordinary Post Detail without claiming publication success. | R5, R6, R8, R15 | `return_corrections.test.jsx`: `F07-1, F07-3, F07-9: a publication URL return opens ordinary post detail (%s, %s)` | Failed before the change | — |
| 35 | F07-1, F07-3, Section 4.2; F16 4.1 | A connected player's hidden-game checkout return loads the game with their Firebase token and retains add-guest context. | R5, R6, R15 | `return_corrections.test.jsx`: `F07-1, F07-3: a hidden-game checkout return loads the connected booking (%s)` | Removed the Firebase token from Checkout's game read. | `gameCheckoutApi.js` |

## 3. Work to do

None. All work is done.
