"""Exercise the plan validator with standalone documents and the CLI."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from textwrap import dedent

from scripts.validate_feature_pass_plan import Document, validate

PLAN = Path("F30-example-plan.md")
SPEC = Path("F30-example-spec.md")
SCRIPT = Path(__file__).with_name("validate_feature_pass_plan.py").resolve()
REQUIREMENT_COLUMNS = (
    "#",
    "Spec section",
    "Requirement",
    "In the code?",
    "What's missing",
)
TEST_COLUMNS = (
    "Test #",
    "Scenario",
    "Expected result",
    "Requirements",
    "Test",
    "Failure check",
    "File broken",
)
FAILURE_CHECK = "Hide the record."
COVERED = (
    "1",
    "F30 - Scenario 1",
    "Record is visible.",
    "R1",
    "test_records.py:12",
    FAILURE_CHECK,
    "—",
)
SHARED = (
    "1",
    "F30 - Scenario 2 (shared with F27 and F33)",
    "Open the visible record.",
    "R1, R2",
    "view.test.jsx:18",
    FAILURE_CHECK,
    "view.jsx",
)
SPEC_ROWS = [
    ("1", "Visit the page.", "The &lt;record&gt; appears."),
    ("2", "Open the record.", "The record opens."),
]
BLOCKED = dedent("""
    - **External data (R3; backend row 2).** *Dependency:* F31 must provide the record.
      *Remaining:* Add the API test.
      *Criteria pending:* the assertions in Expected result; Failure check.
    - **Partial behavior (part of R1; frontend row 2).** *Dependency:* F33 must add the action.
      *Remaining:* Verify the action when F33 adds it.
    """)
FOLLOWUPS = dedent(f"""
    ## Deferred Feature Pass Work

    - **F30 Example**. Resolved by: F31. Remaining: verify external data.
      See `{PLAN}`, Blocked.
    - **F30 Example**. Resolved by: F33. Remaining: verify the action.
      See `{PLAN}`, Blocked.
    """)


def table(headers, rows, markdown=False):
    if markdown:
        return "\n".join(
            "| " + " | ".join(row) + " |"
            for row in (headers, ("---",) * len(headers), *rows)
        )

    def html_row(tag, cells):
        return (
            "  <tr>\n"
            + "\n".join(f"    <{tag}>{cell}</{tag}>" for cell in cells)
            + "\n  </tr>"
        )

    return "\n".join(
        (
            "<table>",
            html_row("th", headers),
            *(html_row("td", row) for row in rows),
            "</table>",
        )
    )


def field(label, headers, rows, markdown):
    body = table(headers, rows, markdown) if rows else "None."
    return f"**{label}:**\n\n{body}\n\n"


def row_fields(requirements, backend, frontend, markdown=False):
    return (
        field("Requirements", REQUIREMENT_COLUMNS, requirements, markdown)
        + field("Backend tests", TEST_COLUMNS, backend, markdown)
        + field("Frontend tests", TEST_COLUMNS, frontend, markdown)
    )


def requirement(number, status="Yes"):
    return (f"R{number}", f"3.{number}", "Show the record.", status, "—")


def group(number, label, requirements=(), backend=(), frontend=(), **options):
    work = options.get("work", "- Verify the rows.")
    return (
        f"### Group {number} — {label}\n\n"
        + row_fields(requirements, backend, frontend, options.get("markdown", False))
        + "**Also retest:** —\n\n"
        + ("" if work is None else f"**Work to do:**\n\n{work}\n\n")
    )


def document(groups, blocked="None.\n"):
    return (
        f"# F30 — Example Feature Pass Plan\n\n**Page specification:** `{SPEC}`\n\n"
        "## 1. Work groups\n\n- **Test #**: the row's number.\n\n"
        + "".join(groups)
        + f"## 2. Blocked\n\n{blocked}"
    )


def plan(
    *,
    backend=(COVERED,),
    frontend=(SHARED,),
    status="Yes",
    markdown=False,
    duplicate_requirement=False,
    work="- Verify the rows.",
    blocked="None.\n",
):
    first = [requirement(1, status)] * (2 if duplicate_requirement else 1)
    options = {"markdown": markdown, "work": work}
    return document(
        (
            group(1, "List", first, backend, **options),
            group(2, "Open", [requirement(2, status)], (), frontend, **options),
        ),
        blocked,
    )


def spec(rows=SPEC_ROWS, *, markdown=False):
    section = 5 if markdown else 4
    return f"# F30 — Example\n\n## {section}. Tests & Edge Cases\n\n" + table(
        ("#", "Scenario", "Expected result"), rows, markdown
    )


def check(plan_text, *, gate="C", spec_text=None, followups=None):
    return validate(
        Document(PLAN, plan_text),
        Document(SPEC, spec_text if spec_text is not None else spec()),
        gate,
        Document(Path("followups.md"), followups) if followups else None,
    )


def deferred_plan(*, blocked=BLOCKED, external_scenario=2, assigned=False, status="No"):
    """R3 and its backend row, and a frontend row of R1, wait on other passes."""
    external = requirement(3, status)
    external_test = (
        "2",
        f"F30 - Scenario {external_scenario}",
        "",
        "R3",
        "",
        "",
        "",
    )
    action_test = (
        "2",
        "F30 - Scenario 1",
        "Action appears.",
        "R1",
        "",
        FAILURE_CHECK,
        "",
    )
    held = ((external,), (external_test,)) if assigned else ((), ())
    waiting = ((), ()) if assigned else ((external,), (external_test,))
    return document(
        (
            group(1, "List", (requirement(1), *held[0]), (COVERED, *held[1])),
            group(2, "Open", (requirement(2),), (), (SHARED,)),
        ),
        f"{blocked}\n{row_fields(*waiting, (action_test,))}",
    )


class FeaturePassPlanTests(unittest.TestCase):
    def assert_violations(self, violations, *expected):
        messages = "\n".join(violations)
        for fragment in expected:
            self.assertIn(fragment, messages)

    def test_gate_c_accepts_current_tables_and_ids_scoped_to_each_table(self):
        self.assertEqual(check(plan()), [])

    def test_gate_c_accepts_existing_markdown_tables_and_numbered_section_five(self):
        backend = (
            COVERED[:1] + ("F30-1, Sections 3.1 and 4.1; F33 3.2",) + COVERED[2:],
        )
        frontend = (SHARED[:1] + ("F30-2",) + SHARED[2:],)
        value = plan(backend=backend, frontend=frontend, markdown=True).replace(
            "<br>", " "
        )
        self.assertEqual(check(value, spec_text=spec(markdown=True)), [])

    def test_rejects_duplicate_identifiers_within_their_tables(self):
        issues = check(
            plan(backend=(COVERED, COVERED), duplicate_requirement=True),
            spec_text=spec([*SPEC_ROWS, SPEC_ROWS[0]]),
        )
        self.assertEqual(len(issues), 3, issues)
        self.assert_violations(
            issues,
            "duplicate # identifier R1",
            "duplicate Test # identifier 1",
            "duplicate # identifier 1",
        )
        self.assertTrue(all("first defined on line" in issue for issue in issues))

    def test_rejects_foreign_missing_and_multiple_scenario_references(self):
        for scenario, message in (
            ("F31 - Scenario 1", "scenario belongs to F31; expected F30"),
            ("F30 - Scenario 3", "F30 scenario 3 does not exist"),
            (
                "F30 - Scenario 1, F30 - Scenario 2",
                "expected exactly one specification scenario",
            ),
            (
                "F30 - Scenario 1 (shared with F30)",
                "shared page IDs must be distinct and exclude this page",
            ),
        ):
            with self.subTest(scenario=scenario):
                row = COVERED[:1] + (scenario,) + COVERED[2:]
                self.assert_violations(
                    check(plan(backend=(row,))),
                    f"backend row 1: {message}",
                )

    def test_reports_each_unreferenced_specification_scenario_at_its_source_row(self):
        specification = spec(
            [
                *SPEC_ROWS,
                ("3", "Close the record.", "The record closes."),
                ("4", "Reopen the record.", "The record opens again."),
            ]
        )
        issues = check(plan(), spec_text=specification)
        expected = []
        for number in (3, 4):
            cell_line = specification.splitlines().index(f"    <td>{number}</td>") + 1
            expected.append(
                f"{SPEC}:{cell_line - 1}: F30 scenario {number} "
                f"is not referenced by any test case in {PLAN}"
            )
        self.assertEqual(issues, expected)

    def test_foreign_reference_does_not_cover_local_scenario_with_same_number(self):
        foreign = (*COVERED[:1], "F31 - Scenario 1 (shared with F30)", *COVERED[2:])
        self.assert_violations(
            check(plan(backend=(foreign,))),
            "scenario belongs to F31; expected F30",
            "F30 scenario 1 is not referenced by any test case",
        )

    def test_approved_deferred_test_case_can_be_the_sole_reference(self):
        specification = spec(
            [*SPEC_ROWS, ("3", "Read external data.", "The data appears.")]
        )
        self.assertEqual(
            check(
                deferred_plan(external_scenario=3),
                spec_text=specification,
                followups=FOLLOWUPS,
            ),
            [],
        )

    def test_rejects_a_specification_for_a_different_pass(self):
        self.assert_violations(
            check(plan(), spec_text=spec().replace("# F30", "# F31")),
            "does not match plan ID F30",
        )

    def test_rejects_unknown_requirements_and_uncovered_requirements(self):
        changed = SHARED[:3] + ("R1, R99",) + SHARED[4:]
        self.assert_violations(
            check(plan(frontend=(changed,))),
            "unknown reference 'R99'",
            "R2 is not referenced by any test case",
        )

    def test_rejects_rows_in_two_groups_and_rows_of_unknown_requirements(self):
        unknown = ("2", *COVERED[1:3], "R99", *COVERED[4:])
        value = document(
            (
                group(1, "List", [requirement(1)], [COVERED, unknown], [SHARED]),
                group(2, "Open", [requirement(1), requirement(2)], [], [SHARED]),
            )
        )
        self.assert_violations(
            check(value),
            "R1 has duplicate work-group assignments: Group 1",
            "frontend row 1 has duplicate work-group assignments",
            "backend row 2: unknown reference 'R99'",
        )

    def test_row_numbers_continue_across_groups_and_requirement_ranges_resolve(self):
        ranged = ("2", *SHARED[1:3], "R1–R2", *SHARED[4:])
        value = document(
            (
                group(1, "List", [requirement(1)], [COVERED]),
                group(2, "Open", [requirement(2)], [ranged], [SHARED]),
            )
        )
        self.assertEqual(check(value), [])

    def test_checks_duplicate_group_numbers_order_and_headings(self):
        for old, new, message in (
            ("Group 2 — Open", "Group 1 — Open", "duplicate Group 1"),
            ("Group 1 — List", "Group 3 — List", "Group 2 is out of numbered order"),
            ("Group 2 — Open", "General", "must read 'Group N — Name'"),
        ):
            with self.subTest(message=message):
                self.assert_violations(
                    check(plan().replace(f"### {old}", f"### {new}")), message
                )

    def test_cross_group_test_belongs_to_the_latest_of_its_requirements_groups(self):
        value = document(
            (
                group(1, "List", [requirement(1)], [COVERED], [SHARED]),
                group(2, "Open", [requirement(2)]),
            )
        )
        self.assert_violations(
            check(value),
            "frontend row 1 is in Group 1; its requirements place it in Group 2",
        )

    def test_each_group_has_every_field_once_and_no_others(self):
        self.assert_violations(
            check(plan().replace("**Frontend tests:**\n\nNone.\n", "", 1)),
            "Group 1: missing Frontend tests field",
        )
        self.assert_violations(
            check(plan().replace("**Also retest:** —", "**Depends on:** —", 1)),
            "Group 1: unexpected Depends on field",
            "Group 1: missing Also retest field",
        )
        self.assert_violations(
            check(plan().replace("**Also retest:** —", "**Also retest:** —\n" * 2, 1)),
            "Group 1: duplicate Also retest field",
        )

    def test_a_group_without_rows_of_a_kind_says_none(self):
        empty = plan().replace("**Frontend tests:**\n\nNone.", "**Frontend tests:**", 1)
        self.assert_violations(check(empty), "missing 'Test #' table")

    def test_gate_b_accepts_blank_and_retained_verification_fields(self):
        planned_backend = (*COVERED[:4], "", FAILURE_CHECK, "")
        partial_backend = (
            *COVERED[:4],
            "",
            "(1) Hide the record.<br>(2) Show the wrong record.",
            "(1) records.py",
        )
        for backend_row in (planned_backend, partial_backend, COVERED):
            with self.subTest(backend_row=backend_row):
                self.assertEqual(
                    check(plan(backend=(backend_row,), status="Partly"), gate="B"),
                    [],
                )

    def test_gates_c_through_e_require_test_and_file_broken(self):
        planned_backend = (*COVERED[:4], "", FAILURE_CHECK, "")
        partial_frontend = (*SHARED[:4], "", *SHARED[5:])
        value = plan(
            backend=(planned_backend,), frontend=(partial_frontend,), status="Partly"
        )
        for gate in "CDE":
            with self.subTest(gate=gate):
                self.assertEqual(check(plan(work="None."), gate=gate), [])
                self.assert_violations(
                    check(value, gate=gate),
                    f"Gate {gate} requires In the code? = Yes",
                    f"backend row 1: Gate {gate} requires Test, File broken",
                    f"frontend row 1: Gate {gate} requires Test",
                )

    def test_gates_b_through_e_require_both_verification_criteria(self):
        missing_criteria = (*COVERED[:2], "", *COVERED[3:5], "—", "—")
        for gate in "BCDE":
            with self.subTest(gate=gate):
                self.assert_violations(
                    check(plan(backend=(missing_criteria,)), gate=gate),
                    "missing Expected result",
                    "missing Failure check",
                )

    def test_gates_d_and_e_require_no_remaining_work(self):
        for gate in "DE":
            with self.subTest(gate=gate):
                self.assertEqual(check(plan(work="None."), gate=gate), [])
                self.assert_violations(
                    check(plan(), gate=gate),
                    f"Group 1: Gate {gate} requires Work to do to read 'None.'",
                    f"Group 2: Gate {gate} requires Work to do to read 'None.'",
                )

    def test_a_finished_plan_has_no_work_to_do_fields(self):
        finished = plan(work=None)
        self.assertEqual(check(finished, gate="D"), [])
        self.assertEqual(check(finished, gate="E"), [])
        self.assert_violations(
            check(finished, gate="C"),
            "Group 1: missing Work to do field",
            "Group 2: missing Work to do field",
        )
        partly = plan(work="None.").replace("**Work to do:**\n\nNone.\n", "", 1)
        self.assert_violations(
            check(partly, gate="D"), "Group 1: missing Work to do field"
        )

    def test_work_to_do_cannot_be_empty(self):
        self.assertEqual(check(plan(work="None.")), [])
        self.assert_violations(
            check(plan(work="")),
            "Group 1: Work to do must list the remaining work or read 'None.'",
        )

    def test_requires_the_blocked_section(self):
        self.assert_violations(
            check(plan().replace("## 2. Blocked", "## Notes")),
            "missing 2 Blocked section",
        )

    def test_accepts_recorded_full_and_partial_deferrals(self):
        self.assertEqual(check(deferred_plan(), followups=FOLLOWUPS), [])

    def test_deferrals_skip_only_their_own_completion_and_named_criteria(self):
        without_criteria_exception = BLOCKED.replace("; Failure check.", ".")
        self.assert_violations(
            check(
                deferred_plan(blocked=without_criteria_exception), followups=FOLLOWUPS
            ),
            "backend row 2: missing Failure check",
        )
        forbidden = BLOCKED.replace(
            "; Failure check.", "; Failure check and File broken."
        )
        self.assert_violations(
            check(deferred_plan(blocked=forbidden), followups=FOLLOWUPS),
            "Criteria pending cannot waive 'file broken'",
        )
        invalid = deferred_plan().replace(
            "F30 - Scenario 2</td>\n    <td></td>",
            "F30 - Scenario 9</td>\n    <td></td>",
        )
        self.assert_violations(
            check(invalid, followups=FOLLOWUPS), "F30 scenario 9 does not exist"
        )

    def test_rejects_unrecorded_and_malformed_deferrals(self):
        self.assert_violations(
            check(deferred_plan()),
            "no matching entry in Deferred Feature Pass Work",
            "R3 has no work-group assignment",
        )
        incomplete = BLOCKED.replace("*Remaining:* Add the API test.", "")
        self.assert_violations(
            check(deferred_plan(blocked=incomplete), followups=FOLLOWUPS),
            "needs a dependency on another feature pass and remaining work",
        )

    def test_open_question_does_not_grant_deferral_exemptions(self):
        question = "- **Decide external data (R3; backend row 2).** Should F31 provide the record?\n"
        self.assert_violations(
            check(deferred_plan(blocked=question), followups=FOLLOWUPS),
            "R3 has no work-group assignment",
            "backend row 2: missing Expected result",
        )

    def test_deferred_items_cannot_be_both_blocked_and_assigned_or_marked_complete(
        self,
    ):
        value = deferred_plan(assigned=True, status="Yes")
        self.assert_violations(
            check(value, followups=FOLLOWUPS),
            "R3 is assigned to a work group and Blocked",
            "backend row 2 is assigned to a work group and Blocked",
            "R3: deferred requirement is marked complete",
        )

    def test_partial_deferral_cannot_remove_a_requirement_with_active_tests_from_its_group(
        self,
    ):
        whole = BLOCKED.replace("part of R1", "R1")
        self.assert_violations(
            check(deferred_plan(blocked=whole), followups=FOLLOWUPS),
            "R1 is listed as fully deferred but has non-deferred test cases",
        )

    def test_reports_a_bad_html_row_instead_of_silently_skipping_it(self):
        broken = plan().replace("<td>R2</td>", "<td>R2", 1)
        self.assert_violations(check(broken), "unclosed HTML table cell")

    def test_cli_status_output_and_document_contents(self):
        with tempfile.TemporaryDirectory() as directory:
            location = Path(directory)
            plan_path, spec_path = location / PLAN, location / SPEC
            for value, specification, exit_code, message in (
                (plan(), spec(), 0, "structural validation passed for Gate C"),
                (
                    plan(duplicate_requirement=True),
                    spec(),
                    1,
                    "duplicate # identifier R1",
                ),
                (
                    plan(),
                    spec(
                        [*SPEC_ROWS, ("3", "Close the record.", "The record closes.")]
                    ),
                    1,
                    "F30 scenario 3 is not referenced by any test case",
                ),
            ):
                with self.subTest(message=message):
                    plan_path.write_text(value, encoding="utf-8")
                    spec_path.write_text(specification, encoding="utf-8")
                    before = {
                        path: path.read_bytes() for path in (plan_path, spec_path)
                    }
                    result = subprocess.run(
                        [
                            sys.executable,
                            "-B",
                            str(SCRIPT),
                            "--gate",
                            "c",
                            str(plan_path),
                        ],
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                    self.assertEqual(result.returncode, exit_code, result.stderr)
                    self.assertIn(
                        message, result.stdout if exit_code == 0 else result.stderr
                    )
                    self.assertEqual(
                        {path: path.read_bytes() for path in before}, before
                    )
