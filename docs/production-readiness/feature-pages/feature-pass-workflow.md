# Pickup Lane Feature Pass Workflow

Use this workflow to implement the product behavior defined by Pickup Lane's
54 Product & Functional Specifications. Each feature pass covers one page
specification and the shared behavior that page requires, whether the page's
functionality is new, partly built, or already exists. The workflow has five
gates: Gate A (read the documents), Gate B (plan), Gate C (implement and
verify), Gate D (review), and Gate E (publish and record completion).

The F01–F54 IDs in `docs/production-readiness/feature-pages/page-inventory.md`
give a preferred work order. An earlier ID is not automatically a prerequisite
for a later pass. When a page actually depends on another page's work, finish
that work first.

The page specifications define the required behavior and the scenarios that
must be verified. Each page's Feature Pass Plan records what the code already
does, which tests prove it, and what work remains. The plan never changes a
requirement; only a decision recorded through "Decided open questions" in
Gate B does.

Feature passes do not use production-readiness pass numbers, pass records,
the verification map, or
`docs/production-readiness/production-launch/production-launch-pass-completion-log.md`.
When feature work also satisfies a production-readiness requirement, the
production launch program keeps its own evidence and makes its own completion
decision.

**Terms.** This workflow uses these terms with one meaning each:

- **Page specification:** the selected page's Product & Functional
  Specification under `docs/production-readiness/feature-pages/pages/`.
- **Specification requirement:** a rule in page specification Section 3
  (Functional Requirements), or a shared rule in another specification that
  the page relies on.
- **Specification scenario:** a numbered scenario in page specification
  Section 4 (Tests & Edge Cases), with its expected results.
- **Plan requirement:** a numbered row (R1, R2, …) in a Requirements table of
  the Feature Pass Plan, one for each specification requirement.
- **Test case:** a row in a Backend tests or Frontend tests table of the
  Feature Pass Plan. Each test case is one distinct expected result of one
  specification scenario. In this workflow, "row" means a test case unless
  another table is named.
- **Verification criteria:** a test case's Expected result column and the
  planned failures in its Failure check column, written in Gate B.
- **Test:** the automated test code that verifies one test case.
- **Work group:** a numbered group in Feature Pass Plan, Section 1 (Work
  groups), holding its own plan requirements, test cases, also-retest items,
  and work to do.
- **Failure verification:** the procedure in "Test failure verification" in
  Gate C, which shows that a test fails when the behavior it checks is wrong.
- **Verification results:** the Test and File broken entries Gate C records
  for each row and the PASS or FAIL Gate D gives each plan requirement and row.
- **Approved deferral:** a plan requirement or row that the user has
  explicitly approved leaving incomplete because it depends on another feature
  pass, recorded in Feature Pass Plan, Section 2 (Blocked) and in
  `docs/feature-notes/followups.md`.

## 1. Gate A — Read the documents

**Branch.** Before the pass's first file change, create its branch from
`develop`. Name it `feature/<page ID>-<page name>`, using the page
specification's file name without `-spec.md`. For example,
`F15-browse-games-spec.md` gives `feature/F15-browse-games`. Use one branch
and one pull request per page pass. The pull request targets `develop`;
merging `develop` into `main` is a separate step outside the pass.

Find the page's ID and page specification in
`docs/production-readiness/feature-pages/page-inventory.md`. The
specifications are under `docs/production-readiness/feature-pages/pages/`, in
`admin/` or `player-facing/`.

Read the complete page specification:

- Section 1 (Existing Route(s)) lists the page's routes.
- Section 2 (Purpose) explains why the page exists and who uses it.
- Section 3 (Functional Requirements) defines its required functionality and
  the established rules and decisions that govern it.
- Section 4 (Tests & Edge Cases) defines the specification scenarios and
  their expected results.
- Section 5 (Open Items to Resolve) lists unresolved decisions and missing
  content.

When the page specification refers to behavior defined in another
specification, read that section of the other specification too. Follow the
specification that defines the shared behavior; do not copy or reinterpret its
requirements.

Read these supporting documents when they apply to the page:

- `docs/production-readiness/system-architecture.md` for application
  structure and external services.
- `docs/production-readiness/database-architecture.md` for the intended
  database design.
- `docs/production-readiness/data-model-baseline.md` for the database
  structures currently in the repository.
- The coding, database, and testing standards under `docs/coding-standards/`
  that apply to the page.

Read `docs/feature-notes/followups.md` and identify the outstanding work
relevant to the selected pass: deferred work in its Deferred Feature Pass Work
section that this pass is responsible for, and general follow-ups that concern
the page. Tell the user which entries apply.

Existing code and tests show what is implemented now. They do not replace or
override the specifications.

If two of these documents conflict, identify the exact conflicting
requirements and stop the affected work until the user resolves the conflict.
Then follow "Decided open questions" in Gate B. Do not invent a decision.

## 2. Gate B — Check current behavior against the specification

Gate B compares the current application with the page specification and
produces the Feature Pass Plan. Gate B does not change code or tests.

**Inspect and plan one requirement at a time.** For each specification
requirement, including shared rules from other specifications that the page
relies on:

1. Identify all of its required behavior, conditions, restrictions, and
   exceptions, including required error and recovery behavior.
2. Apply the applicable techniques under "Test-case techniques" below.
3. Use the results to check whether the specification scenarios collectively
   cover all of that behavior, following "Scenario coverage" below.
4. Use the results to write the test cases needed to prove it, following
   "Test coverage" and "Verification criteria" below. Reuse a test case that
   also proves another requirement when it covers the same result; do not
   duplicate it.
