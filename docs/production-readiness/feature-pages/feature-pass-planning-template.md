# [Feature pass ID] — [Page name] Feature Pass Plan

**Page specification:** [Exact path under `docs/production-readiness/feature-pages/pages/`]

[Fill in this template during Gate B of the Feature Pass Workflow
(`docs/production-readiness/feature-pages/feature-pass-workflow.md`). The
terms used here (plan requirement, test case, verification criteria, work
group, approved deferral) have the meanings given under "Terms" in that
workflow. Put the page's F01–F54 ID from
`docs/production-readiness/feature-pages/page-inventory.md` in the title. Save
the plan under `docs/production-readiness/feature-pages/feature-pass-plans/`,
named `<page ID>-<page name>-plan.md`: the same ID and name as the pass's
branch, without the `feature/` prefix. For example, branch
`feature/F15-browse-games` saves its plan as `F15-browse-games-plan.md`.
Write every table in the HTML form shown below so it stays readable in every
viewer: keep each cell's style as shown, add one `<tr>` per row, and inside
cells use `<code>` and `<b>` instead of backticks and `**`, which HTML cells
do not render. Remove all bracketed instructions before saving.]

## 1. Work groups

[Organize the plan requirements and test cases into work groups as "Groups"
in Gate B of the Feature Pass Workflow describes, numbered in the order Gate C
does them. Every plan requirement and every test case appears in exactly one
work group, or in Section 2 (Blocked). A test case that proves plan
requirements from several work groups goes in the latest of those groups.

Put this key once, at the top of this section:]

Each row is one test case: one distinct expected result of one page specification scenario.

- **Test #**: the row's number, counted separately for backend and frontend rows across the whole plan.
- **Scenario**: the page specification scenario the case comes from (`F13 - Scenario 9`), with any other pages whose shared functionality it verifies (`F13 - Scenario 9 (shared with F16)`).
- **Expected result** describes the conditions, the action, and what should happen.
- **Requirements**: the requirements this case helps prove.
- **Test** points directly to the verified test.
- **Failure check** describes what to break on purpose.
- **File broken** lists the files changed for each completed check, or "—" when the test failed on the previous implementation. Use the same numbers as in Failure check for multiple checks.

[Use this form for each work group, with every field in this order:]

### Group [1] — [Group label]

**Requirements:**

