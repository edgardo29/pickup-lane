# F32 — Community Games Feature Pass Plan

**Page specification:** `docs/production-readiness/feature-pages/pages/admin/F32-community-games-spec.md`  
**Endpoints:** `GET /admin/community-games`

## 1. Page requirements

| # | Spec section | Requirement | In the code? | What's missing |
|---|---|---|---|---|
| R1 | 3.1 | Six tabs: Active (active games with open spots), Full (active games with every spot taken), Completed, Cancelled, Expired, Removed; a game's tab follows its status, so an active game stays in Active or Full after it starts | Yes | — |
| R2 | 3.1 | Changing the tab reloads the list | Yes | — |
| R3 | 3.2 | Search by game title, venue, host name or email, city, or part of a state's name | Yes | — |
| R4 | 3.2 | Search runs after three or more characters and a short pause; **Clear search** returns to the unsearched list | Yes | — |
| R5 | 3.3 | Cards are grouped by game date, with a game count for each date | Yes | — |
| R6 | 3.3 | An overall count such as "Showing 24 of 60 games" | Yes | — |
| R7 | 3.3 | A card shows title and venue name | Yes | — |
| R8 | 3.3 | A card shows city and state, and time range | Yes | — |
| R9 | 3.3 | A card shows the host name | Yes | — |
| R10 | 3.3 | A card shows confirmed spots out of total spots, and price | Yes | — |
| R11 | 3.3 | Up to two issue labels: **Hidden**, **Joining paused**, **Review required**, **Payment text hidden** | Yes | — |
| R12 | 3.3 | Selecting a card opens Community Game Detail | Yes | — |
| R13 | 3.4 | Games load in batches of 24; **Load More** adds the next batch | Yes | — |
| R14 | 4.1 | Active and Full list the soonest games first; Completed, Cancelled, Expired, and Removed list the most recent first | Yes | — |
| R15 | 4.2 | Only community games are listed; official and deleted games are not | Yes | — |
| R16 | 4.3 | Normal states (eligible host, published listing, payment text present) are not shown as labels | Yes | — |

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
| 1 | F32-1, Section 3.1, Section 4.1 | Active lists only active community games with open spots, soonest first, including one that has already started and ones whose spot a player freed by leaving on time or late | R1, R14 | `test_tabs.py::test_active_lists_only_active_community_games_with_open_spots_soonest_first` | Listed full games in Active; also, separately: listed Active latest first, listed games that are not active in Active and Full, left games that have started out of Active, counted players who left on time as taking a spot, and counted players who left late as taking a spot | `admin_community_service.py` |
| 2 | F32-2, Section 4.1 | Full lists only active community games with every spot taken, soonest first; a game whose spot a player freed by leaving on time or late is not full | R1, R14 | `test_tabs.py::test_full_lists_only_active_community_games_with_every_spot_taken_soonest_first` | Listed games with open spots in Full; also, separately: listed Full latest first, listed games that are not active in Active and Full, counted players who left on time as taking a spot, and counted players who left late as taking a spot | `admin_community_service.py` |
| 3 | F32-3, Section 4.1 | Completed lists only completed games, most recent first | R1, R14 | `test_tabs.py::test_completed_lists_only_completed_games_most_recent_first` | Listed ended games oldest first; also, separately: listed every ended game in each ended tab | `admin_community_service.py` |
| 4 | F32-3, Section 4.1 | Cancelled lists only cancelled games, most recent first | R1, R14 | `test_tabs.py::test_cancelled_lists_only_cancelled_games_most_recent_first` | Listed ended games oldest first; also, separately: listed every ended game in each ended tab | `admin_community_service.py` |
| 5 | F32-3, Section 4.1 | Expired lists only expired games, most recent first | R1, R14 | `test_tabs.py::test_expired_lists_only_expired_games_most_recent_first` | Listed ended games oldest first; also, separately: listed every ended game in each ended tab | `admin_community_service.py` |
| 6 | F32-3, Section 4.1 | Removed lists only removed games, most recent first | R1, R14 | `test_tabs.py::test_removed_lists_only_removed_games_most_recent_first` | Listed ended games oldest first; also, separately: listed every ended game in each ended tab | `admin_community_service.py` |
| 7 | F32-4 | A title search returns matching games in the current tab | R3 | `test_search.py::test_a_title_search_returns_matching_games_in_the_current_tab` | Stopped matching the title; also, separately: searched every tab | `admin_community_service.py` |
| 8 | F32-4 | A venue search returns matching games in the current tab | R3 | `test_search.py::test_a_venue_search_returns_matching_games_in_the_current_tab` | Stopped matching the venue name and the title, which always contains it; also, separately: searched every tab | `admin_community_service.py` |
| 9 | F32-4 | A host name search returns matching games in the current tab | R3 | `test_search.py::test_a_host_name_search_returns_matching_games_in_the_current_tab` | Stopped matching the host's full name; also, separately: searched every tab | `admin_community_service.py` |
| 10 | Section 3.2 | A host email search returns matching games in the current tab | R3 | `test_search.py::test_a_host_email_search_returns_matching_games_in_the_current_tab` | Stopped matching the host's email; also, separately: searched every tab | `admin_community_service.py` |
| 11 | F32-4 | A city search returns matching games in the current tab | R3 | `test_search.py::test_a_city_search_returns_matching_games_in_the_current_tab` | Stopped matching the city; also, separately: searched every tab | `admin_community_service.py` |
| 12 | F32-4, Section 3.2 | Part of a state's name returns the games in that state in the current tab | R3 | `test_search.py::test_part_of_a_state_name_returns_the_games_in_that_state_in_the_current_tab` | Stopped matching state names; also, separately: searched every tab | `admin_community_service.py` |
| 13 | F32-10 | A search with no matches returns no games and no next batch | R3, R13 | `test_search.py::test_a_search_with_no_matches_returns_no_games_and_no_next_batch` | Ignored the search; also, separately: always reported a next batch | `admin_community_service.py` |
| 14 | F32-6 | A hidden game with an open review flag is reported as hidden and needing review | R11 | `test_issue_labels.py::test_a_hidden_game_with_an_open_review_flag_is_reported_as_hidden_and_needing_review` | Reported every game as visible; also, separately: reported an open review flag as not flagged | `admin_community_service.py` |
| 15 | Section 3.3 | A game with joining paused is reported as paused | R11 | `test_issue_labels.py::test_a_game_with_joining_paused_is_reported_as_paused` | Reported joining as open on every game | `admin_community_service.py` |
| 16 | Section 3.3 | A game whose payment text staff hid is reported as payment text hidden | R11 | `test_issue_labels.py::test_a_game_whose_payment_text_staff_hid_is_reported_as_payment_text_hidden` | Reported payment text as never hidden | `admin_community_service.py` |
| 17 | Section 3.3 | A game whose review flag was resolved is not reported as needing review | R11 | `test_issue_labels.py::test_a_game_whose_review_flag_was_resolved_is_not_reported_as_needing_review` | Reported a resolved review flag as open | `admin_community_service.py` |
| 18 | Section 3.3 | A card carries the title, venue name, city, state, start and end time, local game date, host name, total spots, and price | R5, R7, R8, R9, R10 | `test_cards.py::test_a_card_carries_the_game_details_the_card_shows` | Sent the venue name as the title; also, separately: sent the title as the venue name, the state as the city, the city as the state, the end as the start, the start as the end, the UTC date as the local game date, only the host's first name, one spot fewer, and the price in dollars | `admin_community_service.py` |
| 19 | Section 3.3 | Confirmed spots count the host, joined players, and their guests, and not waitlisted players or players who left on time or late | R10 | `test_cards.py::test_confirmed_spots_count_the_host_players_and_guests_but_not_the_waitlist_or_players_who_left` | Counted waitlisted players; also, separately: counted players who left on time, counted players who left late, left out guests, and left out the host | `admin_community_service.py` |
| 20 | Section 3.3 | The overall count is every game in the tab and search, not only the batch | R6 | `test_cards.py::test_the_overall_count_is_every_game_in_the_tab_and_search_not_only_the_batch` | Counted only the batch; also, separately: counted community games of every tab and search | `admin_community_service.py` |
| 21 | F32-7, Section 3.4 | Games come in batches of 24, and the next games continue in order without duplicates | R13 | `test_load_more.py::test_games_come_in_batches_of_24_and_the_next_batch_continues_in_order` | The next batch repeated the last game; also, separately: loaded games in batches of 25 | `admin_community_service.py` |
| 22 | Section 3.4 | A batch size the browser asks for is ignored; games still come in batches of 24 | R13 | `test_load_more.py::test_a_batch_size_the_browser_asks_for_is_ignored` | Failed before the change | — |
| 23 | Section 3.4 | A changed Load More position is refused | R13 | `test_load_more.py::test_a_changed_load_more_position_is_refused` | Skipped the signature check | `pagination_cursor.py` |
| 24 | Section 3.4 | A Load More position from another tab, search, or administrator is refused | R13 | `test_load_more.py::test_a_load_more_position_from_another_tab_search_or_administrator_is_refused` | Left the tab, search, and administrator out of the position | `admin_community_service.py` |
| 25 | F32-11, Section 4.2 | An official game is not listed | R15 | `test_what_is_listed.py::test_an_official_game_is_not_listed` | Listed games of every type | `admin_community_service.py` |
| 26 | F32-11, Section 4.2 | A deleted community game is not listed | R15 | `test_what_is_listed.py::test_a_deleted_community_game_is_not_listed` | Listed deleted games | `admin_community_service.py` |

