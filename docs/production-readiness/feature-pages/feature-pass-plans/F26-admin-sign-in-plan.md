# F26 — Admin Sign In Feature Pass Plan

**Page specification:** `docs/production-readiness/feature-pages/pages/admin/F26-admin-sign-in-spec.md`  
**Endpoints:** `GET /admin/me`, `GET /auth/me`

## 1. Page requirements

| # | Spec section | Requirement | In the code? | What's missing |
|---|---|---|---|---|
| R1 | 3.1 | Staff sign in with email and password, with password visibility | Yes | — |
| R2 | 3.1 | The form includes the shared Forgot Password link | Yes | — |
| R3 | 3.1 | After sign-in, the page checks current staff access before opening the workspace | Yes | — |
| R4 | 3.1, 4.2 | An authorized user returns to the originally requested admin page, with its page context | Yes | — |
| R5 | 3.1, 4.2 | A real admin page absent from navigation, such as Financial Outcome Detail, is a valid return destination | Yes | — |
| R6 | 3.1, 4.2 | Without a valid destination, the user goes to a permitted fallback without restricted content | Yes | — |
| R7 | 3.2 | An access-denied redirect shows a staff-access message | Yes | — |
| R8 | 3.2 | A user already signed in with staff access proceeds after the page checks current permissions | Yes | — |
| R9 | 4.1 | A player login alone does not grant admin access; the backend verifies an active, verified staff identity and current permissions | Yes | — |
| R10 | 4.1 | Unauthorized sign-in is rejected from the workspace with a general staff-access error | Yes | — |
| R11 | 4.1 | The page offers no Google sign-in or account creation | Yes | — |
| R12 | 4.2 | The saved destination is used only if it is a real admin page the account is authorized to open | Yes | — |
| R13 | 4.2 | Sign-in failures keep the form available for retry, and a failed access check or connection reports the failure | Yes | — |
| R14 | 4.2 | Authorization is rechecked at the destination | Yes | — |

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
| 1 | F26-1, F26-2, Section 4.1 | The access check confirms an active, verified administrator's staff access | R3, R9 | `test_staff_access.py::test_an_active_verified_admin_has_staff_access` | The active-admin check always refused | `auth_service.py` |
| 2 | F26-5, Section 4.1 | An active, verified player is denied staff access | R9, R10 | `test_staff_access.py::test_an_active_verified_player_is_denied_staff_access` | The active-admin check ignored the role | `auth_service.py` |
| 3 | F26-5, Section 4.1 | A suspended administrator is denied staff access | R9, R10 | `test_staff_access.py::test_a_suspended_admin_is_denied_staff_access` | The active-account and active-admin checks ignored the account status | `auth_service.py` |
| 4 | F26-5, Section 4.1 | An administrator pending deletion is denied staff access | R9, R10 | `test_staff_access.py::test_an_admin_pending_deletion_is_denied_staff_access` | Sign-in found accounts pending deletion, and the active-account and active-admin checks ignored the account status | `auth_service.py` |
| 5 | F26-5, Section 4.1 | A deleted administrator's earlier sign-in is refused because its Firebase account no longer exists | R9, R10 | `test_staff_access.py::test_a_deleted_admin_is_denied_staff_access` | The token check skipped the Firebase account lookup | `firebase_admin_client.py` |
| 6 | F26-5, Section 4.1 | An administrator whose Firebase account is disabled is denied staff access | R9, R10 | `test_staff_access.py::test_an_admin_whose_firebase_account_is_disabled_is_denied_staff_access` | The token check accepted a disabled Firebase account | `firebase_admin_client.py` |
| 7 | F26-5, Section 4.1 | An administrator with an unverified email is denied staff access | R9, R10 | `test_staff_access.py::test_an_admin_with_an_unverified_email_is_denied_staff_access` | The verified-email check ignored an unverified email | `auth_service.py` |
| 8 | F26-7 | When Firebase cannot be reached, the access check answers with a server failure, neither granting nor denying staff access | R13 | `test_staff_access.py::test_the_access_check_fails_without_granting_access_when_firebase_is_unreachable` | An unreachable Firebase was answered as an invalid sign-in | `auth_service.py` |

### 2.2 Frontend tests

