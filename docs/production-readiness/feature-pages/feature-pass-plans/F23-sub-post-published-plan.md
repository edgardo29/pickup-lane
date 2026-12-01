# F23 — Sub Post Published Feature Pass Plan

**Page specification:** `docs/production-readiness/feature-pages/pages/player-facing/F23-sub-post-published-spec.md`

**Endpoints:** `GET /need-a-sub/posts/{sub_post_id}`.

## 1. Page requirements

| # | Spec section | Requirement | In the code? | What's missing |
|---|---|---|---|---|
| R1 | 4.2, scenario 4; F22 4.1 | Sign-in before private publication content | Yes | — |
| R2 | 3.1, 4.1, scenarios 1, 3, 6 | Success requires the signed-in owner's matching publication context | Yes | — |
| R3 | 3.1, scenario 1 | Success heading and truthful date, time, location, and filled/needed summary | Yes | — |
| R4 | 3.1, scenario 2 | View Post opens the created post | Yes | — |
| R5 | 3.1, scenario 2 | Back returns to Need a Sub | Yes | — |
| R6 | 4.1, scenario 2; backend-structure.md Resources, Paths, And Methods | Informational page without new posts, requests, or availability changes | Yes | — |
| R7 | 3.1, 4.1–4.2, scenarios 3, 6 | Direct or refreshed visits open readable detail without claiming publication | Yes | — |
| R8 | 4.2, scenario 6; F22 4.1 | Unavailable posts show no private summary or publication success | Yes | — |
| R9 | 4.2, scenario 5; frontend-standards.md 6, 9 | Announced loading and load-error states without invented summary | Yes | — |
| R10 | 4.2; frontend-standards.md 2, 4, 6, 8 | Account and post changes discard obsolete navigation and private content | Yes | — |
| R11 | 4.3, scenario 7; F21 4.1; F22 4.5 | Market date and time independent of the device time zone | Yes | — |

## 2. Test scenarios

One row per specified case from Sections 3–5 of the page specification.

- **Test #**: the row's number in its table.
- **Scenario**: the page's Section 5 scenario, written as the tests tag it (`F23-1` is scenario 1); "Section 4.1" names a spec rule the result also comes from.
- **Expected result**: the spec's own words for the part this test proves.
- **Requirements**: the Section 1 requirements the test proves.
- **Failure check** and **File broken**: the temporary break that made the test fail, and the file it was made in.

### 2.1 Backend tests

| Test # | Scenario | Expected result | Requirements | Test | Failure check | File broken |
|---|---|---|---|---|---|---|
| 1 | F23-3, F23-6, Section 4.2; F22 4.1 | An available post returns its real summary data to a permitted signed-in viewer with 200, without changing posts, requests, availability, or background work. | R3, R6 | `test_readable_post_returns_real_summary_without_business_changes` | Returned an incorrect location in the post summary | sub_post_routes.py |
| 2 | F23-6, Section 4.2; F22 4.1 | A missing, staff-hidden, cancelled, removed, or otherwise inaccessible post returns 404 without private detail or business changes. | R6, R8 | `test_inaccessible_post_returns_404_without_detail_or_business_changes` | Returned private post detail without checking the requested post or its visibility | sub_post_routes.py |
| 3 | F23-4, Section 4.2; F22 4.1 | A signed-out read of a publicly available post returns only its public summary with 200, never private address, notes, or owner information, and changes no business state. | R1, R6 | `test_signed_out_read_contains_only_public_summary_and_changes_nothing` | Returned private fields to a signed-out viewer | sub_post_routes.py |
| 4 | F23-5, Section 4.2 | Firebase authentication unavailability returns 503 with the safe authentication-unavailable message and no business changes. | R6, R9 | `test_firebase_unavailability_returns_safe_503_and_changes_nothing` | Returned 401 instead of 503 when Firebase was unavailable | auth_service.py |


### 2.2 Frontend tests

