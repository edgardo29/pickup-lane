"""F30 the Photos tab: the photos of the official game's venue (Section 3.8).

Staff upload each photo the way the page does: they ask for an upload link,
the browser sends the file to Cloudflare R2, and the page reports the upload
complete. Only Cloudflare R2's own storage calls are faked.
"""

import hashlib
import io
from urllib.parse import unquote, urlsplit

import pytest
from PIL import Image

from backend.models import VenueImage
from backend.tests.pages.official_game_manage.conftest import admin, official_game

BUCKET = "synthetic-bucket"


class FakeR2:
    """Cloudflare R2's storage calls, with the argument names the app uses.

    Links are signed by the real client with synthetic keys, which needs no
    network. ``put`` plays the browser sending a file to its upload link.
    """

    def __init__(self):
        from backend.services.r2_storage_service import R2StorageConfig, get_r2_client
        from backend.settings import DEFAULT_R2_ALLOWED_IMAGE_TYPES, MAX_R2_IMAGE_BYTES

        self.config = R2StorageConfig(
            account_id="synthetic-account",
            access_key_id="synthetic-access-key",
            secret_access_key="synthetic-secret-key",
            endpoint_url="https://synthetic-account.r2.cloudflarestorage.com",
            bucket_name=BUCKET,
            upload_url_minutes=15,
            read_url_minutes=60,
            max_image_bytes=MAX_R2_IMAGE_BYTES,
            allowed_image_types=DEFAULT_R2_ALLOWED_IMAGE_TYPES,
            object_connect_timeout_seconds=5,
            object_read_timeout_seconds=10,
        )
        self.generate_presigned_url = get_r2_client(self.config).generate_presigned_url
        self.objects = {}

    def put(self, upload_url, body, content_type):
        key = unquote(urlsplit(upload_url).path).removeprefix(f"/{BUCKET}/")
        return self.put_object(
            Bucket=BUCKET, Key=key, Body=body, ContentType=content_type
        )["ETag"]

    def put_object(self, *, Bucket, Key, Body, ContentType, IfNoneMatch=None):
        etag = f'"{hashlib.md5(Body).hexdigest()}"'
        self.objects[Key] = (Body, ContentType, etag)
        return {"ResponseMetadata": {"HTTPStatusCode": 200}, "ETag": etag}

    def get_object(self, *, Bucket, Key):
        body, content_type, etag = self.objects[Key]
        return {
            "ResponseMetadata": {"HTTPStatusCode": 200},
            "ContentLength": len(body),
            "ContentType": content_type,
            "ETag": etag,
            "Body": io.BytesIO(body),
        }

    def delete_object(self, *, Bucket, Key):
        self.objects.pop(Key, None)
        return {"ResponseMetadata": {"HTTPStatusCode": 204}}


@pytest.fixture
def r2(monkeypatch):
    fake = FakeR2()
    for module in ("venue_image_service", "r2_storage_service"):
        monkeypatch.setattr(
            f"backend.services.{module}.get_r2_storage_config", lambda: fake.config
        )
    monkeypatch.setattr(
        "backend.services.r2_storage_service.get_r2_client",
        lambda config=None, *, disable_retries=False: fake,
    )
    return fake


def upload_photo(client, firebase, r2, staff, venue_id, *, index):
    """Staff upload one venue photo; the first is the primary photo."""
    output = io.BytesIO()
    Image.new("RGB", (32, 24), (20, 140, 60)).save(output, format="JPEG")
    body = output.getvalue()
    requested = client.post(
        f"/admin/venues/{venue_id}/images/upload-url",
        headers=firebase.sign_in(staff),
        json={
            "file_name": f"field-{index}.jpg",
            "content_type": "image/jpeg",
            "size_bytes": len(body),
            "image_role": "card" if index == 0 else "gallery",
            "is_primary": index == 0,
            "sort_order": index,
        },
    )
    assert requested.status_code == 201, requested.text
    ticket = requested.json()
    etag = r2.put(ticket["upload_url"], body, ticket["upload_headers"]["Content-Type"])
    completed = client.post(
        f"/admin/venue-images/{ticket['image']['id']}/complete",
        headers=firebase.sign_in(staff),
        json={"etag": etag},
    )
    assert completed.status_code == 200, completed.text
    return ticket["image"]["id"]


@pytest.mark.page("F30", 38)
def test_the_photos_tab_lists_the_venues_primary_and_gallery_photos(
    clock, db, client, firebase, r2
):
    """Section 3.8: the Photos tab shows the venue's primary and gallery photos."""
    staff = admin(db)
    game = official_game(clock, db)
    primary, *gallery = [
        upload_photo(client, firebase, r2, staff, game.venue_id, index=index)
        for index in range(3)
    ]

    response = client.get("/venue-images", params={"venue_id": str(game.venue_id)})

    assert response.status_code == 200, response.text
    photos = response.json()
    assert [
        (photo["id"], photo["image_role"], photo["is_primary"]) for photo in photos
    ] == [(primary, "card", True), *((image, "gallery", False) for image in gallery)]
    # Each link opens that photo's published copy.
    published = [
        db.get(VenueImage, photo["id"]).publication_object_key for photo in photos
    ]
    assert [unquote(urlsplit(photo["image_url"]).path) for photo in photos] == [
        f"/{BUCKET}/{key}" for key in published
    ]
    assert set(published) == set(r2.objects)
