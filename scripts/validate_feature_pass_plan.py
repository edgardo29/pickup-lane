"""Validate a Feature Pass Plan at a gate checkpoint using repository documents."""

import argparse
import re
import sys
from collections import defaultdict
from dataclasses import dataclass
from html import unescape
from pathlib import Path

PASS_ID = r"F[0-9]{2}"
NUMBER = r"[1-9][0-9]*"
SEPARATOR = r"(?:\s*,\s*(?:and\s+)?|\s+and\s+)"
SCENARIO = re.compile(
    rf"({PASS_ID})\s+[-–—]\s+Scenario\s+({NUMBER})"
    rf"(?:\s+\(shared with\s+({PASS_ID}(?:{SEPARATOR}{PASS_ID})*)\))?"
)
LEGACY_SCENARIO = re.compile(rf"({PASS_ID})-({NUMBER})(?=\s*[,;]|$)")
TEST_HEADERS = (
    "Test #",
    "Scenario",
    "Expected result",
    "Requirements",
    "Test",
    "Failure check",
    "File broken",
)
REQUIREMENT_HEADERS = (
    "#",
    "Spec section",
    "Requirement",
    "In the code?",
    "What's missing",
)
CRITERIA = ("Expected result", "Failure check")
FOLLOWUPS_PATH = Path("docs/feature-notes/followups.md")
# Each table field holds one kind of row, numbered across the whole plan.
TABLE_FIELDS = {
    "Requirements": ("requirement", f"R({NUMBER})", REQUIREMENT_HEADERS),
    "Backend tests": ("backend", f"({NUMBER})", TEST_HEADERS),
    "Frontend tests": ("frontend", f"({NUMBER})", TEST_HEADERS),
}
WORK = "Work to do"
GROUP_FIELDS = (*TABLE_FIELDS, "Also retest", WORK)
NOTHING = "None."

Key = tuple[str, int]


def name(key: Key) -> str:
    kind, number = key
    return f"R{number}" if kind == "requirement" else f"{kind} row {number}"


def plain(value: str) -> str:
    value = re.sub(r"<(?:br|/p)\b[^>]*>", " ", value, flags=re.IGNORECASE)
    value = re.sub(r"</?[a-z][^>]*>", "", value, flags=re.IGNORECASE)
    return " ".join(unescape(value).split())


def meaningful(value: str) -> bool:
    return any(character.isalnum() for character in value)


def reporter(issues, document, line, label):
    def report(message):
        issues.append(f"{document.path}:{line}: {label}: {message}")

    return report


@dataclass(frozen=True)
class Document:
    path: Path
    text: str
    line: int = 1

    @classmethod
    def read(cls, path: Path) -> "Document":
        content = path.read_text(encoding="utf-8-sig")
        # Keep comments out of structural checks without shifting diagnostics.
        content = re.sub(
            r"<!--.*?-->",
            lambda match: "\n" * match[0].count("\n"),
            content,
            flags=re.DOTALL,
        )
        return cls(path, content)

    def line_at(self, offset: int) -> int:
        return self.line + self.text.count("\n", 0, offset)

    def section(self, title: str) -> "Document | None":
        headings = list(
            re.finditer(r"^(#{1,6})[ \t]+(.+?)[ \t]*$", self.text, re.MULTILINE)
        )
        for index, heading in enumerate(headings):
            if re.fullmatch(title, heading[2], re.IGNORECASE):
                end = next(
                    (
                        other.start()
                        for other in headings[index + 1 :]
                        if len(other[1]) <= len(heading[1])
                    ),
                    len(self.text),
                )
                return Document(
                    self.path,
                    self.text[heading.end() : end],
                    self.line_at(heading.end()),
                )
        return None


@dataclass(frozen=True)
class Row:
    line: int
    fields: dict[str, str]
    markdown: bool


@dataclass(frozen=True)
class Group:
    number: int
    line: int
    fields: dict[str, Document]


@dataclass(frozen=True)
class Deferral:
    line: int
    assignments: tuple[Key, ...]
    partial_requirements: tuple[Key, ...]
    pending: frozenset[str]