5. Inspect the existing implementation and tests against the requirement and
   its test cases. Follow the page through the frontend, API, database,
   background work, and external services it uses. For access, money,
   capacity, privacy, status, and data integrity rules, check that the
   backend or database enforces the rule; hiding a control on the page does
   not enforce it. For these rules, also search the repository for other
   operations that can perform the same action or change the same data, such
   as an edit or update endpoint, a background job, or an admin operation, and
   check whether each one enforces the rule. Determine what each existing test
   actually proves.
6. Record in the Feature Pass Plan what is implemented, missing, incorrect,
   or blocked by an open question or another feature pass.

Complete the temporary analysis and record the resulting scenarios and test
cases as part of the requirement's assessment before moving to the next.

**Test-case techniques.** Base expected behavior on Section 3 of the
selected page specification, applicable shared functional requirements in
other page specifications, and applicable architecture requirements.

- **Interacting conditions.** When two or more conditions jointly affect a
  required outcome, construct a temporary decision table identifying the
  applicable combinations and their required outcomes.
- **Boundary-value analysis.** When a requirement defines a numerical limit
  or time cutoff, identify the required behavior immediately below, exactly
  at, and immediately above the boundary, using the precision the application
  supports. Do not manufacture impossible states.
- **State-transition analysis.** When a requirement defines a status change,
  identify the permitted starting statuses, required destination and
  intermediate statuses, prohibited transitions, and required recovery
  transitions.
- **Independent restriction testing.** When an operation has multiple
  independent restrictions, identify cases that violate each restriction
  individually while satisfying the remaining prerequisites.

Keep the analysis temporary. Do not combine unrelated conditions, generate
tests merely because a database column accepts additional values, introduce
behavior the specifications do not establish, duplicate existing test
coverage, or create permanent decision tables or additional planning
documents.

Keep code that already meets the specification. When pages share the same
rule, use one implementation for it; keep different rules in separate code.

**Open questions.** If the page specification does not decide something the
page needs, is unclear, or conflicts with another specification, stop the
affected work and bring the question to the user. Until the user decides,
list the question in Feature Pass Plan, Section 2 (Blocked). After the user
decides, follow "Decided open questions" below before changing the plan, code,
or tests.

**Follow-up work.** Include the follow-up work identified in Gate A that this
pass is responsible for in the Feature Pass Plan, as plan requirements, test
cases, and work-group work, so it is implemented and verified like the page's
own work.

**Dependencies on other passes.** When a plan requirement or test case depends
on another feature pass, decide whether to resolve the dependency in this pass
or defer it:

- If the dependency belongs to an already completed pass, correct the affected
  behavior in this pass when appropriate, as work-group work with its tests and
  also-retest items. Do not repeat the entire completed pass.
- If the dependency belongs to a future pass, assign the deferred work to that
  pass.

Defer required work only with the user's explicit approval. Record each
approved deferral in Feature Pass Plan, Section 2 (Blocked), in the form the
template gives, and in the Deferred Feature Pass Work section of
`docs/feature-notes/followups.md`: the affected pass, the pass or passes
responsible for resolving the dependency, and the remaining work, with a
reference to the Feature Pass Plan for details.

**Feature Pass Plan.** Read
`docs/production-readiness/feature-pages/feature-pass-planning-template.md`
in full, then save the page's Feature Pass Plan under
`docs/production-readiness/feature-pages/feature-pass-plans/`, named as the
template states. The plan summarizes the specification in short labels; it
does not copy it. It has two sections:

- **Section 1 (Work groups):** the work groups, each with these fields:
  - **Requirements:** the group's plan requirements, one for each
    specification requirement, with "In the code?" set from the inspection.
  - **Backend tests** and **Frontend tests:** the group's test cases, each
    naming its specification scenario and the plan requirements it helps
    prove, with its verification criteria.
  - **Also retest:** the group's also-retest items.
  - **Work to do:** the tasks still left for the group.
- **Section 2 (Blocked):** open questions and approved deferrals, with the
  plan requirements and test cases that approved deferrals keep out of the
  work groups.

Write the plan's tables in the template's HTML table form, keeping each
cell's style as shown, so they stay readable in every viewer.

Write the plan requirements and test cases as each requirement is assessed,
then organize the work groups after all requirements have been assessed.

**Scenario coverage.** For each requirement, the specification scenarios must
collectively cover all of its required behavior. When required
behavior is missing, add a scenario to page specification Section 4 (Tests &
Edge Cases), based on the requirement without changing it, before writing
its test cases. If writing the scenario needs a decision the specification
does not make, it is an open question.

**Test coverage.** The specification scenarios are the source of the test
cases. Each distinct expected result of a scenario, together with the
conditions it applies under, is one test case; a scenario with several
expected results has several test cases. Each test case names exactly one
specification scenario of the page, and any other pages whose shared
functionality it directly verifies, in the form the template gives. Every
specification scenario must be named by at least one test case. A test case in
an approved deferral still names its scenario. Engineering standards govern
how the behavior is built and tested but are not a source of scenarios: a
check a standard requires, such as paging a list or refusing invalid stored
data, belongs to the test cases of the scenario whose behavior it protects.

Place each test case in the table that matches where its expected result is
decided:

- **Backend tests table:** the result is decided
  by the server: what the API returns (status code, message, data), what is
  saved or left unchanged in the database, and any background work or
  external service call. A rule the server enforces, such as an access,
  money, capacity, privacy, status, or data integrity rule, is proved here.
- **Frontend tests table:** the result is decided
  by the page in the browser: what it shows, which controls are shown, hidden,
  or disabled, its validation before sending, the requests it sends, how it
  handles each API answer, and where it navigates.
