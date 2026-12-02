# F28 — Official Games Feature Pass Plan

**Page specification:** `docs/production-readiness/feature-pages/pages/admin/F28-official-games-spec.md`  
**Endpoints:** `GET /admin/official-games`

## 1. Page requirements

| # | Spec section | Requirement | In the code? | What's missing |
|---|---|---|---|---|
| R1 | 3.1 | Six tabs: Active (active games with open spots), Full (active games at capacity), Completed, Cancelled, Expired, Removed | Yes | — |
| R2 | 3.1 | Changing the tab reloads the list | Yes | — |
| R3 | 3.2 | Search by title, venue, city, or part of a state's name after three or more characters and a short pause; **Clear search** returns to the unsearched list | Yes | — |
| R4 | 3.2 | A single date shows only games on that local game date | Yes | — |
| R5 | 3.3 | Cards are grouped by local game date | Yes | — |
| R6 | 3.3 | A card shows the venue photo, or a placeholder when there is none | Yes | — |
| R7 | 3.3 | A card shows title, location, time range, and format details | Yes | — |
| R8 | 3.3 | A card shows booked spots out of total spots, and price | Yes | — |
| R9 | 3.3 | **Missing host** appears on active games that have no assigned host | Yes | — |
| R10 | 3.3 | Selecting a card opens Official Game Manage | Yes | — |
| R11 | 3.4 | Games load in batches of 24; **Load More** adds the next batch | Yes | — |
| R12 | 4.1 | Only published official games appear; community and deleted games never appear | Yes | — |
| R13 | 4.1 | Cancelled, expired, and removed games stay in their tabs | Yes | — |
| R14 | 4.2 | Active and Full list the soonest games first; the other tabs list the most recent first | Yes | — |
| R15 | 4.3 | Booked spots count confirmed players and players with an active checkout hold | Yes | — |
| R16 | 4.4 | Cards offer no create, edit, or cancel controls | Yes | — |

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
| 1 | F28-1, Section 4.2 | Active lists only active official games with open spots, soonest first | R1, R14 | `test_tabs.py::test_active_lists_only_active_official_games_with_open_spots_soonest_first` | Listed full games in Active; also, separately: listed Active latest first, and listed games that are not active in Active and Full | `official_game_query_service.py` |
| 2 | F28-2, Section 4.2 | Full lists only active official games at capacity, soonest first | R1, R14 | `test_tabs.py::test_full_lists_only_active_official_games_at_capacity_soonest_first` | Listed games with open spots in Full; also, separately: listed Full latest first, and listed games that are not active in Active and Full | `official_game_query_service.py` |
| 3 | F28-2, Section 4.2 | Completed lists only completed games, most recent first | R1, R13, R14 | `test_tabs.py::test_completed_lists_only_completed_games_most_recent_first` | Listed ended games oldest first; also, separately: listed every ended game in each ended tab | `official_game_query_service.py` |
| 4 | F28-2, Section 4.2 | Cancelled lists only cancelled games, most recent first | R1, R13, R14 | `test_tabs.py::test_cancelled_lists_only_cancelled_games_most_recent_first` | Listed ended games oldest first; also, separately: listed every ended game in each ended tab | `official_game_query_service.py` |
| 5 | F28-2, Section 4.2 | Expired lists only expired games, most recent first | R1, R13, R14 | `test_tabs.py::test_expired_lists_only_expired_games_most_recent_first` | Listed ended games oldest first; also, separately: listed every ended game in each ended tab | `official_game_query_service.py` |
| 6 | F28-2, Section 4.2 | Removed lists only removed games, most recent first | R1, R13, R14 | `test_tabs.py::test_removed_lists_only_removed_games_most_recent_first` | Listed ended games oldest first; also, separately: listed every ended game in each ended tab | `official_game_query_service.py` |
| 7 | F28-3 | A title search returns matching games in the current tab | R3 | `test_search_and_date.py::test_a_title_search_returns_matching_games_in_the_current_tab` | Stopped matching the title; also, separately: searched every tab | `official_game_query_service.py` |
| 8 | F28-3 | A venue search returns matching games in the current tab | R3 | `test_search_and_date.py::test_a_venue_search_returns_matching_games_in_the_current_tab` | Stopped matching the venue name and the title, which always contains it; also, separately: searched every tab | `official_game_query_service.py` |
| 9 | F28-3 | A city search returns matching games in the current tab | R3 | `test_search_and_date.py::test_a_city_search_returns_matching_games_in_the_current_tab` | Stopped matching the city; also, separately: searched every tab | `official_game_query_service.py` |
| 10 | F28-3, Section 3.2 | Part of a state's name returns the games in that state in the current tab | R3 | `test_search_and_date.py::test_part_of_a_state_name_returns_the_games_in_that_state_in_the_current_tab` | Stopped matching state names; also, separately: searched every tab | `official_game_query_service.py` |
| 11 | F28-4 | A date returns only games on that local game date | R4 | `test_search_and_date.py::test_a_date_returns_only_games_on_that_local_game_date` | Matched the UTC date instead of the local game date | `official_game_query_service.py` |
| 12 | F28-5 | An active game without a host is marked as missing its host | R9 | `test_missing_host.py::test_an_active_game_without_a_host_is_marked_as_missing_its_host` | Never marked a missing host | `official_game_query_service.py` |
| 13 | F28-12 | A completed game without a host is not marked as missing its host | R9 | `test_missing_host.py::test_a_completed_game_without_a_host_is_not_marked_as_missing_its_host` | Marked missing hosts in every tab | `official_game_query_service.py` |
| 14 | F28-12 | A cancelled game without a host is not marked as missing its host | R9 | `test_missing_host.py::test_a_cancelled_game_without_a_host_is_not_marked_as_missing_its_host` | Marked missing hosts in every tab | `official_game_query_service.py` |
| 15 | F28-6, Section 3.4 | Games come in batches of 24, and the next games continue in order without duplicates | R11 | `test_load_more.py::test_games_come_in_batches_of_24_and_the_next_batch_continues_in_order` | The next batch repeated games starting at the last game's time; also, separately: loaded games in batches of 25 | `official_game_query_service.py` |
| 16 | Section 3.4 | A changed Load More position is refused | R11 | `test_load_more.py::test_a_changed_load_more_position_is_refused` | Skipped the signature check | `pagination_cursor.py` |
| 17 | Section 3.4 | A Load More position from another tab, search, date, or administrator is refused | R11 | `test_load_more.py::test_a_load_more_position_from_another_list_or_administrator_is_refused` | Left the tab, search, date, and administrator out of the position | `official_game_query_service.py` |
| 18 | F28-9 | A search or date with no matches returns no games and no next batch | R3, R4, R11 | `test_search_and_date.py::test_a_search_or_date_with_no_matches_returns_no_games_and_no_next_batch` | Ignored the search (search case); ignored the date (date case); also, separately: always reported a next batch | `official_game_query_service.py` |
| 19 | F28-10, Section 4.1 | A community game is not listed | R12 | `test_what_is_listed.py::test_a_community_game_is_not_listed` | Listed games of every type | `official_game_query_service.py` |
| 20 | F28-10, Section 4.1 | A deleted official game is not listed | R12 | `test_what_is_listed.py::test_a_deleted_official_game_is_not_listed` | Listed deleted games | `official_game_query_service.py` |
| 21 | Section 4.1 | An unpublished official game is not listed | R12 | `test_what_is_listed.py::test_an_unpublished_official_game_is_not_listed` | Listed unpublished games | `official_game_query_service.py` |
| 22 | Section 4.3 | Booked spots count confirmed players, including players added by staff, and players whose checkout hold has not expired | R8, R15 | `test_booked_spots.py::test_booked_spots_count_confirmed_players_and_active_checkout_holds` | Counted only confirmed players; also, separately: left out players added by staff, left out holds waiting on card authentication, left out a guest whose own payment hold is active, and ended holds one second early | `official_game_query_service.py` |
| 23 | Section 4.3 | A checkout hold is not counted as booked from the moment it expires | R8, R15 | `test_booked_spots.py::test_an_expired_checkout_hold_is_not_counted_as_booked` | Counted every place waiting for payment, as before the fix; also, separately: counted a hold at the moment it expires | `official_game_query_service.py` |
| 24 | Section 3.1, Section 4.3 | A game filled only by expired checkout holds stays in Active, not Full | R1, R15 | `test_booked_spots.py::test_a_game_filled_only_by_expired_checkout_holds_stays_in_active` | Split Active and Full by the count from before the fix | `official_game_query_service.py` |
| 25 | Section 3.3 | A card carries the venue's photo when the venue has one | R6 | `test_venue_photo.py::test_a_card_carries_the_venue_photo_when_the_venue_has_one` | Left the photo link off the card | `official_game_query_service.py` |
| 26 | Section 3.3 | A card has no photo when the venue has none | R6 | `test_venue_photo.py::test_a_card_has_no_photo_when_the_venue_has_none` | Gave venues without a photo a default photo link | `official_game_query_service.py` |
| 27 | Section 3.4 | A batch size the browser asks for is ignored; games still come in batches of 24 | R11 | `test_load_more.py::test_a_batch_size_the_browser_asks_for_is_ignored` | Honored the batch size the browser asks for | `admin_official_game_routes.py` |
| 28 | Section 3.3 | An expired or removed game without a host is not marked as missing its host | R9 | `test_missing_host.py::test_an_expired_or_removed_game_without_a_host_is_not_marked_as_missing_its_host` | Marked missing hosts in every tab | `official_game_query_service.py` |
| 29 | Section 4.3 | Places that hold no spot are not counted: players who left on time or late, players removed by staff, refunded places, and waitlisted players | R8, R15 | `test_booked_spots.py::test_places_that_hold_no_spot_are_not_counted` | Counted one kind of place that holds no spot, checked separately for cancelled, late-cancelled, removed, refunded, and waitlisted places | `official_game_query_service.py` |