def table_rows(section: Document, issues: list[str]):
    """Yield rows and table boundaries for HTML and existing Markdown tables."""
    html_tables = re.finditer(
        r"<table\b[^>]*>(.*?)</table\s*>", section.text, re.IGNORECASE | re.DOTALL
    )
    markdown_text = section.text
    tables = []
    for table in html_tables:
        rows = []
        for row in re.finditer(
            r"<tr\b[^>]*>(.*?)</tr\s*>", table[1], re.IGNORECASE | re.DOTALL
        ):
            line = section.line_at(table.start(1) + row.start())
            cells = re.findall(
                r"<(th|td)\b[^>]*>(.*?)</\1\s*>", row[1], re.IGNORECASE | re.DOTALL
            )
            if len(cells) != len(re.findall(r"<t[hd]\b", row[1], re.IGNORECASE)):
                issues.append(f"{section.path}:{line}: unclosed HTML table cell")
            rows.append((line, [plain(value) for _, value in cells]))
        if len(rows) != len(re.findall(r"<tr\b", table[1], re.IGNORECASE)):
            issues.append(
                f"{section.path}:{section.line_at(table.start())}: unclosed HTML table row"
            )
        tables.append((section.line_at(table.start()), rows, False))
        start, end = table.span()
        masked = re.sub(r"[^\n]", " ", markdown_text[start:end])
        markdown_text = markdown_text[:start] + masked + markdown_text[end:]

    unclosed = re.search(r"<table\b", markdown_text, re.IGNORECASE)
    if unclosed:
        issues.append(
            f"{section.path}:{section.line_at(unclosed.start())}: unclosed HTML table"
        )

    for table in re.finditer(
        r"(?:^[ \t]*\|[^\n]*(?:\n|$))+", markdown_text, re.MULTILINE
    ):
        rows = []
        for line, source in enumerate(
            table[0].splitlines(), section.line_at(table.start())
        ):
            cells = re.split(r"(?<!\\)\|", source.strip()[1:])
            if cells[-1] == "":
                cells.pop()
            cells = [
                plain(cell.replace(r"\|", "|").strip().strip("*`")) for cell in cells
            ]
            if cells and all(re.fullmatch(r":?-+:?", cell) for cell in cells):
                continue
            rows.append((line, cells))
        tables.append((section.line_at(table.start()), rows, True))

    yield from sorted(tables, key=lambda table: table[0])


def numbered_rows(section, identifier, headers, issues):
    rows = {}
    tables = list(table_rows(section, issues))
    if not tables:
        issues.append(f"{section.path}:{section.line}: missing {headers[0]!r} table")
    for line, table, markdown in tables:
        if not table:
            issues.append(f"{section.path}:{line}: table has no header")
            continue
        header_line, columns = table[0]
        missing = set(headers) - set(columns)
        if missing or len(columns) != len(set(columns)):
            problems = []
            if missing:
                problems.append(f"missing columns {', '.join(sorted(missing))}")
            if len(columns) != len(set(columns)):
                problems.append("duplicate column names")
            issues.append(f"{section.path}:{header_line}: {'; '.join(problems)}")
            continue
        for row_line, cells in table[1:]:
            if len(cells) != len(columns):
                issues.append(
                    f"{section.path}:{row_line}: expected {len(columns)} cells, found {len(cells)}"
                )
                continue
            fields = dict(zip(columns, cells, strict=True))
            value = fields[headers[0]]
            match = re.fullmatch(identifier, value)
            if not match:
                issues.append(
                    f"{section.path}:{row_line}: invalid {headers[0]} identifier {value!r}"
                )
                continue
            number = int(match[1])
            if number in rows:
                issues.append(
                    f"{section.path}:{row_line}: duplicate {headers[0]} identifier {value} "
                    f"(first defined on line {rows[number].line})"
                )
                continue
            rows[number] = Row(row_line, fields, markdown)
    return rows


def resolve_reference(plan: Path, reference: str) -> Path:
    path = Path(reference)
    if path.is_absolute():
        return path
    return next(
        (
            parent / path
            for parent in plan.resolve().parents
            if (parent / path).is_file()
        ),
        plan.parent / path,
    )