- **Both tables:** the result depends on the server and the page together,
  for example the server rejects a request and the page shows the rejection
  message, or the server enforces a rule and the page also hides the control.
  Write one test case in each table. The backend test case proves the server's
  part and the frontend test case proves the page's part; together they cover
  the whole result. No end-to-end test is required. A frontend test alone
  never proves a backend or database safeguard.

Each test case is verified by exactly one test, and each test verifies
exactly one test case. A plan requirement is proved by all the test cases
that name it, taken together; one test case's test proves only that test
case. Every plan requirement must be named by at least one test case. Do not
add a test case whose expected result another test case already covers:
results that share the same logic and the same expected result are one test
case.

**Verification criteria.** Write Expected result and Failure check in plain
English for every test case.

- **Expected result** describes the conditions, the action, and what should
  happen. Include exact codes, messages, values, and side effects where they
  matter. Say what stays unchanged when that is part of the requirement.
- **Failure check** describes what to break so the test detects an incorrect
  result. To verify that credits are restored before cash refunds, for
  example, put the refund first and still perform both operations.

  Plan separate failures when the test verifies distinct required behaviors
  that can fail independently, such as separate operations, decisions,
  restrictions, or side effects. Checks or displayed fields within one
  behavior can share a representative planned failure. A game-card display
  test checks all six required fields and needs only one representative
  incorrect-rendering failure. A test verifying correct refund calculation
  and prevention of unauthorized credit issuance needs a planned failure for
  each behavior. Number the failures when a row has several, as shown in
  the template.

For new test cases, leave Test and File broken blank. Gate C fills them in.

When Gate B is repeated for an existing feature pass, preserve valid
verification for existing test cases. Clear only entries invalidated by
changes to the test, its verification criteria, or the relevant implementation.
Keep Test blank if any required failure check remains incomplete, even when
other File broken entries remain valid.

A test case in an approved deferral still gets every criterion the
specification gives enough information to write. Leave a criterion blank only
when the deferred dependency prevents defining it, and name that criterion
under *Criteria pending* in the Blocked entry. Do not leave criteria blank in
any other test case, and do not invent criteria the specification does not
support.

**Groups.** Organize the plan requirements and test cases into work groups in
Feature Pass Plan, Section 1 (Work groups), in the form the template gives:

- Group plan requirements by the behavior they implement, by implementation
  dependencies, and by the tests that prove them. Keep each work group as
  small as possible while its behavior can still be implemented and
  meaningfully tested together. A work group may hold one plan requirement.
- For each work group, put in its fields its plan requirements, its backend
  and frontend test cases, its also-retest items, and its work to do. Put
  every task in the work group it belongs to.
- Number plan requirements, backend test cases, and frontend test cases each
  across the whole plan. A number never changes, including when its row moves
  to another work group.
- Include plan requirements the code already meets. Their work group's Work
  to do lists the verification still needed and no implementation work.
- Put every plan requirement in exactly one work group. Only a plan
  requirement whose work is entirely blocked goes in Section 2 (Blocked)
  instead. Put every test case in exactly one work group or in Section 2.
  When only some of a plan requirement's test cases are blocked, the plan
  requirement stays in its work group and only the blocked test cases go in
  Section 2.
- A test case that names plan requirements from several work groups goes in
  the latest of those work groups, the one after which all the behavior it
  needs exists. Do not list it twice, and do not merge work groups only
  because they share a test case.
- When a work group changes shared code, give it one also-retest item
  for each other page or caller using that code, naming the behavior to check
  or the tests to rerun. Testing the shared code alone does not prove that each
  caller uses it correctly. Also give an also-retest item for each operation
  found under Gate B, step 5 of "Inspect and plan one requirement at a time"
  that can perform the same action or change the same data, naming the
  operation and the rule it must enforce.
- Order the work groups so each one comes after the work groups it depends
  on.

**Plan check.** Before finishing Gate B, check the complete Feature Pass Plan,
including every test case's verification criteria, for completeness and
correctness against the page specification and the inspected code and tests,
and correct anything missing or wrong. The Feature Pass Plan defines what
Gates C and D verify. After Gate B, change the plan only through a plan
correction (Gate C, step 5). Gate B alone is responsible for the plan's
completeness: every plan requirement, specification scenario, test case, and
also-retest item the page needs. Gate D checks the pass against the plan and
does not look for coverage the plan lacks. Missing coverage is added only in
Gate B or through a plan correction in Gate C, step 5.

**Structural validation.** Before completing Gate B, run this command from
the repository root with the current Feature Pass Plan path:

```sh
python3 scripts/validate_feature_pass_plan.py --gate B path/to/feature-pass-plan.md
```

Correct any violations and rerun the validator. Gate B requires exit code 0.

### Decided open questions

When the user decides an open question or approves a change to required
behavior, update the documents in this order before changing code or tests:

1. **Page specification:**
   - In Section 3 (Functional Requirements), add, change, or remove text so
     it states the decided behavior.
   - In Section 4 (Tests & Edge Cases), add, change, or remove the
     specification scenarios and expected results the decision affects.
   - In Section 5 (Open Items to Resolve), remove the item the decision
     resolves.
   - If the behavior follows a rule owned by another specification, state the
     page's behavior and reference the owning section, for example "see User
     Detail, Section 3.12". If the decision changes that rule itself, update
     the owning specification the same way.
2. **Feature Pass Plan:**
   - Section 1 (Work groups), in each affected work group or a new one:
     - Requirements: add, change, or remove the affected plan requirements,
       citing the updated specification section, and set "In the code?" from
       the current code.
     - Backend tests and Frontend tests: add, change, or remove the affected
       test cases, their scenarios, and their verification criteria.
     - Also retest: add the new or changed also-retest items.
     - Work to do: add the code and test work the decision requires.
   - Section 2 (Blocked): remove the question.

