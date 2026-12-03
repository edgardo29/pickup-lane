"""F29 venue photos added with a new game (Sections 3.2, 4.3, and 4.4).

The page uploads each photo after the game is created: it asks for an upload
link, the browser sends the file to Cloudflare R2, and the page reports the
upload complete. Only Cloudflare R2's own calls are faked.
"""

from datetime import timedelta

import pytest
from sqlalchemy import func, select

from backend.models import VenueImage
from backend.tests.pages.create_official_game.conftest import game_request, jpeg_bytes


@pytest.fixture
def created_game(now, create_game):
    response = create_game(game_request(starts_at=now + timedelta(days=5)))
    assert response.status_code == 201, response.text
    return response.json()["game"]


@pytest.fixture
def request_upload(client, firebase, staff):
    """Ask for an upload link the way the page does for the photo at ``index``."""

    def call(venue_id, *, index, content_type="image/jpeg", size_bytes=1000):
        return client.post(
            f"/admin/venues/{venue_id}/images/upload-url",
            headers=firebase.sign_in(staff),
            json={
                "file_name": f"field-{index}.jpg",
                "content_type": content_type,
                "size_bytes": size_bytes,
                "image_role": "card" if index == 0 else "gallery",
                "is_primary": index == 0,
                "sort_order": index,
            },
        )

    return call


@pytest.fixture
def upload_photo(client, firebase, staff, r2, request_upload):
    """Upload one photo through the whole page workflow."""

    def call(venue_id, *, index):
        body = jpeg_bytes()
        response = request_upload(venue_id, index=index, size_bytes=len(body))
        assert response.status_code == 201, response.text
        ticket = response.json()
        etag = r2.put(
            ticket["upload_url"], body, ticket["upload_headers"]["Content-Type"]
        )
        completed = client.post(
            f"/admin/venue-images/{ticket['image']['id']}/complete",
            headers=firebase.sign_in(staff),
            json={"etag": etag},
        )
        assert completed.status_code == 200, completed.text
        return ticket["image"]["id"]

    return call


def venue_image_count(db, venue_id):
    return db.scalar(
        select(func.count(VenueImage.id)).where(VenueImage.venue_id == venue_id)
    )


@pytest.mark.page("F29", 2)
def test_three_photos_show_on_the_venue_with_the_first_as_primary(
    client, r2, created_game, upload_photo
):
    venue_id = created_game["venue_id"]
    image_ids = [upload_photo(venue_id, index=index) for index in range(3)]

    response = client.get("/venue-images", params={"venue_id": venue_id})

    assert response.status_code == 200, response.text
    assert [
        (image["id"], image["is_primary"], image["sort_order"])
        for image in response.json()
    ] == [(image_ids[0], True, 0), (image_ids[1], False, 1), (image_ids[2], False, 2)]
    assert len(r2.published) == 3


@pytest.mark.page("F29", 20)
def test_a_photo_added_to_a_saved_venue_takes_its_free_place_and_keeps_its_primary(
    client, now, r2, created_game, create_game, upload_photo
):
    # An earlier game gave the venue two photos. Staff select the venue for a
    # new game and add one photo, which the page sends for the venue's free
    # place 2, not as primary.
    venue_id = created_game["venue_id"]
    saved_ids = [upload_photo(venue_id, index=index) for index in range(2)]
    second_game = create_game(
        game_request(starts_at=now + timedelta(days=6), venue_id=venue_id)
    )
    assert second_game.status_code == 201, second_game.text

    added_id = upload_photo(venue_id, index=2)

    response = client.get("/venue-images", params={"venue_id": venue_id})
    assert response.status_code == 200, response.text
    assert [
        (image["id"], image["is_primary"], image["sort_order"])
        for image in response.json()
    ] == [(saved_ids[0], True, 0), (saved_ids[1], False, 1), (added_id, False, 2)]


@pytest.mark.page("F29", 10)
def test_a_fourth_photo_for_the_venue_is_rejected(
    db, now, r2, created_game, create_game, upload_photo, request_upload
):
    # An earlier game at this facility already gave the venue three photos;
    # a new game at the same facility reuses the venue.
    venue_id = created_game["venue_id"]
    for index in range(3):
        upload_photo(venue_id, index=index)
    second_game = create_game(game_request(starts_at=now + timedelta(days=6)))
    assert second_game.json()["game"]["venue_id"] == venue_id

    response = request_upload(venue_id, index=0)

    assert response.status_code == 400, response.text
    assert response.json()["detail"] == "A venue can have at most 3 selected images."
    assert venue_image_count(db, venue_id) == 3


@pytest.mark.page("F29", 10)
@pytest.mark.parametrize(
    ("content_type", "size_bytes", "detail"),
    [
        ("image/gif", 1000, "Image content type is not supported."),
        (
            "image/jpeg",
            8 * 1024 * 1024 + 1,
            "Image is larger than the configured upload limit.",
        ),
    ],
    ids=["unsupported_type", "over_8_mb"],
)
def test_an_unsupported_file_type_or_a_file_over_8_mb_is_rejected(
    db, r2, created_game, request_upload, content_type, size_bytes, detail
):
    venue_id = created_game["venue_id"]

    response = request_upload(
        venue_id, index=0, content_type=content_type, size_bytes=size_bytes
    )

    assert response.status_code == 400, response.text
    assert response.json()["detail"] == detail
    assert venue_image_count(db, venue_id) == 0


@pytest.mark.page("F29", 11)
def test_the_readiness_check_reports_when_photo_uploads_are_unavailable(
    client, firebase, staff
):
    # The test settings hold no Cloudflare R2 credentials, as when storage is
    # not set up.
    response = client.get(
        "/admin/venue-images/upload-readiness", headers=firebase.sign_in(staff)
    )

    assert response.status_code == 503, response.text
    assert response.json()["detail"] == {
        "code": "STORAGE.CONFIG_UNAVAILABLE",
        "message": "Image storage configuration is unavailable.",
        "outcome": "configuration_error",
    }