def pass_id(document: Document) -> str | None:
    title = re.search(rf"^#\s+({PASS_ID})\b", document.text, re.MULTILINE)
    if title:
        return title[1]
    filename = re.match(rf"({PASS_ID})-", document.path.name)
    return filename[1] if filename else None


def specification_reference(plan: Document) -> str | None:
    match = re.search(
        r"^\*\*Page specification:\*\*[ \t]+`([^`\n]+)`", plan.text, re.MULTILINE
    )
    return match[1] if match else None


def require_section(document, pattern, label, issues):
    section = document.section(pattern)
    if section is None:
        issues.append(f"{document.path}: missing {label} section")
    return section or Document(document.path, "")


def number_list(value, prefix, known, report):
    """Resolve lists and ranges without expanding a range past the document's IDs."""
    result = []
    for item in re.split(SEPARATOR, value.strip()):
        match = re.fullmatch(
            rf"{prefix}({NUMBER})(?:\s*(?:[-–—]|\bto\b)\s*(?:{prefix})?({NUMBER}))?",
            item,
        )
        if not match:
            report(f"invalid reference {item!r}")
            continue
        start, end = int(match[1]), int(match[2] or match[1])
        if end < start:
            report(f"reversed range {item!r}")
            continue
        present = sorted(number for number in known if start <= number <= end)
        if len(present) != end - start + 1:
            report(
                f"reference {item!r} includes undefined identifiers"
                if match[2]
                else f"unknown reference {item!r}"
            )
        result.extend(present)
    return result


def test_references(value, known, report):
    result = []
    for clause in value.split(";"):
        typed = re.search(
            r"\b(backend|frontend)\s+rows?\s+(.+)", clause.strip(), re.IGNORECASE
        )
        if typed:
            kind = typed[1].lower()
            numbers = number_list(typed[2], "", known[kind], report)
            result.extend((kind, number) for number in numbers)
    return result


def bullets(section):
    entries = list(re.finditer(r"^ {0,3}-[ \t]+", section.text, re.MULTILINE))
    for index, entry in enumerate(entries):
        end = (
            entries[index + 1].start()
            if index + 1 < len(entries)
            else len(section.text)
        )
        label = re.match(r"\*\*(.+?)\*\*", section.text[entry.end() : end], re.DOTALL)
        if label:
            yield (
                section.line_at(entry.start()),
                plain(label[1]),
                section.text[entry.end() + label.end() : end],
            )


def followup_dependencies(followups, plan, page):
    section = followups.section(r"Deferred Feature Pass Work") if followups else None
    if section is None:
        return []
    entries = []
    for _, label, body in bullets(section):
        if not re.match(rf"{page}\b", label) or plan.path.name not in body:
            continue
        match = re.search(
            r"\bResolved by:\s*(.*?)\bRemaining:\s*(.*)",
            body,
            re.DOTALL | re.IGNORECASE,
        )
        if match and meaningful(match[2]):
            entries.append(set(re.findall(rf"\b{PASS_ID}\b", match[1])))
    return entries


