# F29 — Create Official Game

## 1. Existing Route(s)

- `/admin/official-games/new`

## 2. Purpose

Create Official Game lets staff publish a game that Pickup Lane runs. Official
games use in-app payment and the official cancellation and refund policy. The
page creates the listing, associates it with a venue, and handles optional
reusable venue photos; hosts,
rosters, and later changes are handled from
[Official Game Manage](F30-official-game-manage-spec.md).

## 3. Main Functionality

### 3.1. Game

Staff choose the date, start time, end time, format, player group, skill level,
indoor or outdoor setting, total spots, and price per player.

### 3.2. Location

Staff first search saved venues by name or address. The search finds partial
matches and small typos, and each result shows the venue's name and address.
Inactive and deleted venues are not offered. Selecting a result uses that
venue and its saved name, address, and neighborhood. When no saved venue fits,
staff choose **Create new venue** and enter the venue name, street address,
city, state, ZIP code, and optional neighborhood. Either way, staff can add an
optional parking note of up to 160 characters.

Staff can add up to three venue photos in JPG, PNG, or WebP format, each under
8 MB, and remove them before publishing. The first photo becomes the primary
photo. When staff select a saved venue, its photos are shown, including any
photo whose upload was never finished, and staff can add only as many as keep
the venue at three photos; the new photos take the venue's free places, and the
venue keeps its primary photo. When a newly entered venue matches a saved venue
that already has photos (Section 4.3), the new photos join it the same way once
the game is created; a photo with no place left is not added, and the page
reports it as a photo upload failure (Section 4.4).

### 3.3. Details

Staff choose whether guests are allowed and the maximum guests per booking
(0, 1, or 2), and whether the waitlist and game chat are enabled.

### 3.4. Review & Create

A preview shows the listing as it will appear. Creating publishes the game and
returns to [Official Games](F28-official-games-spec.md).

## 4. Important Behavior & Decisions

### 4.1. Official Game Rules

A new official game is published and active immediately, uses in-app payment and
the official policy, is priced in US dollars, and starts with no host and no
players. Staff cannot set the host, roster, game type, payment type, or policy
from this page. The game title is generated from the venue name and format; a
saved venue name too long for the title is shortened so the format still fits.

### 4.2. Schedule and Capacity

The start must be in the future, no more than 30 days ahead in the game's
local calendar, and the end after the start. This creation and editing limit
is separate from Browse Games' 14-day display window. Times use the game's
timezone, not the staff member's device timezone. Total spots must be at least
the number of players the format needs (and at least 6) and at most 99. Price
cannot be negative.

### 4.3. Venues

A venue represents the facility or sports complex, not an individual playing
field. Reuse the existing venue record for the same facility; create a new
record only when that facility does not already exist. A newly entered venue
reuses a saved one when its name and full address match, ignoring differences
of case, spacing, punctuation, and standard street abbreviations
([database architecture, Section 3.6](../../../database-architecture.md#36-venue-reuse-without-schema-change)).
Street address alone does not establish a match. A selected saved venue is
used whatever its approval status, but the backend refuses one that has become
inactive or deleted. Scheduling an official game does not itself change an
existing venue's approval status. Staff arrange and confirm the playing
space; optional field instructions belong in the game's description. Photos
belong to the venue and can be reused by other games at that facility.

### 4.4. Photo Upload Failures

Photo upload readiness is checked before the game is created; if uploads are
unavailable, no game is created. If the game is created but a photo upload fails,
the page shows that the game exists and offers to open it, rather than reporting
the whole creation as failed.

### 4.5. Location Changes

An official game's location cannot be changed after the game is created; see
[Edit Official Game, Section 4.2](F31-edit-official-game-spec.md#42-what-cannot-change).

### 4.6. Audit

Each creation is recorded in the [Admin Action Log](F27-admin-action-log-spec.md).

## 5. Tests & Edge Cases

These scenarios are for future verification; none are marked complete.

### 5.1. Established Behavior

| # | Done | Scenario | Expected result |
|---:|:---:|---|---|
| 1 | ☐ | Complete all steps with valid data and no photos. | The game is created as a published, active official game with no host or players, and Official Games opens. |
| 2 | ☐ | Create a game with three valid photos. | The game is created and its venue shows the photos, with the first as primary. |
| 3 | ☐ | Create a game at a facility with an existing venue record, including one with a different approval status. | The existing facility record is reused without changing its approval status or creating a duplicate. |
| 4 | ☐ | Review the preview before creating. | It reflects the entered schedule, location, price, and settings. |
| 5 | ☐ | Search saved venues by part of a venue's name or address, including with a small typo. | Matching active venues appear with their name and address; inactive and deleted venues do not appear. |
| 6 | ☐ | Select a saved venue and create the game. | The game uses that venue and its saved location, whatever its approval status; no venue is created or changed. |

### 5.2. Boundary and Recovery Cases

| # | Done | Scenario | Expected result |
|---:|:---:|---|---|
| 7 | ☐ | Continue with required fields missing. | The step names the missing fields and does not advance. |
| 8 | ☐ | Enter a past start, or an end before the start. | The step reports the schedule problem and does not advance. |
| 9 | ☐ | Try to enter fewer total spots than the format needs, or a negative price. | The form offers no total below what the format needs and does not accept a negative price; the backend rejects both. |
| 10 | ☐ | Add a fourth photo, an unsupported file type, or a file over 8 MB. | The file is rejected with the photo rules message. |
| 11 | ☐ | Create with photos while photo uploads are unavailable. | No game is created and an error appears. |
| 12 | ☐ | Fail a photo upload after the game is created. | The page shows the created game with a link to open it and reports the photo failure. |
| 13 | ☐ | Enter a time that does not exist in the game's timezone because of a daylight-saving change. | The time is rejected before submission. |
| 14 | ☐ | Try to send host, roster, or payment settings with the creation. | The backend rejects them. |
| 15 | ☐ | Create an official game exactly 30 days ahead, then try 31 days ahead. | The 30-day schedule is eligible when otherwise valid; the 31-day schedule is rejected, independent of Browse Games' 14-day display window. |
| 16 | ☐ | Create a game at a facility not yet recorded, or enter a different facility at an address already in use. | A new venue record is created for the distinct facility; an address match alone does not cause reuse. |
| 17 | ☐ | Enter a new venue whose name and address match a saved venue except for case, spacing, punctuation, or a standard street abbreviation, such as "Street" for "St", "North" for "N", or "St" before a suite number. | The saved venue is reused instead of creating a duplicate. |
| 18 | ☐ | Select a saved venue that becomes inactive or deleted before the game is created. | The backend rejects the creation and no game is created. |
| 19 | ☐ | Enter a parking note longer than 160 characters. | Input stops at 160 characters. |
| 20 | ☐ | Select a saved venue that already has photos, then add photos. | The venue's photos are shown, including an unfinished upload; only as many photos as keep the venue at three can be added, and they take the venue's free places without replacing its primary photo. |
| 21 | ☐ | Enter a new venue that matches a saved venue that already has photos, then create the game with photos. | The game is created; the photos take the venue's free places without replacing its primary photo, and a photo with no place left is reported as not added. |
| 22 | ☐ | Select a saved venue whose name is too long to fit the title with the format, and create the game. | The game is created, and its title is the venue name shortened to fit, followed by the format. |

## 6. Open Items to Resolve

**None**.