| Test # | Scenario | Expected result | Requirements | Test | Failure check | File broken |
|---|---|---|---|---|---|---|
| 1 | F23-1, Section 4.1 | The success page opens for the created post with a success heading only when the signed-in owner has matching successful publication context. | R2, R3 | `F23-1: matching %s owner with verified email %s sees publication success` | Replaced the success heading with incorrect text | NeedASubPublishSuccessPage.jsx |
| 2 | F23-1, F23-7, Section 4.3 | The success summary shows the created post's game date in the market time zone, including on a device using another time zone. | R3, R11 | `F23-1, F23-7: the game date stays in Chicago on a %s device` | Replaced the displayed game date with incorrect text | NeedASubPublishSuccessPage.jsx |
| 3 | F23-1, F23-7, Section 4.3 | The success summary shows the created post's start and end times in the market time zone, including on a device using another time zone. | R3, R11 | `F23-1, F23-7: the game times stay in Chicago on a %s device` | Replaced the displayed game times with incorrect text | NeedASubPublishSuccessPage.jsx |
| 4 | F23-1 | The success summary shows the created post's real location. | R3 | `F23-1: the success summary shows the created location` | Replaced the displayed location with incorrect text | NeedASubPublishSuccessPage.jsx |
| 5 | F23-1 | The success summary shows the created post's real filled/needed count. | R3 | `F23-1: the success summary shows the created filled and needed count` | Replaced the displayed filled/needed count with incorrect text | NeedASubPublishSuccessPage.jsx |
| 6 | F23-2 | View Post opens that post's detail. | R4 | `F23-2: View Post opens the created post detail` | Sent View Post to a different post | NeedASubPublishSuccessPage.jsx |
| 7 | F23-2 | Back to Need a Sub returns to browse without creating another post. | R5, R6 | `F23-2: Back to Need a Sub opens browse without another publication` | Sent Back to Need a Sub to post detail instead | NeedASubPublishSuccessPage.jsx |
| 8 | F23-2, Section 4.1 | Viewing the publication page does not create another post, accept requests, or change availability. | R6 | `F23-2: %s publication viewing makes no business changes` | Sent another create-post request while viewing the page | NeedASubPublishSuccessPage.jsx |
| 9 | F23-3, Section 4.1 | A direct visit or refresh without successful publication context redirects an available post to Post Detail without claiming publication success. | R2, R7 | `F23-3: direct publication visits open normal post detail without success` | Sent the publication destination to a different post | NeedASubPublishSuccessPage.jsx |
| 10 | F23-4, Section 4.2 | A signed-out visitor is directed to Sign In before private success content is shown, even if old publication context remains in route state. | R1, R2 | `F23-4: signed-out visits with old context %s go to sign in without private content` | Removed the publication route sign-in guard | AppRoutes.jsx |
| 11 | F23-5, Section 4.2 | A failed direct-visit load shows a load error without publication success or an invented post summary. | R9 | `F23-5: failed publication detail load shows error without success` | Replaced Firebase failure feedback with incorrect text | NeedASubPublishSuccessPage.jsx |
| 12 | F23-6, Section 4.2; F22 4.1 | An unavailable post shows an unavailable state without private details, a View Post action, or publication success. | R8 | `F23-6: unavailable publication destination with status %s (%s), context %s claims no success` | Treated unavailable responses as ordinary load errors | NeedASubPublishSuccessPage.jsx |
| 13 | F23-6, Section 4.1 | Publication context for another owner or a different post is not trusted; an available destination opens in Post Detail without claiming publication. | R2, R7 | `F23-6: mismatched %s publication context is not trusted` | Failed before the change | — |
| 14 | F23-6, Section 4.1; F22 4.1 | An inactive or already-started post that remains readable opens in Post Detail rather than claiming a new publication. | R2, R7 | `F23-6: readable %s context opens detail without a publication claim` | Accepted inactive and already-started publication context | NeedASubPublishSuccessPage.jsx |
| 15 | F23-5, Section 4.2; frontend-standards.md 6, 9 | A pending post load announces loading and shows no invented summary or publication success before the outcome is known. | R9 | `F23-5: pending detail announces loading without an invented summary` | Removed the loading status announcement | NeedASubPublishSuccessPage.jsx |
| 16 | F23-5, Section 4.2; frontend-standards.md 4, 6 | Late loads or failures cannot navigate or disclose a previous account's or post's details, or replace the current result with an obsolete error. | R9, R10 | `F23-5: obsolete %s cannot replace the current unavailable result` | Retained the previous result component and allowed obsolete responses through | NeedASubPublishSuccessPage.jsx |
| 17 | F23-4, F23-6, Section 4.2; frontend-standards.md 2, 6, 8 | Changing the account or post, or signing out after success was visible, removes the previous private success summary before the new destination is shown. | R1, R2, R10 | `F23-4, F23-6: changing %s clears an already visible private success summary` | Skipped owner/post identity checks and the route sign-in guard | NeedASubPublishSuccessPage.jsx, AppRoutes.jsx |
| 18 | F23-6, Section 4.1; frontend-standards.md 2, 6 | Reopening publication context after game start, for the same post or another post, opens available Post Detail without claiming a new publication. | R2, R7, R10 | `F23-6: a new %s destination checks game start against its own opening time` | Failed before the change | — |

## 3. Work to do

None. All work is done.