def approved_deferrals(plan, blocked, page, known, followups, legacy, issues):
    recorded = followup_dependencies(followups, plan, page)
    deferrals = []
    for line, label, body in bullets(blocked):
        report = reporter(issues, plan, line, f"Blocked entry {label!r}")
        entries = re.findall(
            r"\*(Dependency|Remaining|Criteria pending):\*\s*(.*?)(?=\*(?:Dependency|Remaining|Criteria pending):\*|$)",
            body,
            re.DOTALL | re.IGNORECASE,
        )
        fields = {key.lower(): value.strip() for key, value in entries}
        if len(fields) != len(entries):
            report("duplicate deferral fields")
            continue
        dependencies = frozenset(
            re.findall(rf"\b{PASS_ID}\b", fields.get("dependency", body))
        ) - {page}
        mirrored = bool(dependencies) and any(
            dependencies <= entry for entry in recorded
        )
        legacy_entry = legacy and not fields and mirrored
        if not fields and not legacy_entry:
            continue  # An open question is not an approval.
        if not dependencies or not (
            legacy_entry or meaningful(fields.get("remaining", ""))
        ):
            report(
                "approved deferral needs a dependency on another feature pass and remaining work"
            )
            continue
        if not legacy_entry and "dependency" not in fields:
            report("approved deferral is missing its Dependency field")
            continue
        if not mirrored:
            report(
                "approved deferral has no matching entry in Deferred Feature Pass Work"
            )
            continue

        # The label can name the part of a requirement affected by deferred rows.
        # Only an unqualified requirement ID assigns the entire requirement to Blocked.
        whole, partial = [], []
        for clause in label.split(";"):
            partial_prefix = re.search(r"\bpart of\b", clause, re.IGNORECASE)
            for reference in re.finditer(rf"\bR({NUMBER})\b", clause):
                number = int(reference[1])
                if number not in known["requirement"]:
                    report(f"unknown requirement R{number}")
                elif partial_prefix and reference.start() > partial_prefix.start():
                    partial.append(("requirement", number))
                else:
                    whole.append(("requirement", number))
        tests = test_references(label.rstrip(").:"), known, report)
        if not whole and not tests:
            report(
                "approved deferral must name a plan requirement or test case in its label"
            )
        if partial and not tests:
            report("a partly deferred requirement must name its deferred test cases")

        pending_text = fields.get("criteria pending", "").lower()
        pending = frozenset(
            criterion
            for criterion in CRITERIA
            if re.search(rf"\b{criterion.lower()}\b", pending_text)
        )
        if "criteria pending" in fields and (not pending or not tests):
            report(
                "Criteria pending must name Expected result or Failure check for deferred test cases"
            )
        for field in (
            "test",
            "file broken",
            "scenario",
            "requirements",
            "in the code",
        ):
            if re.search(
                rf"(?:^|[;,]|\band\b)\s*(?:the\s+)?{field}[:?]?(?=\s*(?:[;,.)]|\band\b|$))",
                pending_text,
            ):
                report(f"Criteria pending cannot waive {field!r}")
        deferrals.append(Deferral(line, tuple(whole + tests), tuple(partial), pending))
    return deferrals


def check_tests(plan, page, scenarios, known, issues):
    requirements_by_test = {}
    referenced_scenarios = set()
    for kind in ("backend", "frontend"):
        for number, row in known[kind].items():
            key = (kind, number)

            report = reporter(issues, plan, row.line, name(key))
            value = row.fields["Scenario"]
            scenario = SCENARIO.fullmatch(value)
            legacy = LEGACY_SCENARIO.match(value) if row.markdown else None
            if legacy and re.search(rf"\b{PASS_ID}-\d+\b", value[legacy.end() :]):
                legacy = None
            if not (scenario or legacy):
                report(f"expected exactly one specification scenario, found {value!r}")
            else:
                reference = scenario or legacy
                scenario_number = int(reference[2])
                if reference[1] != page:
                    report(f"scenario belongs to {reference[1]}; expected {page}")
                elif scenario_number not in scenarios:
                    report(
                        f"{page} scenario {reference[2]} does not exist in the specification"
                    )
                else:
                    referenced_scenarios.add(scenario_number)
            if scenario and scenario[3]:
                shared = re.findall(PASS_ID, scenario[3])
                if page in shared or len(shared) != len(set(shared)):
                    report("shared page IDs must be distinct and exclude this page")

            requirements = row.fields["Requirements"]
            if not requirements:
                report("must reference at least one plan requirement")
                requirements_by_test[key] = set()
                continue
            references = number_list(requirements, "R", known["requirement"], report)
            requirements_by_test[key] = {
                ("requirement", requirement) for requirement in references
            }

    return requirements_by_test, referenced_scenarios