| Test # | Scenario | Expected result | Requirements | Test | Failure check | File broken |
|---|---|---|---|---|---|---|
| 1 | F26-1 | After requesting an admin page, valid staff sign-in checks current access and returns to that exact page with its page context | R3, R4 | `return_navigation.test.jsx` — F26-1: staff sign-in checks access and returns to the requested page with its query | The return dropped the page's query | `useAdminSignInForm.js` |
| 2 | F26-2 | A user already signed in as authorized staff is redirected to an allowed admin page after the page checks access | R8 | `return_navigation.test.jsx` — F26-2: a user already signed in as staff is redirected to an admin page after the access check | The signed-in check did not navigate | `useAdminSignInForm.js` |
| 3 | F26-2, Section 4.2 | When the already-signed-in access check fails for a server reason, the page reports the failure, not a staff-access denial, and opens no admin page | R13 | `validation_and_failures.test.jsx` — F26-2: a failed access check for a signed-in user reports the failure, not a denial | The signed-in check reported every failure as no staff access | `useAdminSignInForm.js` |
| 4 | F26-3 | A signed-in player who opens an admin page arrives here with a clear staff-access error | R7, R14 | `access_denial.test.jsx` — F26-3: a signed-in player who opens an admin page arrives with the staff-access error | The admin guard let a refused account through | `RouteGuards.jsx` |
| 5 | F26-3 | Arriving after an admin access denial shows no protected workspace content | R7 | `access_denial.test.jsx` — F26-3: arriving after an access denial shows no protected workspace content | The admin guard let a refused account through | `RouteGuards.jsx` |
| 6 | F26-4 | An invalid email shows "Enter a valid email." on the email field and does not sign in | R1, R13 | `validation_and_failures.test.jsx` — F26-4: an invalid email is reported on the email field and does not sign in | The email check was skipped | `useAdminSignInForm.js` |
| 7 | F26-4 | An empty password shows "Enter your password." on the password field and does not sign in | R1, R13 | `validation_and_failures.test.jsx` — F26-4: an empty password is reported on the password field and does not sign in | The password check was skipped | `useAdminSignInForm.js` |
| 8 | F26-4 | Incorrect credentials show "Email or password is incorrect." and do not open the workspace | R1, R13 | `validation_and_failures.test.jsx` — F26-4: incorrect credentials are reported and the workspace does not open | Every failure showed the staff-access error | `useAdminSignInForm.js` |
| 9 | F26-5, Section 4.1 | A valid player account is denied staff access with the staff-access error and no admin page opens | R9, R10 | `access_denial.test.jsx` — F26-5: a valid player account is denied with the staff-access error and no admin page opens | A 403 refusal was not treated as a denial | `useAdminSignInForm.js` |
| 10 | F26-5, Section 4.1 | A suspended staff account is denied staff access with the staff-access error and no admin page opens | R10 | `access_denial.test.jsx` — F26-5: a suspended staff account is denied with the staff-access error and no admin page opens | A 403 refusal was not treated as a denial | `useAdminSignInForm.js` |
| 11 | F26-5, Section 4.1 | A staff account pending deletion is denied staff access with the staff-access error and no admin page opens | R10 | `access_denial.test.jsx` — F26-5: a staff account pending deletion is denied with the staff-access error and no admin page opens | A 404 refusal was not treated as a denial | `useAdminSignInForm.js` |
| 12 | F26-5, Section 4.1 | An unverified staff account is denied staff access with the staff-access error and no admin page opens | R10 | `access_denial.test.jsx` — F26-5: an unverified staff account is denied with the staff-access error and no admin page opens | A 403 refusal was not treated as a denial | `useAdminSignInForm.js` |
| 13 | F26-6 | A non-admin return destination is ignored and the user goes to the permitted fallback | R6, R12 | `return_navigation.test.jsx` — F26-6: a non-admin return destination is ignored for the fallback | Any saved destination was used | `useAdminSignInForm.js` |
| 14 | F26-6 | The sign-in page as a return destination is ignored and the user goes to the permitted fallback | R6, R12 | `return_navigation.test.jsx` — F26-6: the sign-in page as a return destination is ignored for the fallback | Any saved destination was used and the signed-in check did not navigate | `useAdminSignInForm.js` |
| 15 | F26-6 | An admin address that is not a real admin page is ignored and the user goes to the permitted fallback | R6, R12 | `return_navigation.test.jsx` — F26-6: an admin address that is not a real admin page is ignored for the fallback | Restored the navigation-section check | `adminWorkspaceData.js` |
| 16 | F26-7 | When the access check fails for a server reason after sign-in, the form reports the failure, no admin page opens, and the form can be submitted again | R3, R13 | `validation_and_failures.test.jsx` — F26-7: a failed access check after sign-in is reported and the form can be submitted again | A failed check after sign-in showed the staff-access error | `useAdminSignInForm.js` |
| 17 | F26-7 | When the connection fails after sign-in, the form reports the connection problem, no admin page opens, and the form can be submitted again | R3, R13 | `validation_and_failures.test.jsx` — F26-7: a connection failure after sign-in is reported and the form can be submitted again | A failure without a status was treated as a denial | `useAdminSignInForm.js` |
| 18 | F26-8 | After directly requesting Financial Outcome Detail, sign-in opens that detail page | R4, R5 | `return_navigation.test.jsx` — F26-8: a direct request for Financial Outcome Detail opens that page after sign-in | Restored the navigation-section check | `adminWorkspaceData.js` |
| 19 | Section 3.1 | The password visibility control shows and hides the password | R1 | `form_controls.test.jsx` — F26 Section 3.1: the password visibility control shows and hides the password | The password field stayed hidden | `SignInForm.jsx` |
| 20 | Section 3.1 | Forgot? opens the shared Forgot Password page | R2 | `form_controls.test.jsx` — F26 Section 3.1: Forgot? opens the shared Forgot Password page | Forgot? linked to Sign In | `SignInForm.jsx` |
| 21 | Section 4.1 | The page offers no Google sign-in and no account creation | R11 | `form_controls.test.jsx` — F26 Section 4.1: the page offers no Google sign-in and no account creation | Added a Google sign-in button | `AdminSignInPage.jsx` |
| 22 | F26-9, Section 4.2 | After requesting an admin record page, sign-in opens that requested page and Admin Sign In shows no record content | R4 | `return_navigation.test.jsx` — F26-9: a requested record page opens after sign-in and Admin Sign In loads no record | Payment Detail was left out of the real admin pages | `adminWorkspaceData.js` |
| 23 | Section 3.1 | A fresh sign-in runs one current access check, and that check decides the result | R3 | `return_navigation.test.jsx` — F26 Section 3.1: a fresh sign-in runs one access check, which decides the result | The signed-in check also ran during a fresh sign-in | `useAdminSignInForm.js` |

## 3. Work to do

None. All work is done.

## Blocked

- **Administrator TOTP (Section 6):** the spec requires the TOTP sign-in step to be defined in the spec and verified before this pass can be completed. Its setup is deferred, so this pass merges as "(items left)".