### 2.2 Frontend tests

| Test # | Scenario | Expected result | Requirements | Test | Failure check | File broken |
|---|---|---|---|---|---|---|
| 1 | F28-1 | Opening the page shows active official games grouped by local game date, in the order received | R1, R5 | `F28-1: opening the page shows active official games grouped by local game date, in the order received` | Grouped cards by their UTC date; also, separately: opened on the Full tab, and reversed the cards within each date | `AdminOfficialGamesList.jsx`; the Full tab check: `AdminOfficialGamesPage.jsx` |
| 2 | F28-2 | Choosing a tab reloads the list for that tab from the first batch | R1, R2 | `F28-2: choosing a tab reloads the list for that tab from the first batch` | Changing the tab did not reload the list; also, separately: kept the earlier tab's cards when loading the new tab | `AdminOfficialGamesPage.jsx` |
| 3 | F28-3 | Three or more characters, after a short pause, search the current tab | R3 | `F28-3: three or more characters, after a short pause, search the current tab` | Searched without waiting for a pause; also, separately: searched the Active tab instead of the current tab | `AdminOfficialGamesPage.jsx` |
| 4 | Section 3.2 | **Clear search** returns to the unsearched list | R3 | `Clear search returns to the unsearched list` | Clear search kept the typed search | `AdminOfficialGamesPage.jsx` |
| 5 | F28-4 | Choosing a date shows only games on that date | R4 | `F28-4: choosing a date shows only games on that date` | Left the date out of the request | `adminOfficialGamesApi.js` |
| 6 | F28-4 | Clearing the date restores all dates | R4 | `F28-4: clearing the date restores all dates` | Clearing the date kept the old date | `AdminOfficialGamesPage.jsx` |
| 7 | F28-5 | An active game without a host shows Missing host | R9 | `F28-5: an active game without a host shows Missing host` | Hid the placeholder and its label from screen readers, as before the fix | `AdminOfficialGamesList.jsx` |
| 8 | F28-12 | A completed or cancelled game without a host shows no Missing host label | R9 | `F28-12: a %s game without a host shows no Missing host label` | Showed Missing host on every game without a host | `AdminOfficialGamesList.jsx` |
| 9 | Section 3.3 | A card shows the venue photo, title, location, time range, format details, booked out of total spots, and price | R6, R7, R8 | `a card shows the venue photo, title, location, time range, format details, booked out of total spots, and price` | Showed total spots before booked spots; also, separately: left the venue photo off the card, showed a fixed title, the city without the state, only the start time, the format details without the setting, and the price in cents | `AdminOfficialGamesList.jsx` |
| 10 | Section 3.3 | A card without a venue photo shows the placeholder | R6 | `a card without a venue photo shows the placeholder` | Showed a photo even when the venue has none | `AdminOfficialGamesList.jsx` |
| 11 | F28-11 | A venue photo that cannot be loaded is replaced by the placeholder, and the photo is not reported as missing | R6 | `F28-11: a venue photo that cannot be loaded is replaced by the placeholder, and the photo is not reported as missing` | Kept the broken photo, as before the fix; also, separately: labeled the failed photo "Missing photo" | `AdminOfficialGamesList.jsx` |
| 12 | F28-6 | **Load More** appends the next games without duplicates | R11 | `F28-6: Load More appends the next games without duplicates` | Replaced the loaded cards with the next batch; also, separately: Load More fetched the first batch again | `AdminOfficialGamesPage.jsx` |
| 13 | F28-7 | Selecting a card opens Official Game Manage for that game | R10 | `F28-7: selecting a card opens Official Game Manage for that game` | Cards linked to the list instead of the game | `AdminOfficialGamesList.jsx` |
| 14 | F28-8 | Fewer than three characters leave the list unsearched | R3 | `F28-8: fewer than three characters leave the list unsearched` | Searched from two characters | `AdminOfficialGamesPage.jsx` |
| 15 | F28-9 | "No official games found" appears with no Load More control | R3, R4, R11 | `F28-9: a %s with no matches shows "No official games found" with no Load More control` | Showed Load More with no games; also, separately: left out the "No official games found" message | `AdminOfficialGamesPage.jsx`; the message check: `AdminOfficialGamesList.jsx` |
| 16 | F28-13 | A failed first load shows an error | R1 | `F28-13: a failed first load shows an error` | Hid the load error | `AdminOfficialGamesPage.jsx` |
| 17 | F28-13 | A failed Load More shows an error and keeps the loaded cards | R11 | `F28-13: a failed Load More shows an error and keeps the loaded cards` | Cleared the cards when Load More failed; also, separately: showed no error when Load More failed | `AdminOfficialGamesPage.jsx` |
| 18 | F28-14 | A late response for the earlier tab does not change the list | R2 | `F28-14: a late response for the earlier tab does not change the list` | Applied late responses | `AdminOfficialGamesPage.jsx` |
| 19 | F28-14 | A late response for the earlier search does not change the list | R3 | `F28-14: a late response for the earlier search does not change the list` | Applied late responses | `AdminOfficialGamesPage.jsx` |
| 20 | F28-14 | A late response for the earlier date does not change the list | R4 | `F28-14: a late response for the earlier date does not change the list` | Applied late responses | `AdminOfficialGamesPage.jsx` |
| 21 | Section 4.4 | Cards offer no create, edit, or cancel controls | R16 | `cards offer no create, edit, or cancel controls` | Added a Cancel game button to each card; also, separately: added an Edit game button to each card, and a Create game button to the list | `AdminOfficialGamesList.jsx`; the Create game check: `AdminOfficialGamesPage.jsx` |
| 22 | F28-14 | A late Load More response for the earlier tab does not change the list | R2, R11 | `F28-14: a late Load More response for the earlier tab does not change the list` | Applied late Load More responses | `AdminOfficialGamesPage.jsx` |
| 23 | F28-14 | A late Load More response for the earlier search does not change the list | R3, R11 | `F28-14: a late Load More response for the earlier search does not change the list` | Applied late Load More responses | `AdminOfficialGamesPage.jsx` |
| 24 | F28-14 | A late Load More response for the earlier date does not change the list | R4, R11 | `F28-14: a late Load More response for the earlier date does not change the list` | Applied late Load More responses | `AdminOfficialGamesPage.jsx` |

## 3. Work to do

None. All work is done.