Do not change code or tests for the decision until both documents state it.

## 3. Gate C — Implement and verify the page

**Before starting,** re-read these coding standards in full, in
`docs/coding-standards/`: `backend-standards.md`, `backend-structure.md`,
`frontend-standards.md`, `frontend-structure.md`, `css-standards.md`,
`database.md`, `backend-testing.md`, and `frontend-testing.md`. Do not work
from memory of earlier passes.

Gate C implements page specification Section 3 (Functional Requirements),
and the shared rules it relies on, by carrying out the Feature Pass Plan. It does not
choose its own checks. When a needed check is missing from the plan, or a
test case's verification criteria are wrong, correct the plan through step 5
before relying on it. When the plan leaves a technical choice open, decide it
from the specifications, the current repository, the approved architecture,
and the applicable standards; use
`docs/production-readiness/database-architecture.md` for approved database
changes that are not yet implemented.

**Working through the Feature Pass Plan**

1. Work through the work groups in Feature Pass Plan, Section 1 (Work groups)
   in order, one at a time, doing the tasks in each group's Work to do.
   Finish each work group's implementation, tests,
   and failure verification before starting the next; do not leave any of it
   for the end of Gate C. The only exceptions are approved deferrals and test
   cases the plan places in a later work group.
2. Use test-driven development one work group at a time. Apply the same
   procedure to the affected work in each correction round, with the test
   scope in steps 8 and 10. For each work group:
   1. Identify its plan requirements, test cases, dependencies, also-retest
      items, and the coding standards that apply to it.
   2. Before implementing or correcting the group's functionality, write,
      update, or reuse its tests. Write each test from the specification and
      its established verification criteria, following `backend-testing.md`
      or `frontend-testing.md`. Reuse a test that meets its criteria and
      correct a test that does not.

      A plan requirement can also be named by a test case the plan places in
      a later work group. Prepare, run, and verify that test with the later
      work group. The earlier work group can still finish, and the plan
      requirement can be set to **Yes** once its implementation is complete.
      Report it as fully verified only after the later test case is complete.
      A test case placed in a later work group is not an approved deferral.
   3. Run the work group's tests against the current implementation before
      changing the functionality. Evaluate each test independently against
      its verification criteria. Identify which tests pass, which fail for
      an exact planned reason, and which stop before checking the
      intended result or fail for another reason. For each failure, identify the
      planned check it verifies. The initial run may contain passing tests.
      If a prerequisite blocks the group run, run the unaffected tests
      separately. Use "Test failure verification" below to determine which
      failures count as evidence.
   4. Implement or correct the required behavior and any missing
      prerequisites, following the applicable standards. Preserve code
      that already meets the requirements.
   5. Run the work group's tests and the existing tests that cover behavior
      the work group changed, including the tests named in its also-retest
      items. Investigate each failure and correct the code or test,
      whichever is wrong. Correct tests against their established
      verification criteria. Never weaken a test or change it merely to
      make the implementation pass. Rerun the affected tests until they pass.
   6. Complete any outstanding "Test failure verification" below, using
      valid evidence from the initial run or an earlier check.
   7. Before completing the group, check its entire required behavior directly
      against the page specification, the actual implementation, and its test
      cases, including conditions, restrictions, exceptions, failure handling,
      and prohibited effects. Check the entire work group's implementation and
      tests, including unchanged code, against the applicable standards
      re-read before starting; do not re-read the standards for each group. If
      anything is corrected, rerun the affected tests and repeat any failure
      verification the correction invalidates.
   8. Update the work group in the Feature Pass Plan:
      - Requirements: set "In the code?" to **Yes** for each plan requirement
        whose implementation the work group completed.
      - Backend tests and Frontend tests: fill in File broken as each failure
        check is completed. Fill in Test with a direct reference to the test
        once the test meets step 3. This applies whether the test was written,
        updated, or reused.
      - Work to do: remove each finished task, and write "None." when none
        are left.

      Make these updates before stopping or switching sessions, even when the
      work group is not finished.
3. Before marking a test case complete, confirm that:
   - the test runs under the stated conditions, performs the action, and
     checks every outcome in Expected result;
   - Expected result and Failure check describe everything the test checks.
     When the test checks more, as a reused test often does, correct the row
     through step 5 and verify any planned failure the correction adds;
   - every faked API answer matches what the real server returns for that
     kind of user (for example signed out, unverified, or suspended): its
     status code and message, the fields in the page's `backend_fields.json`,
     the order of any list the page shows, and values the server could return
     together in the fields the page shows, uses, or sends back. Any other
     value may be simplified and is not a finding, including under the next
     bullet;
   - the test starts from a state the app can reach. Build its data with the
     test helpers that use the app's real steps, such as checkout, waitlist
     join, staff add, credit issue, cancellation, and removal, for example
     cancel a game through the cancellation helper rather than setting its
     status. Do not set a status, money amount, time, or count by hand,
     except in two cases, each marked with a one-line comment using these
     exact words:
     - no app workflow reaches the state: "State set by hand: no app
       workflow reaches it yet";
     - the test checks that the app refuses invalid data: "Invalid data on
       purpose: checks the app refuses it".
     Simplify only values the tested behavior does not depend on, and keep
     them within what the app allows;
   - the test follows `backend-testing.md` or `frontend-testing.md`: its
     folder, page marker or name, one file per topic, exact status codes, a
     database check after each successful change, a nothing-changed check
     after each rejected request, and every allowed value of a status or role
     the behavior depends on;
   - the test passes with the intended implementation and detects every
     planned failure for the intended reason under "Test failure
     verification" below.
4. When the pass changes the database schema, update
   `docs/production-readiness/data-model-baseline.md` in the same pass.
