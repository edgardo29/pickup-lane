# Pickup Lane Follow-ups

Outstanding work found during feature passes. The Feature Pass Workflow
(`docs/production-readiness/feature-pages/feature-pass-workflow.md`) says how
each pass reads, adds to, and removes entries from this file.

## Deferred Feature Pass Work

Approved deferrals: required work a pass left incomplete because it depends on
another pass. Each entry names the affected pass, the pass or passes that
resolve the dependency, and the remaining work. The affected pass's Feature
Pass Plan (under `docs/production-readiness/feature-pages/feature-pass-plans/`)
has the details in its Blocked section.

- **F16 Game Details** (completion log: items left). Resolved by: Community
  Game Detail (F33) and User Detail (F40), which add the staff action that
  removes a suspended community host. Remaining: scenario 28 (staff remove a
  suspended community host, cancelling the game and notifying players),
  backend rows 2.1-72 and 2.1-73. See `F16-game-details-plan.md`, Blocked.
- **F26 Admin Sign In** (completion log: items left). Resolved by: the pass
  that sets up administrator TOTP (System Architecture §2.3; Production Launch
  P10.R06). Remaining: define the TOTP sign-in step in the F26 specification
  (its Section 6) and verify it. See `F26-admin-sign-in-plan.md`, Blocked.
- **F27 Admin Action Log** (completion log: items left). Resolved by: User
  Detail (F40), which adds administrator access grants and revocations and
  deletion-failure resolutions. Remaining: scenario 20 (each completed change
  appears in the log with its actor, affected account, decision or access
  change, reason, and time; a rejected change does not), rows 2.1-35 to
  2.1-37. See `F27-admin-action-log-plan.md`, Blocked.
- **F30 Official Game Manage** (completion log: items left). Resolved by: User
  Detail (F40), which must remove the `future_official_host` suspension
  blocker in
  `backend/services/admin_user_account_service.py` (User Detail Sections 3.5
  and 3.12; scenario 18). Remaining: write F30 backend row 154 and set R9 to Yes.
  See `F30-official-game-manage-plan.md`, Blocked.

## General Follow-ups

Issues, cleanup items, and product questions that should not block the current
branch.

- Page specifications on the earlier layout: every specification except F04,
  F30, F33, F40, and F50 still uses the earlier layout (requirements in
  Sections 3 and 4, scenarios in Section 5), and the plans of F05 to F29 and
  F32 still use markdown tables. Each pass converts its own specification and
  plan to the current templates, following every template instruction, and
  in the same pass updates every plan, specification, test marker and name,
  code comment, and follow-up that cites the converted specification's
  section or scenario numbers. The Feature Pass Workflow has no step for
  that update yet; add one.
- F04 Cancellation & Refunds Policy pass (its Open Items): the policy page
  text does not yet state the request to leave after changed official-game
  details, organizer-provided cancellation and refund terms, or that payment
  disputes and refunds remain between players and the organizer
  (`frontend/src/features/legal/legalPolicies.js:64-75`); the wording also
  awaits final legal review.
- F02 Terms of Service and F03 Privacy Policy passes (their Open Items): the
  final legal language of both pages awaits legal review
  (`frontend/src/features/legal/legalPolicies.js:28-29` and `:52-53`).
- F33 Community Game Detail pass (its Open Items): the **Remove suspended
  host** action is not built (`backend/routes/admin_community_routes.py`). F16
  scenario 28 waits on it (see F16 above). Scenario 24's example, a message
  "its sender deleted", describes something players cannot do (only staff
  remove messages); drop the example and keep the scenario as a removed
  message that staff did not remove.
- F40 User Detail pass (its Open Items):
  - suspension still refuses a user who hosts a future official game
    (`backend/services/admin_user_account_service.py:147-148`); F30 R9 waits
    on it (see F30 above);
  - decide how the platform owner's or an authorized administrator's
    access-management authority is represented; today any administrator who
    recently confirmed their identity can change another account's
    administrator access (`backend/routes/admin_user_routes.py:185-201`);
  - the account-deletion follow-up is not built: User Detail shows no partial
    deletion failure and offers no way to mark one reviewed or resolved; F27
    scenario 20 waits on it (see F27 above).