[One plan requirement for each specification requirement in page
specification Section 3 (Functional Requirements), including the shared
requirements from other specifications that the page relies on. Number them
R1, R2, and so on across the whole plan; a number never changes, so inside a
work group the numbers need not be consecutive. Use a short label; do not copy
the full wording. The plan extracts requirements; it does not add or redefine
them. Each work group's table holds only that group's rows; write "None." when
it has none.

- **Spec section** lists the section of the current page specification that
  states the requirement. For a shared requirement, also give the other
  specification's page ID, title, and section number, as in
  `3.4; F40 User Detail 3.12`. For an architecture reference, give the
  document title and section number.
- **In the code?:** Yes, Partly, or No, from the Gate B inspection of the
  current code. Gate C changes it to Yes when a work group completes the
  requirement's implementation.
- **What's missing:** what the code still lacks, or "—".]

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">#</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Spec section</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Requirement</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">In the code?</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 30%; text-align: left;">What's missing</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">[R1]</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">[3.1]</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">[Short label]</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">[Yes, Partly, or No]</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">[What's missing, or "—"]</td>
    </tr>
  </tbody>
</table>

**Backend tests:**

[One row per test case, following "Test coverage" in Gate B of the Feature
Pass Workflow, which also says which cases go in a Backend tests table, a
Frontend tests table, or both. In short: a Backend tests row proves a result
the server decides, such as what the API returns and what is saved; a Frontend
tests row proves a result the page decides, such as what it shows and sends; a
result that depends on both gets one row of each kind. Each work group's
tables hold only that group's rows; write "None." when it has none. Only tests
in the current test folders count; the old tests in `backend/tests_archive/`
and `frontend/tests_archive/` do not.

Fill in during Gate B:

- **Test #:** the row's number. Backend rows and frontend rows are each
  counted from 1 across the whole plan, not again in each work group. A number
  never changes.
- **Scenario:** the one page specification scenario the test case comes
  from: the page ID and the scenario's number in page specification Section 4
  (Tests & Edge Cases), written `F13 - Scenario 9`. Several rows may name the
  same scenario. When the test directly verifies functionality this page
  shares with other pages, add their IDs: `F13 - Scenario 9 (shared with
  F16)` or `F13 - Scenario 9 (shared with F16, F31)`. Never name another
  page's scenario, and do not name a page only because it uses the same code.
  In test code, the page marker and test name keep the compact form (`F13-9`)
  that `backend-testing.md` and `frontend-testing.md` give.
- **Expected result** explains the case in the order it happens. Start with
  the facts the reader needs to understand the result. For example, if money
  has already been paid or returned, say who paid or received it, how much,
  what it covered, and how it was returned. Then say who takes the action and
  what happens. When a choice affects the outcome, name the choice and
  describe its result. In a payment case, say where the money goes. Name the
  messages, records, values, or statuses that matter. If something must stay
  unchanged, say what it is.
- **Requirements:** each plan requirement the test case helps prove, for
  example "R1, R4". The test cases naming a plan requirement prove it
  together. Every plan requirement must be named by at least one test case;
  a plan requirement no test case names has no test and cannot be marked
  done.
- **Failure check** names the step to change and describes the change that
  makes that step behave incorrectly. If the preview can be wrong while
  confirmation is correct, or the other way around, give them their own
  checks. When checking confirmation, keep the preview correct so the test
  has to catch the error after staff confirm. When one row has several
  checks, number them and put each on a separate line with `<br>`. After Gate
  B, change a failure check only through a plan correction (Gate C, step 5).

**Worked example — a host's own spot has already been credited**

A player paid $10 for their own spot and $10 for a guest. They ask to leave
after the game details change. Before previewing the request, staff make the
player the host and return $10 as game credit for the host's own spot. Only
the guest's $10 is left to return.

| Case | Expected result | Failure check |
| --- | --- | --- |
| Preview a card refund | Staff open the preview for a request that chose a card refund. The host already received $10 in game credit for their own spot. The preview shows a $10 card refund for the guest's spot. | Make the preview count the already credited host spot and show a $20 card refund. |
| Confirm a card refund | Staff confirm the $10 card refund shown in the preview. Only the guest's $10 goes back to the original card. The request completes once the refund succeeds. The host and guest are marked removed on the roster, and the game is left without a host. The original host credit stays unchanged and no new game credit is issued. | Leave the preview at $10. When staff confirm, include the already credited host spot in the refund calculation so $20 goes back to the card. |
| Confirm a game credit return | Staff confirm the $10 in new game credit shown in the preview. The player receives $10 in new game credit for the guest's spot and the request completes. The host and guest are marked removed on the roster, and the game is left without a host. The original host credit stays unchanged and no card refund is issued. | Leave the preview at $10 in new game credit. When staff confirm, include the already credited host spot in the new credit calculation so the player receives $20 in new game credit. |

The choice determines where the $10 goes. The failure check identifies which
step should go wrong. The preview case checks the amount staff see before
confirming. The confirmation cases check what actually gets refunded or credited.

Fill in Expected result and the planned failures in Failure check for every
row. In a row of an approved deferral, leave out only what the dependency
prevents defining, and name it under *Criteria pending* in the Blocked entry.
Leave Test and File broken blank for new test cases.

When Gate B is repeated for an existing feature pass, keep valid verification
for existing test cases. Clear only entries invalidated by changes to the test,
its verification criteria, or the relevant implementation. Keep Test blank if
any required failure check remains incomplete and retain the File broken entries
for checks that are still valid.

Fill in during Gate C, following Gate C and "Test failure verification" in
the Feature Pass Workflow:

- **Test** points directly to the test, for example `ledgers.test.jsx:380`.
  Include the path if the filename is ambiguous and the case if the
  reference points to several cases and only one applies. Use just the
  reference. Fill it in once Gate C has completed step 3 and the failure
  checks, even when the test already exists.
- **File broken** records the files changed for each verified failure,
  without line numbers. Use "—" when the test failed on the previous
  implementation. Use the corresponding numbers when there are several
  checks, for example `(1) [changed files]<br>(2) —`. Add each entry after its
  check is verified.

A row is complete only when its test passes, every failure check is verified,
and Test and File broken are filled in. If verification is invalidated,
clear Test and remove only the affected File broken entries until their
checks are redone.
A plan requirement or row in an approved deferral stays incomplete and is
listed in Section 2 (Blocked). When only some of a plan requirement's rows
are deferred, its other rows must still be complete and must verify all of
its behavior outside the deferral.]

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">Test #</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Scenario</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 27%; text-align: left;">Expected result</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 8%; text-align: left;">Requirements</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Test</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 22%; text-align: left;">Failure check</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">File broken</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">[1]</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">[F13 - Scenario 9]</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">[A verified player tries to join a paid waitlist using a removed card. The API returns 400 with the inactive-card message and saves no waitlist request.]</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">[R7]</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"></td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">[Accept a removed card when a player joins a paid waitlist.]</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"></td>
    </tr>
  </tbody>
</table>

**Frontend tests:**

[The Backend tests instructions above apply here too.]

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 5%; text-align: center;">Test #</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">Scenario</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 27%; text-align: left;">Expected result</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 8%; text-align: left;">Requirements</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Test</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 22%; text-align: left;">Failure check</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 10%; text-align: left;">File broken</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: center;">[1]</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">[F13 - Scenario 1]</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">[A signed-in player with three saved cards opens the page. Exactly one Default badge appears, on the default card.]</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">[R1, R9]</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"></td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;">[Show a Default badge on every saved card.]</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top; text-align: left;"></td>
    </tr>
  </tbody>
</table>

**Also retest:**

[One line per page or check to retest after this work group's changes, or "—"
beside the label when there is nothing to retest. List each page once. Each
line names what to retest and which tests to rerun or behavior to check, with
any condition on it. Put this page's own work groups on "This page" lines. No
paragraphs, explanations, or general testing advice. For example:]

- **[Edit Official Game (F31)]:** [host lock tests, backend rows 161 and 162]
- **[This page, Group 7]:** [processing and retry tests]
- **[Backend fields check]**

**Work to do:**

[Only the tasks still left for this work group, in order, each naming its rows
or requirements, or "None." Write each one as a current task: what to build,
fix, or verify. When the code already meets the group's requirements, write
"Verify the existing code" for those requirements. Do not repeat rules the
workflow already states, such as running changed tests or completing failure
checks, and do not record the history of earlier reviews. Put every task in
the work group it belongs to. Remove a task once it is done. When the pass ends
(Gate D has passed and its non-blocking findings are corrected), delete this
field from every work group and keep everything else.]

- [Backend rows 1–6; frontend row 2]: [task]

## 2. Blocked

[List an open question until the user decides it. List a dependency on
another feature pass only after the user explicitly approves deferring it, in
this form: a bold label naming the affected plan requirement IDs and test case
numbers, then the feature pass it depends on by its ID, and the remaining
work:

- **[Short label] ([R9]; backend row [98]; frontend rows [12, 13]).**
  *Dependency:* [what F40 must provide]. *Remaining:* [the work left in this
  pass once it does]. *Criteria pending:* [what the dependency prevents
  defining, naming the column, for example "the exact results in Expected
  result; Failure check"; leave this out when everything is defined].

Also record each approved deferral in `docs/feature-notes/followups.md`, as
"Dependencies on other passes" in Gate B of the Feature Pass Workflow
describes. After the entries, put the rows that approved deferrals keep out of
the work groups in tables under the same **Requirements:**,
**Backend tests:**, and **Frontend tests:** labels Section 1 uses. Write
"None." when nothing is blocked. This section stays when the pass is complete;
the plan requirements and rows it lists stay incomplete.]
