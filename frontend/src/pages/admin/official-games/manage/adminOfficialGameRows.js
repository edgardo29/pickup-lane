// The roster, bookings, waitlist, and change request endpoints each answer with
// one page of rows; the backend accepts at most 100 rows per page. The caller's
// listPage reads one page and returns its rows.
const ROWS_PER_PAGE = 100

// Requests page after page until a short page shows nothing is left, so
// counts and lists cover every row of the game.
export async function loadEveryAdminOfficialGameRow(listPage) {
  const rows = []

  for (;;) {
    const page = await listPage({ limit: ROWS_PER_PAGE, offset: rows.length })
    rows.push(...page)

    if (page.length < ROWS_PER_PAGE) {
      return rows
    }
  }
}