- Next pass after F29: add the venue picker to Create Game (F14) and Edit
  Game (F18), so community hosts search saved venues before entering a new
  one. F29 builds the saved-venue search and the picker as reusable pieces for
  this. Community hosts will likely create most venues, so this is the main
  guard against duplicates. Needs F14 and F18 spec updates first.
- Future feature: venue management for staff, to edit, approve, reject, and
  deactivate venues and merge duplicate venue records (move their games and
  photos to one venue and retire the other). Venue search reduces duplicates
  but does not prevent them, and today a conflicting match only gives a
  "needs staff review" error. Needs its own page specification.
- Production launch passes: the server answers invalid input with 400 in many
  places where `backend-structure.md` calls for 422. Change it consistently
  across the API, as a contract change for every caller.
- Create an environment configuration guide later, comparing development,
  staging, and production. List each setting, its value or required mode in
  each environment, and where to configure it; link existing setup docs.
  Cover app/API URLs, Firebase email action URLs and authorized domains,
  databases, Stripe mode and webhooks, App Check, CORS and allowed hosts,
  email, file storage, and monitoring. Include replacing the current local
  Firebase email action URL with the deployed app's HTTPS URL.
- Do final visual QA on admin workflows at desktop, sidebar-mid, tablet, and
  phone widths.