### 2.2 Frontend tests

| Test # | Scenario | Expected result | Requirements | Test | Failure check | File broken |
|---|---|---|---|---|---|---|
| 1 | F32-1 | Opening the page shows Active games grouped by game date, with each date's game count, in the order received | R1, R5 | `F32-1: opening the page shows Active games grouped by game date, with each date's game count, in the order received` | Grouped cards by their UTC date; also, separately: opened on the Full tab, reversed the cards within each date, and showed the overall count as each date's count | `AdminCommunityGamesPage.jsx` |
| 2 | F32-2, F32-3 | Choosing the Full, Completed, Cancelled, Expired, or Removed tab reloads the list for that tab from the first batch | R1, R2 | `F32-2, F32-3: choosing the %s tab reloads the list for that tab from the first batch` | Changing the tab did not reload the list; also, separately: kept the earlier tab's cards when loading the new tab, the ended tabs asked for the wrong list, and the Full tab asked for the wrong list | `AdminCommunityGamesPage.jsx` |
| 3 | F32-4 | Three or more characters, after a short pause, search the current tab | R3, R4 | `F32-4: three or more characters, after a short pause, search the current tab` | Searched without waiting for a pause; also, separately: searched the Active tab instead of the current tab | `AdminCommunityGamesPage.jsx` |
| 4 | F32-5 | **Clear search** returns to the unsearched list for the tab | R4 | `F32-5: Clear search returns to the unsearched list for the tab` | Clear search kept the typed search | `AdminCommunityGamesPage.jsx` |
| 5 | F32-9 | Fewer than three characters leave the list unsearched | R4 | `F32-9: fewer than three characters leave the list unsearched` | Searched from two characters | `AdminCommunityGamesPage.jsx` |
| 6 | F32-6 | A hidden game with an open review flag shows Hidden and Review required | R11 | `F32-6: a hidden game with an open review flag shows Hidden and Review required` | Left out the Hidden label; also, separately: left out the Review required label | `AdminCommunityGamesPage.jsx` |
| 7 | Section 3.3 | A paused game whose payment text is hidden shows Joining paused and Payment text hidden | R11 | `a paused game whose payment text is hidden shows Joining paused and Payment text hidden` | Left out the Joining paused label; also, separately: left out the Payment text hidden label | `AdminCommunityGamesPage.jsx` |
| 8 | Section 3.3 | A card shows no more than two issue labels | R11 | `a card shows no more than two issue labels` | Showed up to three labels | `AdminCommunityGamesPage.jsx` |
| 9 | Section 4.3 | A game in a normal state, including one whose review flag was resolved, shows no issue labels | R11, R16 | `a game in a normal state, including one whose review flag was resolved, shows no issue labels` | Showed Review required for any flag; also, separately: showed Payment text hidden when payment text is present | `AdminCommunityGamesPage.jsx` |
| 10 | Section 3.3 | A card shows the title, venue name, city and state, time range, host name, confirmed out of total spots, and price | R7, R8, R9, R10 | `a card shows the title, venue name, city and state, time range, host name, confirmed out of total spots, and price` | Showed every participant, including a player who left, instead of confirmed spots; also, separately: showed 16 confirmed spots instead of 6, total spots before confirmed spots, a fixed title, no venue name, the city without the state, only the start time, no host name, and the price in cents | `AdminCommunityGamesPage.jsx` |
| 11 | Section 3.3 | The overall count reads "Showing 24 of 60 games" | R6 | `the overall count reads "Showing 24 of 60 games"` | Showed only the number of loaded games | `AdminCommunityGamesPage.jsx` |
| 12 | F32-7 | **Load More** appends the next games under the correct dates without duplicates, and the overall count updates | R5, R6, R13 | `F32-7: Load More appends the next games under the correct dates without duplicates, and the overall count updates` | Replaced the loaded cards with the next batch; also, separately: Load More fetched the first batch again, the count stayed at the first batch, and the next batch's games formed their own date groups | `AdminCommunityGamesPage.jsx` |
| 13 | F32-8 | Selecting a card opens Community Game Detail for that game | R12 | `F32-8: selecting a card opens Community Game Detail for that game` | Cards linked to the list instead of the game | `AdminCommunityGamesPage.jsx` |
| 14 | F32-10 | A search with no matches shows "No community games found" with no Load More control | R3, R13 | `F32-10: a search with no matches shows "No community games found" with no Load More control` | Showed Load More with no games; also, separately: left out the "No community games found" message | `AdminCommunityGamesPage.jsx` |
| 15 | F32-12 | A failed first load shows an error and no longer says the games are loading | — | `F32-12: a failed first load shows an error and no longer says the games are loading` | Kept "Loading games" after the load failed, as before the fix; also, separately: hid the load error | `AdminCommunityGamesPage.jsx` |
| 16 | F32-12 | A failed Load More shows an error and keeps the loaded cards | — | `F32-12: a failed Load More shows an error and keeps the loaded cards` | Cleared the cards when Load More failed; also, separately: showed no error when Load More failed | `AdminCommunityGamesPage.jsx` |
| 17 | F32-13 | A late response for the earlier tab does not change the list | R2 | `F32-13: a late response for the earlier tab does not change the list` | Applied late responses | `AdminCommunityGamesPage.jsx` |
| 18 | F32-13 | A late response for the earlier search does not change the list | R4 | `F32-13: a late response for the earlier search does not change the list` | Applied late responses | `AdminCommunityGamesPage.jsx` |
| 19 | F32-13 | A late Load More response for the earlier tab does not change the list | R2, R13 | `F32-13: a late Load More response for the earlier tab does not change the list` | Applied late Load More responses, as before the fix | `AdminCommunityGamesPage.jsx` |
| 20 | F32-13 | A late Load More response for the earlier search does not change the list | R4, R13 | `F32-13: a late Load More response for the earlier search does not change the list` | Applied late Load More responses, as before the fix | `AdminCommunityGamesPage.jsx` |

## 3. Work to do

None. All work is done.