def split_fields(section):
    """Return the text before the first bold field label, and each labelled field."""
    labels = list(
        re.finditer(r"^\*\*([^*\n]+?):\*\*[ \t]*", section.text, re.MULTILINE)
    )
    fields = []
    for index, label in enumerate(labels):
        end = labels[index + 1].start() if index + 1 < len(labels) else None
        fields.append(
            (
                label[1],
                Document(
                    section.path,
                    section.text[label.end() : end],
                    section.line_at(label.end()),
                ),
            )
        )
    intro = section.text[: labels[0].start()] if labels else section.text
    return Document(section.path, intro, section.line), fields


def parse_groups(section, issues):
    headings = list(re.finditer(r"^###[ \t]+(.+?)[ \t]*$", section.text, re.MULTILINE))
    groups = []
    for index, heading in enumerate(headings):
        line = section.line_at(heading.start())
        title = re.fullmatch(rf"Group\s+({NUMBER})\s+[-–—]\s+\S.*", heading[1])
        if not title:
            issues.append(
                f"{section.path}:{line}: Section 1 heading {heading[1]!r} must read "
                "'Group N — Name'"
            )
            continue
        number = int(title[1])
        end = headings[index + 1].start() if index + 1 < len(headings) else None
        body = Document(
            section.path,
            section.text[heading.end() : end],
            section.line_at(heading.end()),
        )
        fields = {}
        for label, field in split_fields(body)[1]:
            report = reporter(issues, section, field.line, f"Group {number}")
            if label not in GROUP_FIELDS:
                report(f"unexpected {label} field")
            elif label in fields:
                report(f"duplicate {label} field")
            else:
                fields[label] = field
        for label in GROUP_FIELDS:
            if label != WORK and label not in fields:
                issues.append(
                    f"{section.path}:{line}: Group {number}: missing {label} field"
                )
        groups.append(Group(number, line, fields))

    positions = set()
    for index, group in enumerate(groups):
        if group.number in positions:
            issues.append(
                f"{section.path}:{group.line}: duplicate Group {group.number}"
            )
        elif index and group.number < groups[index - 1].number:
            issues.append(
                f"{section.path}:{group.line}: Group {group.number} is out of numbered order"
            )
        positions.add(group.number)
    return groups


def field_rows(label, field, issues):
    """Read one table field, which holds its rows or reads None."""
    if field.text.strip() == NOTHING:
        return {}
    _, identifier, headers = TABLE_FIELDS[label]
    return numbered_rows(field, identifier, headers, issues)


def collect_rows(groups, blocked_fields, issues):
    """Gather every row by kind, with the groups that hold it and the rows in Blocked."""
    known = {kind: {} for kind, _, _ in TABLE_FIELDS.values()}
    assignments = defaultdict(list)
    blocked_rows = {}
    for index, group in enumerate(groups):
        for label in TABLE_FIELDS:
            if label not in group.fields:
                continue
            kind = TABLE_FIELDS[label][0]
            for number, row in field_rows(label, group.fields[label], issues).items():
                known[kind].setdefault(number, row)
                assignments[kind, number].append((index, row.line))
    for label, field in blocked_fields:
        if label not in TABLE_FIELDS:
            issues.append(
                f"{field.path}:{field.line}: Blocked: unexpected {label} field"
            )
            continue
        kind = TABLE_FIELDS[label][0]
        for number, row in field_rows(label, field, issues).items():
            known[kind].setdefault(number, row)
            if (kind, number) in blocked_rows:
                issues.append(
                    f"{field.path}:{row.line}: {name((kind, number))} is in Blocked twice"
                )
            blocked_rows.setdefault((kind, number), row.line)
    return known, assignments, blocked_rows


def check_work(plan, groups, gate, issues):
    """Every group lists its remaining work. A finished plan has no Work to do fields."""
    if gate in "DE" and not any(WORK in group.fields for group in groups):
        return
    for group in groups:
        report = reporter(issues, plan, group.line, f"Group {group.number}")
        if WORK not in group.fields:
            report(f"missing {WORK} field")
            continue
        value = group.fields[WORK].text.strip()
        if not meaningful(value):
            report(f"{WORK} must list the remaining work or read {NOTHING!r}")
        elif gate in "DE" and value != NOTHING:
            report(f"Gate {gate} requires {WORK} to read {NOTHING!r}")