5. **Plan corrections.** When Gate C finds new work, an unexpected dependency,
   a missing check, a specification requirement no specification scenario
   covers, or an error in the Feature Pass Plan (including its verification
   criteria), update the plan before starting the affected work. Reassess each
   affected requirement using Gate B's requirement-by-requirement inspection
   and planning instructions, including its Test-case techniques, Scenario
   coverage, Test coverage, Verification criteria, and Groups rules. Add a
   missing scenario to the page specification before writing its test cases.
   Update the affected plan requirements, test cases, work groups, and
   also-retest items as those rules require, each in the work group it belongs
   to: new work goes in that group's Work to do, and new or changed
   also-retest items go in its Also retest. Before continuing, check the
   corrected plan content against the applicable specification and the
   inspected code and tests.
6. **Open questions.** If the page specification does not decide something
   the page needs, is unclear, or conflicts with another specification, stop
   the affected work and bring the question to the user. Until the user
   decides, list the question in Feature Pass Plan, Section 2 (Blocked).
   After the user decides, follow "Decided open questions" in Gate B before
   changing the plan, code, or tests.
7. **Approved deferrals.** A plan requirement or test case that depends on
   another feature pass may stay incomplete only when the user explicitly
   approves deferring it. Record each approved deferral in Feature Pass
   Plan, Section 2 (Blocked), in the form the template gives: the affected plan
   requirement IDs and test case numbers, the ID of the feature pass it
   depends on, the remaining work, and any verification criteria the
   dependency prevents defining. Also record it in
   `docs/feature-notes/followups.md`, as "Dependencies on other passes" in
   Gate B describes. Do not mark a deferred
   plan requirement or test case complete.

   When this pass completes work an earlier pass deferred, update that earlier
   pass's Feature Pass Plan as part of this pass: set its affected plan
   requirements to **Yes**, fill in Test and File broken for the affected test
   cases from this pass's tests and failure verification, and remove the
   resolved Blocked entries.
8. **Changes to completed work.** When a work group's change affects a
   completed work group or another page, identify the affected requirements,
   behavior, callers, and tests. Rerun those tests with the work group's
   tests, repeat the failure verification the change invalidates (step 8 of
   "Test failure verification"), and correct any regression before finishing
   the work group. For each test case whose failure verification is
   invalidated, clear its Test and remove only the invalidated File broken
   entries until those checks are redone. Keep the failure checks and any
   still-valid File broken entries. Rerun only the tests and failure
   verification that cover the affected behavior.
9. **Uncertain impact and unrelated defects.** If investigating the code and
   its dependencies cannot establish which behavior a change affects or what
   verification it needs, stop the affected work and report the uncertainty
   to the user. Report an existing defect unrelated to the page's
   requirements to the user instead of fixing it in the pass. Never record
   failed or incomplete verification as complete.
10. **Verification.** When all work groups are done for the first time, run
    the page's full backend and frontend test folders, the other pages' tests
    that cover changed shared behavior, and the applicable linters (Ruff and
    ESLint). After a Gate D correction round, run only the tests covering the
    corrections, applicable regression tests for affected behavior and shared
    callers, and applicable linters. Do not run the full backend or frontend
    test suites unless the user authorizes it. If verification exposes a
    regression, reopen the affected work group, follow step 2 to correct it,
    repeat the necessary verification, and update the plan. Run
    `python3 scripts/validate_feature_pass_plan.py --gate C path/to/feature-pass-plan.md`
    from the repository root with the current plan path before completing
    Gate C. Correct any violations through step 5 and rerun the validator.
    Gate C is done when:
    - the structural validator returns exit code 0;
    - the verification required at this stage passes;
    - apart from approved deferrals, every plan requirement has "In the
      code?" set to **Yes**, is named by at least one test case, and is fully
      proved by the tests of those test cases together. When only part of a
      plan requirement is deferred, all of its behavior outside the approved
      deferral is verified by its non-deferred test cases;
    - apart from approved deferrals, every test case
      passes, has completed failure verification, and has Test and File
      broken filled in.

### Test failure verification

Every test in the page's backend and frontend test folders must show that it
detects an incorrect implementation of the behavior its test case requires.
This applies whether the behavior already existed, was incomplete, or was
missing when the pass began.

For each test, verify every planned failure as follows:

1. **Identify the expected result.** Use the test case's Expected result and
   the planned failures in its Failure check. The test's name alone does not
   establish that result.
2. **Choose the tests before checking for failure.** Before the initial
   work-group run, identify the planned failures and the expected result each
   test verifies. Before introducing a temporary defect, choose which tests
   the change is for and the planned failure and expected result it targets
   for each test.
3. **Use either failure-verification method for each planned failure:**
   - *Previous implementation:* use a failure from the initial work-group
     run when it meets step 4 and the same test passes with the intended
     implementation. If the lines that check the result change after
     the initial run, verify the updated test's failure for each check
     those changes affect. A valid previous-implementation failure needs no
     temporary defect.
   - *Temporary defect:* use this method when valid evidence is missing and
     the initial run passes or cannot establish the planned failure. First
     get the test passing with the intended implementation. Then temporarily
     change application code so it shows the test case's planned failure.
     Keep the test code unchanged during the check.

   Do not substitute a different failure. If the planned failure is wrong or
   cannot be produced, correct the plan through Gate C, step 5, first.

   For each temporary-defect check, run only the tests chosen for it.