- UI polish pass (one pass, checked in real Firefox and Chrome at desktop,
  tablet, and phone widths; page tests cannot see either item):
  - Date inputs show two calendar icons in Firefox (the browser's and the
    app's) and one in Chrome. Remove the app's own icon and keep the browser's,
    in every form with a date input (Create and Edit Game, Create Sub Post,
    admin forms) at once.
  - Check review and live-preview layouts, including Create and Edit Game's
    Review step and preview, with long real venue names, addresses, notes, and
    player-facing copy, and fix any text that overflows or wraps badly.
- Revisit frontend bundle polish after first deployment only if initial load
  feels slow. Vite builds pass, but warn about chunks over 500 kB. Likely first
  fix is lazy-loading the admin route group in
  `frontend/src/routes/AppRoutes.jsx`.
- Revisit local game seed scripts. `seed_demo_browse` is stale against the
  current official-game rule that official games must store `minimum_age` as
  null; `seed_portfolio_browse` already follows that rule. Decide whether to
  update, retire, or rename the older demo browse seed so the correct game seed
  is obvious.
- Remove the demo payment blockers before enabling paid official game checkout
  publicly. Current flags are `ENABLE_STRIPE_PAYMENTS=true` for the backend and
  `VITE_ENABLE_STRIPE_PAYMENTS=true` for the frontend. Cleanup needs to recheck
  backend Stripe gating in `stripe_service.py`, official checkout payment
  intents, saved-card setup/sync, frontend Stripe loading, Browse checkout UI,
  Profile Payment Methods setup, webhook processing, and paid-game join behavior
  end to end.
- Keep local portfolio seed scripts and venue image source assets out of Git;
  they are ignored locally through `.git/info/exclude` for now.
- Clean up unused Need a Sub `payment_note` plumbing if it remains outside the
  product flow. The backend model/schema/migration expose it, but the current
  frontend always sends `payment_note: null` and there is no visible input.
- Tighten the Need a Sub My Games card response projection. The current
  endpoint reuses `SubPostPublicRead`, which includes extra public-list counts
  such as `pending_count` and `sub_waitlist_count`; My Games only needs the
  confirmed count and card-specific fields. This is API contract cleanup, not a
  My Games eligibility bug.
- Revisit Community Game "Flag for review" behavior. It currently only creates
  an internal `community_game_review_required` support flag and does not change
  public visibility, joining, host controls, or user-facing game state. Decide
  whether this should be renamed as an internal follow-up action or become a
  real moderation hold such as hiding the game, blocking joins, or requiring
  resolution before normal player access.
- Revisit Community Game "Hide payment info" behavior with the public game
  detail UI. It currently redacts `payment_methods_snapshot`, but game details
  only show those methods in the optional Host Payment block when methods exist;
  `payment_instructions_snapshot` is sent as `null` from create/edit and is not
  rendered. Decide whether this feature should be redesigned, removed, or tied
  to a clearer player-facing payment-info surface.
- Revisit Admin Review Case target scope before more UI polish. The current
  review model supports generic targets like users, payments, financial
  outcomes, and system failures, but the current moderation product flow is only
  for Need a Sub posts and Community Games. Re-inspect backend/model/service/UI
  usage, decide what is current-product, future-only, or stale, and prevent
  future-only generic target types from leaking into the Review Cases card UI as
  if they are normal admin workflows.
- Decide where operational support flags belong after removing Support Records
  from Admin User Detail. Do not re-add them to the user detail page unless
  there is a concrete admin workflow for viewing or resolving those flags.
- Revisit Browse Games time-divider visual hierarchy in final UI polish. Dense
  game lists can make time headers feel a little lost, but the attempted thin,
  flat line-style header looked worse and should not be reused. Keep any future
  pass subtle, neutral, and aligned with the existing app surface language.
- Add to the final Terms of Service an age and accuracy clause: the user
  confirms they are 18 or older and that the information they submit,
  including their birthday, is true. Terms wording is still pending legal
  review (Terms of Service spec, Section 6), and Create Account opens the same
  terms.
- Decide in the F05 Create Account pass the two choices P07.R05 requires before
  the 18+ age check is built: which time zone's calendar date counts, and when
  a February 29 birthday reaches 18 in a non-leap year.
- Add behavior tests for the venue image `CHECK` constraints in the venue images
  feature pass. The migration schema check does not compare `CHECK`
  constraints.
- After the ruff formatting commit lands, add its commit ID to
  `.git-blame-ignore-revs`.
- Resume Playwright learning hands-on. Setup is done: the test is in
  `frontend/e2e/`, and `pw`, `pwb`, `pwui` run the npm `test:e2e`
  scripts.
- Review the payment, refund, and payment-event routes against P13.R22 in the
  payments (B5) pass. Generic payment/refund create and edit routes and
  payment-event creation already return 410. Check that the remaining reads are
  appropriately scoped, the retained payment-event repair changes only
  approved fields, and no generic delete route is available. P13.R22 bars
  generic client-writable routes for arbitrary creation, reading, updating,
  or deletion of these records.
- In the payments (B5) pass, give the shared `stripe` test fixture in
  `backend/tests/conftest.py` refund support: switch refunds on and fake
  Stripe's refund answers. Today a queued refund in a test stops at the
  "not configured" check before reaching Stripe. F16's
  `test_leave_returns.py` switches refunds on for itself
  (`stripe_answers_the_refund`) to test declined and completed refunds.
- Remove `get_decoded_firebase_token` and
  `get_current_app_user_from_authorization` from
  `backend/services/auth_service.py` in the auth pass if they still have no
  callers. Both check the token outside the shared login check.
- Deploy day (A23): once the API domain is connected on Render, switch off
  the `onrender.com` address (Settings → Custom Domains). Then check once on
  staging that made-up forwarding headers (`X-Forwarded-For`,
  `X-Forwarded-Proto`, `X-Forwarded-Host`) are ignored, `CF-Connecting-IP`
  carries the real address, and the start command does not set uvicorn to
  trust forwarding headers from every address.
- When the production launch passes start, change the launch docs' pass IDs
  from `P` to `PL` (Production Launch) to match the branch names in
  `production-launch-pass-workflow.md`, e.g. `P06` to `PL06` and `P06.R03` to
  `PL06.R03`, including the `p06-r03` link anchors and every reference to them.
- Replace the placeholder help address on Game Details. The "Questions? Visit
  Help Center" button in
  `frontend/src/pages/browse-games/GameDetailsMainColumn.jsx` and
  `GameDetailsSidebarInfo.jsx` emails
  `support@pickuplane.local`, which does not exist. Swap in the real support
  email or Help Center page before real users see the site.
- Update permanent docs after each UI flow settles.
- Sign In pass (F07): F20 changed where a visitor goes after signing in. An
  unfinished profile now goes to Finish Profile first, carrying any saved
  destination, from Sign In, Create Account, and the signed-in route guard; a
  signed-in visitor with an unfinished profile who opens Sign In or Create
  Account now goes to Finish Profile (Sign In scenario 9). F20's tests cover
  only sign-ins with a saved destination. Test the paths without one in the
  Sign In pass: a finished account goes to game discovery, an unfinished one
  to Finish Profile.
- Production launch passes: signed-out API requests get 401 without the
  `WWW-Authenticate` challenge `backend-structure.md` requires for 401
  responses. Found in F21 Gate C.
- Need a Sub browse pass (F20): three Need a Sub browse test files start the
  real Firebase setup, so they fail to load without `frontend/.env.local`
  (for example in a fresh worktree). Give them a fake Firebase so they run
  without real settings. Found in F21 Gate C.
- Test folder name clash: F22 (`F22-need-a-sub-post-detail-spec.md`) and F35
  (`F35-need-a-sub-post-detail-spec.md`) both map to the test folder
  `pages/need_a_sub_post_detail/` under the testing standards' naming rule.
  Pick a distinct folder name for F35 (for example `admin_need_a_sub_post_detail`)
  and note it in both testing standards before the F35 pass writes tests.
- Shared test setup: the `stripe` fixture in `backend/tests/conftest.py` replaces
  `verify_saved_payment_method_with_stripe` with a no-op, so tests that use it
  never exercise the check that asks Stripe whether a saved card is still
  linked and unexpired (it marks a card detached or expired and refuses it).
  Payment Methods and Game Checkout turn the real check back on locally.
  Publish-fee tests still bypass it; decide whether the shared fixture should
  keep the real check and register cards with the fake instead.
- Production Launch Pass 04 (P04.R02–R03): review the two startup-settings
  tests currently in `backend/tests/pages/browse_games/test_load_more_cursor.py`:
  `test_production_accepts_an_independent_signing_secret` and
  `test_production_rejects_a_missing_or_reused_signing_secret`. They check
  `CURSOR_SIGNING_SECRET` configuration, not Browse page behavior. Place them
  with shared settings coverage during that pass. Leave them unchanged during
  F15; its three Browse cursor-rejection checks stay with F15.
- Fix the flaky F11 frontend test `F11-1: verification reloads Firebase and
  updates the current app account` in
  `frontend/tests/pages/email_verification/link_outcomes.test.jsx`. It checks
  the updated account right after the "Email verified" heading appears and
  sometimes reads it before the update lands (failed 1 of 3 runs on a clean
  `develop`). Wait for the account update instead.
- Fix the failing Sign In (F07) backend test
  `test_suspension_notice_is_own_linked_notice_not_inbox_or_staff_reason[older_only]`
  in `backend/tests/pages/sign_in/test_suspension.py`. Its setup changes an
  existing staff action's `created_at`, which the database refuses ("admin
  audit rows are immutable"). It fails the same way on a clean `develop`.
  Build that older action with its time when it is created instead of
  editing it afterwards. It has failed since F07 merged: the database rule
  predates F07, and the `older_only` case was added in the F07 commit. Also
  correct F07 plan row 5, which records this test as passing and verified,
  and redo its failure check once the test passes. Found in F14 Gate C;
  confirmed again in F16.
- Fix the flaky Sign In (F07) frontend test `F07-1, F07-3, F07-9: a supported
  destination keeps its query` in
  `frontend/tests/pages/sign_in/return_navigation.test.jsx`. It failed once
  (1 of 3 runs) in a combined frontend run during F16 and passed alone. Make
  it wait for the page to settle instead. Found in F16 Gate C.
- Correct `docs/coding-standards/backend-testing.md` Section 6 ("`db` or
  `committed_db`"). It says the admin audit log's own session joins the
  test's transaction under `db`. A sensitive view's audit row (for example,
  opening an official game's bookings) is saved inside the request's own
  savepoint, so it is undone when the request ends and a later request in the
  same test cannot see it. Say that tests which read a sensitive view's audit
  row use `committed_db`, as the three F27 sensitive-view tests in
  `backend/tests/pages/admin_action_log/` do. Found in F27 Gate C.
- No reachable workflow records a failed staff action today: official game
  cancellation and player removal both mark their credit money issues for a
  re-run of the original workflow, so the staff credit retry is refused before
  its failure branch (`retry_money_issue_credit`, outcome failed) can run.
  Decide whether staff should be able to retry those credits, or remove the
  unreachable branch. Found in F27 Gate C.
- Correct the Admin Action Log (F27) frontend test kit's made-up server error.
  `frontend/tests/pages/admin_action_log/adminActionLogTestKit.jsx` fakes an
  unexpected failure (500) with the detail "Something went wrong. Please try
  again.", but the server sends the detail "An unexpected error occurred."
  (`GENERIC_UNEXPECTED_DETAIL`), which is the text the page shows. Update
  `UNEXPECTED` and redo the failure checks of the tests that use it. Found in
  F28 Gate C.
- The page tabs use `role="tablist"` and `role="tab"` without the arrow-key
  movement and tab panels those roles promise (shared `AppTabs` and ten admin
  and player pages, including Official Games). Either add arrow-key movement
  and tab panels once in a shared tab component, or use plain buttons with
  `aria-pressed`. Found in F28 Gate C.
- F31 Edit Official Game pass: Edit Official Game Section 4.1 limits an
  edited start to at most 30 days ahead in the game's local calendar. The edit
  form checks it (it shares Create Official Game's game step), but the backend
  update does not; add the check F29 added to creation
  (`require_official_start_within_schedule_window` in
  `backend/services/game_rules.py`) to the update. Found in F28 Gate D.
- F31 Edit Official Game pass: no workflow moves a game out of active after
  it ends, official or community: nothing sets a game to completed or expired.
  Past games stay in the Active or Full tabs of Official Games (F28) and
  Community Games (F32), and the Completed and Expired tabs stay empty.
  Decide in a spec when a game becomes Completed or Expired, then add the step
  that moves it. Found in F32 Gate B. Also decide what happens
  to a request to leave that is still waiting then: once the game is
  not active, staff can neither process it nor, while the player's booking is
  still confirmed, close it (F30 Section 3.6). Found in F30 Gate B.
  Until a workflow sets these statuses (`removed` on an official game too),
  F30's tests for completed, expired and removed games save the status by hand
  and carry the comment "State set by hand: no app workflow reaches it yet".
  When the workflow exists, reach those statuses through it and drop the
  comment.
- After F29 merges, point the Official Games (F28) state-name search at the
  shared list in `backend/services/us_state_rules.py` (added by F32) and remove
  `US_STATE_NAMES_BY_CODE` and `find_state_codes_by_name` from
  `backend/services/official_game_query_service.py`. F32 left the official
  games code alone while F29 was changing it. Found in F32 Gate C.
- Production launch (P05.R17): the staff saved-venue search (F29) returns at
  most 8 venues, ordered by closeness with no index behind it. Neither the cap
  nor an index comes from a requirement yet; choose them with the other page
  sizes and indexes P05.R17 sets. Found in F29 Gate D.
- F31 Edit Official Game pass: the update request accepts a title of any
  length, though the title column holds 150 characters, so a longer title
  fails to save with a server error instead of a validation error. The edit
  page now sends a title that fits (venue name shortened so the format fits,
  as Create Official Game does); limit the request too. Found in F29 Gate D.
- F31 Edit Official Game pass: a time edit must not make the game overlap
  another official game its host hosts (F31 Section 4.8). Call the shared
  overlap check F30 builds, which locks the game, then the host's account,
  then checks, so an edit and a host assignment at the same moment cannot both
  pass. Found in F30 Gate B.
- Separate pass: stop a player from holding confirmed spots in two
  overlapping games. Covers joining and checkout (F16, F17), waitlist
  promotion, staff adds (F30), and whether community games count. Needs spec
  updates in each owning page first. Found in F30 Gate B.
- Account deletion (Delete Account and User Detail F40 passes): deleting an
  account locks the user row first and then the games the person hosts or
  plays in (`backend/services/account_deletion_service.py`). Official-game
  host assignment, and later Edit Official Game time edits, lock the game
  first and the host's account second (F30 Section 3.4). A deletion and a host
  assignment for the same person at the same moment can deadlock; PostgreSQL
  stops one with an error and no data goes wrong. Lock the person's future
  games before the user row in account deletion. Found in F30 Gate C.
- Shared start-time rule (defect): `require_game_not_started` in
  `backend/services/game_rules.py` answers 400 by default when a game has
  started, but `backend-structure.md` (Error Status Codes) makes a state
  conflict 409. Official Game Manage passes 409; game edits, community game
  edits, and community host cancellation (also `validate_game_cancellation_request`
  in `game_cancellation_service.py`, which answers 400 for inactive
  games) still use 400. Change them in one pass that re-checks each
  caller's tests, then drop the optional status argument.
- Production launch (P05.R20): the clean-rebuild commands in
  `docs/coding-standards/database.md` (`dropdb`, `createdb`, then Alembic)
  do not first check which database they point at. Add the target identity
  check P05.R20 requires before changing data, keeping the test runner's
  existing safeguards.
- `docs/production-readiness/system-architecture.md` Section 4.1 (CI
  paragraph) says CI runs "using a temporary test database", but CI runs only
  lint, format, build, and Gitleaks, not tests. Reword it as the planned
  design ("CI is designed to run ...") or leave it until CI runs the tests.
- F31 Edit Official Game pass: the general game edit (staff
  `PATCH /games/{id}`, `update_game_workflow` in
  `backend/services/game_service.py`) also accepts official games but skips
  two of Edit Official Game's safeguards: it can lower total spots below the
  roster count, and it leaves checkouts in progress open after a time, price,
  or spots change (F31 scenarios 3, 7, and 17). No page calls it. Add both
  checks or refuse official games there. Found in F30 Gate B.
- Credits (F48) pass: staff can issue game credit for a booking that was
  already refunded or had its credit restored. The limit
  (`get_remaining_eligible_credit_amount` in
  `backend/services/game_credit_admin_service.py`) subtracts only earlier game
  credits. Decide in the F48 specification whether refunds and restored credit
  count too, then fix the limit. Found in F30 Gate B.
- Game Details (F16) pass: anyone with a link can open a finished, cancelled,
  or expired game's page, with no time limit. Decide in the F16 specification
  whether players lose access to old games after a set time, while
  administrators keep it. Found in F30 Gate C.
- Fix two unreliable Finish Profile (F06) frontend tests in
  `frontend/tests/pages/finish_profile/completion_and_navigation.test.jsx`.
  The emoji-name case of `F06-1: email signup saves the entered profile`
  types two 100-character names one key at a time. It takes about 3 seconds
  alone and 13.6 seconds on a busy computer, and once passed the 15-second
  limit. The test after it, `F06-1: email completion uses its destination
  (undefined)`, failed in the same run, probably because the first was still
  going. Paste the long names instead of typing them. Found in F30 Gate E.
