# [Page Name]

Use this template for one distinct page experience. Keep the five main sections;
remove all instructional text and sample rows when writing a page. Add only the
subsections the page needs, numbered within their main section (for example,
3.1, 3.2). See
[docs/production-readiness/feature-pages/pages/admin/F30-official-game-manage-spec.md](pages/admin/F30-official-game-manage-spec.md) for a
completed example of this format. Save a new specification as
`<page ID>-<page name>-spec.md` under `pages/player-facing/` for a page players
or visitors see, or under `pages/admin/` for a staff page.

Before writing, review the relevant frontend and backend behavior, existing
documentation, feature notes, and tests. Verify established decisions before
calling something unresolved. Code shows what is implemented; it does not, by
itself, approve a product requirement. For every page, review related page
specifications and existing shared business rules. Identify which document owns
shared functionality. Describe this page's responsibilities and page-specific
test scenarios; reference the owning document instead of duplicating shared
rules, processes, or test scenarios. Check related specifications for
contradictions, and record genuine conflicts with supporting evidence under
Open Items to Resolve.

## 1. Existing Route(s)

- `[Route to this page]`

[List other routes for the same page experience. Note redirects or aliases
without giving them a separate page specification.]

## 2. Purpose

[Say who uses this page, why it exists, and what they accomplish here. Keep the
description in product terms.]

## 3. Functional Requirements

[State what users can do on this page and the established rules and decisions
that govern it. Organize the requirements into numbered subsections by
capability, keeping each capability's actions, rules, restrictions,
conditions, exceptions, and results together. State each rule once; put
verification scenarios and expected results in section 4. Avoid technical
implementation detail.]

### 3.1. [Capability]

[Describe what users can do, the rules that govern it, and the result. Add,
rename, or remove subsections as needed.]

## 4. Tests & Edge Cases

Derive scenarios from the Functional Requirements section, covering every
requirement, including normal use, edge cases, failures, and recovery. Each
expected result must be specific and verifiable. Document these scenarios for
future verification; do not run tests or claim scenarios have passed. Group
related scenarios by the functionality they verify, and number the rows
consecutively. Write the table in this HTML form so it stays readable in every
viewer; keep each cell's style as shown.

<table border="1" cellpadding="0" cellspacing="0" style="width: 100%; table-layout: fixed; border-collapse: collapse; border: 1px solid #777;">
  <thead>
    <tr>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 3rem; text-align: center;">#</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; width: 40%; text-align: left;">Scenario</th>
      <th style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: left;">Expected result</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; text-align: center; vertical-align: top;">1</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">[User action or relevant condition.]</td>
      <td style="border: 1px solid #777; padding: 6px 10px; white-space: normal; overflow-wrap: anywhere; vertical-align: top;">[Observable result the requirements establish.]</td>
    </tr>
  </tbody>
</table>

## 5. Open Items to Resolve

Every item here must identify a genuine unresolved product decision, conflict
between established requirements, or implementation gap. Reference the
documentation or code supporting the finding. Do not invent speculative issues
or reopen established decisions without evidence. State what needs resolution
without inventing an expected result. If there are no open items, write
**None**.