4. **Confirm the failure is valid.** The test must run and fail for the
   planned reason: a line that checks the result, or an expected error, detects the
   planned incorrect behavior. Missing prerequisites, such as a route,
   function, or database structure, do not count when they stop the test
   before it checks that result. Import errors, setup failures, unrelated
   exceptions, and failures of unrelated checks do not count, even if they
   are valid evidence for another planned failure in the same
   test.

   The planned incorrect behavior must actually occur. If something else
   still prevents it, the failure does not count. Adjust the failure check:
   - **Another validation in the application code blocks it:** disable that
     validation too, in the same temporary change.
   - **A database constraint blocks it:** make the temporary change also
     satisfy the constraint, for example by also clearing the field the
     constraint checks.
   - **The test's own setup blocks it,** for example because the test does
     not fake an outside service, so the action fails no matter what: add the
     missing fake to the test, so the action succeeds when the protection is
     missing.
5. **Count only the chosen tests.** One change may verify several tests
   chosen in step 2, but each must fail for its own expected result. Other
   tests that happen to fail do not count.
6. **Restore and confirm.** For a temporary defect, undo the temporary
   application-code changes, confirm the files match their contents from
   before the check, and rerun the chosen tests to confirm they pass.
   For a previous-implementation failure, the passing work-group run with
   the intended implementation supplies this confirmation.
7. **Fill in File broken** in the test case's row in the Feature Pass Plan.
   List the changed files, or use "—" when the test failed on the previous
   implementation. For several checks, match the numbers in Failure check.
8. **Repeat when invalidated.** Keep existing valid failure verification
   evidence. Repeat a completed failure check if the lines that check
   its result change or if application code affecting the
   verified behavior changes afterward. Changes unrelated to that behavior
   do not invalidate the check.

A test case is complete only when its test passes with the intended
implementation and every failure check has been verified. If the test fails,
has yet to run, or a check has been invalidated by a later change, the test
case remains incomplete.

## 4. Gate D — Review corrections and completed work

Each Gate D round is a separate, read-only, complete review of the page
pass. Perform it directly, without spawning subagents or delegating any
review work.
Review the whole pass from the start every round, not only the diff or the
corrected items.

**Read-only.** Gate D does not review test execution results. Read-only
repository inspection commands such as `git status`, `git diff`, `git log`,
and file searches are allowed. Run the
read-only structural validator during D1 and Gitleaks during D3.
Do not run application tests, linters, builds, or the app, and do not change
code, tests, data, or documents.

**Scope.** Review only the selected page pass and its directly affected
dependencies. Use the also-retest items in Feature Pass Plan, Section 1 (Work
groups) to identify other pages affected by shared-code changes. Do not
investigate unrelated features, files, or repository issues.

Gate D checks only what the Feature Pass Plan lists. It does not make its own
list of what to test, or look for requirements, scenarios, test cases,
callers, or also-retest items the plan omits, or review code that the plan's
rows and also-retest items do not involve.

### Review phases

Complete D1–D3 in order, directly, in every round. Record findings as you go
and report only after all three phases are complete. The Feature Pass Plan
lists what Gate D checks. The page specification is the authority on what each
plan requirement means, and the verification criteria in the plan define what
each test must prove. Report only findings that meet "Finding types" in
"Corrections and re-review".

**D1 — Plan completeness.**

Read, in any order: the complete page specification (Sections 1–5); the
sections of other specifications and of `system-architecture.md`,
`database-architecture.md`, and `data-model-baseline.md` that the plan cites;
all eight engineering standards in full, once per round, in
`docs/coding-standards/` (`backend-standards.md`, `backend-structure.md`,
`frontend-standards.md`, `frontend-structure.md`, `css-standards.md`,
`database.md`, `backend-testing.md`, `frontend-testing.md`); and the complete
Feature Pass Plan. Use the current documents in each round.

Run the structural validator from the repository root with the current plan
path:

```sh
python3 scripts/validate_feature_pass_plan.py --gate D path/to/feature-pass-plan.md
```

If it returns a nonzero exit code, record its diagnostics as D1 findings and
continue the review.

Check only that:

- every functional requirement in page specification Section 3 has a plan
  requirement in the Feature Pass Plan;
- every specification scenario in Section 4 is named by at least one test
  case;
- every test case names exactly one specification scenario of the page, in
  the template's form;
- every plan requirement is named by at least one test case;
- every plan requirement and test case is in exactly one work group in
  Section 1 or in Section 2 (Blocked);
- every test case has Expected result and Failure check filled in; only
  criteria an approved deferral names under *Criteria pending* may be blank;
- every test case outside approved deferrals has Test and File broken filled
  in, with a File broken entry for each numbered failure check;
- every plan requirement has "In the code?" set to **Yes**, except an
  approved deferral recorded in Section 2 (Blocked) with its plan requirement
  IDs, test case numbers, dependency, and remaining work;
- every work group's Work to do reads "None.".

D1 does not judge whether the scenarios or test cases fully cover a
requirement, whether test cases are split correctly, whether shared
requirements are covered, whether also-retest items are complete, or whether
planned failures are well chosen. Those belong to Gate B.

**D2 — Work group verification.** Review one work group completely before
moving to the next. For each work group:

1. **Tests.** Open every test assigned to the work group. Verify its setup,
   conditions, action, checks, expected results, and prohibited effects
   against the test case's Expected result and Gate C step 3's checks on the
   test itself (excluding execution results).
   Each test must prove its own test case.
2. **Implementation.** Trace every plan requirement in the work group through
   the frontend, backend, database, background work, and external services
   it uses. Check every request the plan requirement involves, what the
   server allows for each kind of user, the actual stored data, required
   outcomes, restrictions, exceptions, failure handling, and prohibited
   effects. Check the code against the rules in the
   shared specifications and architecture documents the plan requirement
   cites.
3. **Failure verification.** Check that Test points to the right test and
   that File broken has an entry for each failure check. Check whether the
   described change targets the intended outcome and whether the test would
   detect that change. Gate C confirms the actual failure during
   execution.
