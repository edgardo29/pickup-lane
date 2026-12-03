// A saved venue's address on one line, as the venue picker and the pages that
// use it show it.
export function formatVenueAddress(venue) {
  const stateLine = [venue.state, venue.postal_code].filter(Boolean).join(' ')
  return [venue.address_line_1, venue.city, stateLine].filter(Boolean).join(', ')
}