def check_verification(plan, gate, rows, deferred, issues):
    if gate == "A":
        return
    for key, row in rows.items():
        report = reporter(issues, plan, row.line, name(key))
        if key[0] == "requirement":
            state = row.fields["In the code?"].lower()
            if state not in {"yes", "partly", "no"}:
                report("In the code? must be Yes, Partly, or No")
            elif key in deferred and state == "yes":
                report("deferred requirement is marked complete (In the code? is Yes)")
            elif gate in "CDE" and key not in deferred and state != "yes":
                report(f"Gate {gate} requires In the code? = Yes")
            continue

        pending = deferred[key].pending if key in deferred else ()
        for criterion in CRITERIA:
            if criterion not in pending and not meaningful(row.fields[criterion]):
                report(f"missing {criterion}")
        if gate == "B":
            continue

        complete_fields = {
            "Test": meaningful(row.fields["Test"]),
            "File broken": meaningful(row.fields["File broken"])
            or row.fields["File broken"] == "—",
        }
        if key in deferred:
            if all(complete_fields.values()):
                report("deferred test case is marked complete")
        else:
            missing = ", ".join(
                field for field, present in complete_fields.items() if not present
            )
            if missing:
                report(f"Gate {gate} requires {missing}")


def check_placement(
    plan,
    rows,
    requirements_by_test,
    groups,
    assignments,
    blocked_rows,
    deferrals,
    issues,
):
    deferred = {}
    for deferral in deferrals:
        for key in deferral.assignments:
            if key in deferred:
                issues.append(
                    f"{plan.path}:{deferral.line}: {name(key)} has duplicate Blocked assignments"
                )
            deferred.setdefault(key, deferral)

        deferred_tests = [
            key for key in deferral.assignments if key[0] != "requirement"
        ]
        for requirement in deferral.partial_requirements:
            if not any(
                requirement in requirements_by_test[test] for test in deferred_tests
            ):
                issues.append(
                    f"{plan.path}:{deferral.line}: partly deferred {name(requirement)} is "
                    "not referenced by any test case named in this Blocked entry"
                )

    tests_by_requirement = defaultdict(list)
    for test, requirements in requirements_by_test.items():
        for requirement in requirements:
            tests_by_requirement[requirement].append(test)

    for key, row in rows.items():
        if key[0] == "requirement":
            tests = tests_by_requirement[key]
            if not tests:
                issues.append(
                    f"{plan.path}:{row.line}: {name(key)} is not referenced by any test case"
                )
            elif key in deferred and any(test not in deferred for test in tests):
                issues.append(
                    f"{plan.path}:{deferred[key].line}: {name(key)} is listed as fully deferred "
                    "but has non-deferred test cases"
                )
            elif key not in deferred and all(test in deferred for test in tests):
                issues.append(
                    f"{plan.path}:{row.line}: {name(key)} has only deferred test cases"
                )

        assigned = assignments[key]
        if key in deferred or (assigned and key in blocked_rows):
            for _, line in assigned:
                issues.append(
                    f"{plan.path}:{line}: {name(key)} is assigned to a work group and Blocked"
                )
        elif not assigned:
            issues.append(
                f"{plan.path}:{row.line}: {name(key)} has no work-group assignment"
            )
        if len(assigned) > 1:
            locations = ", ".join(
                f"Group {groups[index].number} (line {line})"
                for index, line in assigned
            )
            issues.append(
                f"{plan.path}:{assigned[-1][1]}: {name(key)} has duplicate work-group assignments: {locations}"
            )

    if groups:
        for test, requirements in requirements_by_test.items():
            if test in deferred or not requirements or len(assignments[test]) != 1:
                continue
            if any(
                len(assignments[requirement]) != 1 or requirement in deferred
                for requirement in requirements
            ):
                continue
            expected = max(
                assignments[requirement][0][0] for requirement in requirements
            )
            actual, line = assignments[test][0]
            if actual != expected:
                issues.append(
                    f"{plan.path}:{line}: {name(test)} is in Group {groups[actual].number}; "
                    f"its requirements place it in Group {groups[expected].number}"
                )
    return deferred