4. **Also-retest items.** For each also-retest item listed for the work group
   in its Also retest field, check the named page or caller for the named
   behavior.
5. **Standards.** Apply the eight standards to the tests and implementation
   checked in steps 1–4. A standards issue is a finding only when it is in a
   test or code that a plan requirement or test case of this work group
   depends on, and the finding names that ID.

Mark each plan requirement and each test case PASS or FAIL against its
criteria. A plan requirement passes when its implementation meets it and every
non-deferred test case naming it passes. A plan requirement or test case with
any required result missing or unverified is FAIL. Approved deferrals,
including their pending criteria, stay incomplete: mark them deferred, not
PASS; they do not make the overall review FAIL. Everything not deferred must
PASS. An item whose only findings are non-blocking does not make the overall
review FAIL. When only some of a plan requirement's test cases are deferred,
only those test cases are deferred; the plan requirement and its other test
cases are still marked PASS or FAIL.

Review rules:

- Review shared code against all the plan requirements it serves the first time
  it comes up, then rely on that review in later work groups.
- Examine every branch, condition, status, role, and failure path of each plan
  requirement and test case being checked.
- Before reporting a defect, check whether a safeguard elsewhere in the same
  application path already prevents it.
- Report only findings that meet "Finding types". Never report speculative
  defects or personal preferences.
- Never mark incomplete or unverifiable work PASS.

**D3 — Security and sensitive-information review.**

Identify the publication set: every file this pass intends to commit (staged,
unstaged, or untracked) and every artifact it intends to package, deploy, or
publish, including code, configuration, tests, scripts, documentation,
generated files, and build artifacts. Leave out unrelated workspace files and
local-only or ignored files that will not be published.

Run **Gitleaks** against the publication set and manually inspect the same
set. Confirm which files Gitleaks examined. If Gitleaks cannot inspect a file
or artifact, inspect it another appropriate way and record the limitation. Do
not scan beyond the publication set.

Check for:

- Passwords, database credentials, connection strings that contain
  credentials, API secrets, authentication tokens, private keys,
  service-account credentials, webhook secrets, recovery codes, and other
  access credentials.
- `.env` files, credential files, certificates that contain private keys, and
  confidential configuration.
- Sensitive values embedded in URLs, logs, comments, test fixtures,
  documentation, generated output, or encoded content.
- Personal information, financial information, and private external-service
  identifiers that must not be disclosed.

Distinguish legitimate public configuration and synthetic test values from
confidential information. Do not assume information is safe because it
appears in a test, document, or generated file.

If a real credential was exposed, determine whether it reached Git history,
logs, published artifacts, or another accessible location. Removing it from
the current file does not resolve an earlier exposure; Gate D cannot pass
until the exposure is assessed and the required revocation, replacement, and
remediation are complete.

**Gate D cannot pass if Gitleaks fails, any item in the publication set
remains unchecked, or a confirmed or suspected sensitive-information exposure
remains unresolved.**

### Report

After all three phases are complete, report once:

- **Findings:** one short, plain list across all phases, each tagged D1, D2,
  or D3 and marked blocking or non-blocking (see "Finding types" in
  "Corrections and re-review"). Give security findings by file, location,
  information category, and exposure risk. Never include unredacted secret
  values. Zero findings is a valid result; do not invent findings. Each
  finding names what it concerns, using one of the forms allowed in "Finding
  types": a plan requirement ID, a test case number, a D1 check (by Section 3
  requirement, Section 4 scenario number, or validator diagnostic), or a D3
  security issue. It also names the files involved, if any. List nothing for
  items that pass.
- **Approved deferrals:** list the deferred plan requirements and test cases
  separately from findings, or state "None." Include the pending criteria.
- **Security inspection:** identify the publication files examined by Gitleaks
  and manual inspection, and state any inspection limitations. State "None"
  when there are no limitations.
- **Overall:** PASS, or FAIL when any blocking finding remains.

Do not report numerical PASS/FAIL totals for plan requirements or test cases.
Review every plan requirement, test case, and work group as D1 and D2 require.

Give further detail only when asked.

### Corrections and re-review

**Finding types.** Mark each finding by what is wrong:

- **Blocking:** the app does something the page specification or a plan
  requirement does not allow, or does not do something they require. The
  finding says what goes wrong. Every D3 security or sensitive-information
  finding is also blocking.
- **Non-blocking:** everything else, such as a missing comment, test setup, a
  test that would miss a failure, or the plan. It does not stop Gate D from
  passing. When application code breaks a standard but nothing goes wrong,
  record it in `docs/feature-notes/followups.md` instead of changing the code
  in this pass.

A finding names a plan requirement ID, a test case number, a D1 check (by the
page specification Section 3 requirement, the Section 4 scenario number, or
the validator diagnostic it concerns), or a D3 security issue. A finding that
names none of these is not reported.

A non-blocking finding becomes blocking when correcting it shows that the app
does something wrong, for example when a corrected test fails because of the
application code.

Return the findings to Gate C. Before changing anything, Gate C checks each
finding against the page specification, the Feature Pass Plan, and the
standards. For an incorrect finding, it briefly explains why and leaves the
code unchanged. For each valid finding, Gate C searches the whole pass, across
all work groups, for the same mistake and corrects every instance in the same
round. It follows Gate C, step 2, to correct valid findings and runs the
verification required by Gate C, step 10. If a correction changes the Feature
Pass Plan or its also-retest items, the plan is corrected through Gate C, step
5, before work continues: added work goes in its work group's Work to do, and
changed also-retest items go in that group's Also retest. When any finding is
blocking, a new Gate D round then runs D1–D3 and covers every work group.

Gate D passes when all three review phases are complete, the page pass meets
its plan requirements apart from approved deferrals (with all non-deferred
behavior of a partly deferred plan requirement verified), and no blocking
findings remain. Completing Gate D needs no separate user approval;
publication and merging still need the user's explicit authorization (Gate E).

After Gate D passes, only these changes may be made without a new Gate D
round:

- Gate C corrects the round's non-blocking findings and every other instance of
  the same mistakes, as described above, and runs the tests and failure
  verification those corrections need. These corrections may change tests and
  documents, never application code, apart from temporary defects that are
  undone. It then runs the structural validator with `--gate D` and corrects
  any violations until it returns exit code 0. A finding that becomes blocking
  needs a new Gate D round.
- Once those corrections are done, Gate C deletes the Work to do field from
  every work group in the Feature Pass Plan and keeps everything else,
  including Section 2 (Blocked), unchanged; the plan requirements and test
  cases listed in Section 2 stay incomplete.
- Gate E, step 2 adds the page's entry to
  `docs/production-readiness/feature-pages/feature-pass-completion-log.md`,
  updates the entry of any earlier pass whose deferred work this pass
  completed, adds the standards findings recorded under "Finding types" to
  `docs/feature-notes/followups.md`, and removes completed entries from it.

Gate E inspects these updates before publication. Any other change returns to
Gate C and needs a new Gate D round. Running verification alone does not
require another Gate D round; changes to application code do.

## 5. Gate E — Finalize, publish when authorized, and record page completion

Begin Gate E only after Gate D passes.

Confirm the correct branch and identify the exact changes authorized for
publication. Do not discard, overwrite, or include unrelated work.

If publication is authorized:

1. Read `docs/production-readiness/pass-pr-description-template.md` in full.
   Follow its applicable instructions to describe the actual changes. Put the
   feature pass's F ID in the pull request title, in the template's
   feature-pass format.
2. Add the page's entry to
   `docs/production-readiness/feature-pages/feature-pass-completion-log.md`
   as part of the pass pull request, following the completion rules below.
   When this pass completed an earlier pass's deferred work, update that
   pass's entry as the completion rules state. In
   `docs/feature-notes/followups.md`, add the standards findings recorded
   under "Finding types" in Gate D, if not already there, and remove each entry
   this pass completed. Do not change the log or the follow-ups after the
   merge.
3. Stage only the changes Gate D reviewed and the updates permitted after Gate
   D passes (see "Corrections and re-review" in Gate D): the non-blocking
   corrections to tests and documents, the deletion of the Feature Pass Plan's
   Work to do fields, and the completion-log and follow-up updates from step 2.
   Inspect the exact staged files and diff. Confirm that every other staged
   file was reviewed in Gate D and matches its reviewed contents, and that the
   permitted updates contain only those changes. If unrelated or unreviewed
   changes are staged, stop without modifying or discarding them.
4. **Run Gitleaks against the exact staged contents and manually inspect them
   for secrets and prohibited sensitive information.** Also inspect any
   publication artifacts outside the staged files. Confirm that every item is
   either what Gate D reviewed or one of the permitted updates, that inspection
   coverage is complete, and that no sensitive-information finding remains
   unresolved.
5. Confirm that every test case in the Feature Pass Plan, apart from approved
   deferrals, has Test and File broken filled in for the completed failure
   checks. Once after Gate D passes and before publication, run full
   current-pass backend and frontend verification, the required shared
   regression tests, and the applicable linters (Ruff and ESLint). Do not run
   the full backend or frontend test suites unless the user authorizes it.
   Running verification alone does not require another Gate D round. If
   verification fails, return to Gate C to resolve it. Corrections to
   application code require a new complete Gate D round before publication.
6. Commit and push only after the preceding steps pass. Create or update the
   pull request. Confirm its base branch, source branch, title, and
   description. Inspect the complete pull request diff and confirm that it
   contains only the changes Gate D reviewed and the permitted updates.

**Stop publication if any file or artifact, other than the permitted updates,
is unrelated, unreviewed, or differs from its Gate D-reviewed contents; any
sensitive-information finding remains unresolved; or any required verification
or security inspection is missing or failed.**

Return changed or defective work to Gate C for correction, and repeat Gate D
before continuing unless every finding is non-blocking (see "Finding
types" in Gate D). Do not silently modify or discard unrelated files.

Leave the pull request open for manual merge. All applicable reviews, and any
checks required by the repository's branch-protection settings, must pass
before merging. Do not assume unconfigured CI checks exist. Merge only when
explicitly authorized.

After the manual merge, confirm that the intended changes reached the base
branch and that their verification is still valid. If the page needed no
pull request, confirm its accepted result directly.

**Completion rules.**
`docs/production-readiness/feature-pages/feature-pass-completion-log.md` is
the only feature completion record:

- The entry is the date Gate D passed. Merging the pass pull request makes
  it the official completion record.
- Enter the date alone only when the page meets page specification Section 3
  and the shared rules it relies on, and every applicable specification
  scenario has passed.
- If approved deferrals remain, enter the date followed by "(items left)".
  All behavior outside the approved deferrals must still be verified. The
  Feature Pass Plan, Section 2 (Blocked) and `docs/feature-notes/followups.md`
  list what remains. The pass that finishes all of that work replaces the
  entry with the date its own Gate D passed; while other approved deferrals
  of that page remain, its entry keeps "(items left)".
- Leave the date blank if failed verification, an unresolved decision, or
  required work that is not an approved deferral remains.

A connected page's pass does not need to be complete first, as long as every
specification requirement and specification scenario of the selected page
passes, including its required interactions with the connected page. If
unfinished work on the connected page prevents a required specification
scenario from passing, leave the selected page incomplete.

Do not automatically begin another page pass.