def validate(
    plan: Document,
    specification: Document,
    gate: str,
    followups: Document | None = None,
) -> list[str]:
    issues = []
    page = pass_id(plan)
    reference = specification_reference(plan)
    if page is None:
        issues.append(f"{plan.path}: no feature pass ID in the title or filename")
    if reference is None:
        issues.append(f"{plan.path}: missing Page specification reference")
    elif (
        resolve_reference(plan.path, reference).resolve()
        != specification.path.resolve()
    ):
        issues.append(
            f"{plan.path}: Page specification reference {reference!r} does not identify {specification.path}"
        )
    specification_page = pass_id(specification)
    if page and specification_page != page:
        issues.append(
            f"{specification.path}: specification ID {specification_page!r} does not match plan ID {page}"
        )

    scenario_section = require_section(
        specification, r"[45]\.\s+Tests & Edge Cases", "Tests & Edge Cases", issues
    )
    scenarios = numbered_rows(
        scenario_section, f"({NUMBER})", ("#", "Scenario", "Expected result"), issues
    )
    if not scenarios:
        issues.append(
            f"{specification.path}:{scenario_section.line}: no specification scenarios found"
        )

    work_groups = require_section(plan, r"1\.\s+Work groups", "1 Work groups", issues)
    groups = parse_groups(work_groups, issues)
    if not groups:
        issues.append(f"{plan.path}:{work_groups.line}: no work groups found")
    blocked, blocked_fields = split_fields(
        require_section(plan, r"2\.\s+Blocked", "2 Blocked", issues)
    )
    known, assignments, blocked_rows = collect_rows(groups, blocked_fields, issues)
    if not known["requirement"]:
        issues.append(f"{plan.path}: no plan requirements found")
    rows = {
        (kind, number): row
        for kind, table in known.items()
        for number, row in table.items()
    }
    requirements, referenced_scenarios = check_tests(
        plan, page, scenarios, known, issues
    )
    for number, scenario in scenarios.items():
        if number not in referenced_scenarios:
            issues.append(
                f"{specification.path}:{scenario.line}: {specification_page} scenario {number} "
                f"is not referenced by any test case in {plan.path}"
            )
    legacy = any(row.markdown for row in rows.values())
    deferrals = approved_deferrals(
        plan, blocked, page, known, followups, legacy, issues
    )
    check_work(plan, groups, gate, issues)
    deferred = check_placement(
        plan,
        rows,
        requirements,
        groups,
        assignments,
        blocked_rows,
        deferrals,
        issues,
    )
    check_verification(plan, gate, rows, deferred, issues)
    return issues


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path, help="path to the Feature Pass Plan")
    parser.add_argument(
        "--gate",
        required=True,
        type=str.upper,
        choices=list("ABCDE"),
        help="gate checkpoint to validate (C checks completion)",
    )
    parser.add_argument(
        "--spec",
        type=Path,
        help="specification path (defaults to the plan's Page specification reference)",
    )
    parser.add_argument(
        "--followups",
        type=Path,
        help=f"deferral log path (defaults to {FOLLOWUPS_PATH})",
    )
    args = parser.parse_args(argv)
    try:
        plan = Document.read(args.plan)
        reference = specification_reference(plan)
        if not args.spec and not reference:
            print(f"{plan.path}: missing Page specification reference", file=sys.stderr)
            return 1
        specification = Document.read(
            args.spec or resolve_reference(plan.path, reference)
        )
        followups_path = args.followups or resolve_reference(
            plan.path, str(FOLLOWUPS_PATH)
        )
        followups = (
            Document.read(followups_path)
            if args.followups or followups_path.is_file()
            else None
        )
    except (OSError, UnicodeError) as error:
        print(error, file=sys.stderr)
        return 2

    issues = validate(plan, specification, args.gate, followups)
    if issues:
        print("\n".join(issues), file=sys.stderr)
        return 1
    print(f"{plan.path}: structural validation passed for Gate {args.gate}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
