"""Shared setup for the Create Official Game page tests.

Requests are built the way the create form sends them: a schedule in the
game's time zone, the chosen setup and price, and either a saved venue the
staff member selected or a new venue they entered. Saved venues are made as
the real workflows leave them: created and approved by the staff member or
host who first entered them.

Factories are imported inside the fixtures: pytest loads this file before the
test settings are in place.
"""

import hashlib
import io
from datetime import UTC, date, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

CHICAGO = ZoneInfo("America/Chicago")


@pytest.fixture
def now(clock, db):
    """The database's current time, with the app's clock moved to it."""
    from backend.tests.conftest import database_now

    current = database_now(db)
    clock.move_to(current)
    return current


@pytest.fixture
def staff(db):
    from backend.tests.factories import make_user

    return make_user(db, role="admin", date_of_birth=date(1990, 1, 1))


@pytest.fixture
def saved_venue(db, staff):
    """A venue as an earlier creation left it: approved by whoever entered it."""
    from backend.tests.factories import make_venue

    def create(**values):
        values.setdefault("created_by_user_id", staff.id)
        if values.get("venue_status", "approved") == "approved":
            values.setdefault("approved_by_user_id", values["created_by_user_id"])
            values.setdefault("approved_at", datetime.now(UTC))
        return make_venue(db, **values)

    return create


def local_start(day: date, hour: int = 18) -> datetime:
    """A start at ``hour`` o'clock in Chicago on ``day``."""
    return datetime(day.year, day.month, day.day, hour, tzinfo=CHICAGO)


def game_request(*, starts_at, venue=None, venue_id=None, **values):
    """A creation request as the create form sends it, starting at ``starts_at``.

    ``venue`` is a new venue's location; ``venue_id`` a selected saved venue.
    """
    request = {
        "starts_at": starts_at.isoformat(),
        "ends_at": (starts_at + timedelta(hours=1)).isoformat(),
        "timezone": "America/Chicago",
        "format_label": "7v7",
        "game_player_group": "coed",
        "skill_level": "intermediate",
        "environment_type": "outdoor",
        "total_spots": 14,
        "price_per_player_cents": 1500,
        "allow_guests": True,
        "max_guests_per_booking": 2,
        "waitlist_enabled": True,
        "is_chat_enabled": True,
        "game_notes": None,
        "parking_notes": None,
    }
    if venue_id is not None:
        request["venue_id"] = str(venue_id)
    else:
        request["venue"] = venue or new_location()
    request.update(values)
    return request


def new_location(**values):
    """A new venue's location as staff enter it."""
    location = {
        "name": "Union Park",
        "address_line_1": "1501 W Randolph St",
        "city": "Chicago",
        "state": "IL",
        "postal_code": "60607",
        "country_code": "US",
        "neighborhood": None,
    }
    location.update(values)
    return location


@pytest.fixture
def create_game(client, firebase, staff):
    """Send a creation request as the signed-in staff member."""

    def call(request):
        return client.post(
            "/admin/official-games", json=request, headers=firebase.sign_in(staff)
        )

    return call


def jpeg_bytes() -> bytes:
    """A small real JPEG, as a staff member's photo file."""
    from PIL import Image

    output = io.BytesIO()
    Image.new("RGB", (32, 24), (20, 140, 60)).save(output, format="JPEG")
    return output.getvalue()


class FakeR2:
    """Cloudflare R2 itself, for the venue photo workflow.

    Only R2's own storage client is replaced; the app's upload links, upload
    checks, image cleaning, publishing, and database records all run. Links
    are signed by the real client with the synthetic keys, which needs no
    network. ``put`` plays the browser sending a file to its upload link and
    returns the file tag R2 answers with; ``published`` lists the cleaned
    copies the app published.
    """

    def __init__(self):
        from backend.services.r2_storage_service import (
            R2StorageConfig,
            get_r2_client,
        )
        from backend.settings import DEFAULT_R2_ALLOWED_IMAGE_TYPES, MAX_R2_IMAGE_BYTES

        self.config = R2StorageConfig(
            account_id="synthetic-account",
            access_key_id="synthetic-access-key",
            secret_access_key="synthetic-secret-key",
            endpoint_url="https://synthetic-account.r2.cloudflarestorage.com",
            bucket_name="synthetic-private-bucket",
            upload_url_minutes=15,
            read_url_minutes=60,
            max_image_bytes=MAX_R2_IMAGE_BYTES,
            allowed_image_types=DEFAULT_R2_ALLOWED_IMAGE_TYPES,
            object_connect_timeout_seconds=5,
            object_read_timeout_seconds=10,
        )
        self.signer = get_r2_client(self.config)
        self.objects: dict[str, tuple[bytes, str, str]] = {}
        self.published: list[str] = []

    def storage_config(self):
        return self.config

    def client(self, config=None, *, disable_retries=False):
        del config, disable_retries
        return self

    def put(self, upload_url: str, body: bytes, content_type: str) -> str:
        """The browser's PUT to an upload link; returns R2's ETag header."""
        from urllib.parse import unquote, urlsplit

        prefix = f"/{self.config.bucket_name}/"
        path = unquote(urlsplit(upload_url).path)
        assert path.startswith(prefix), upload_url
        etag = f'"{hashlib.md5(body).hexdigest()}"'
        self.objects[path.removeprefix(prefix)] = (body, content_type, etag)
        return etag

    # R2's own storage calls, with the argument names the app uses.

    def generate_presigned_url(self, *args, **kwargs):
        return self.signer.generate_presigned_url(*args, **kwargs)

    def get_object(self, *, Bucket, Key):
        from botocore.exceptions import ClientError

        assert Bucket == self.config.bucket_name
        if Key not in self.objects:
            raise ClientError(
                {
                    "Error": {"Code": "NoSuchKey", "Message": "Not Found"},
                    "ResponseMetadata": {"HTTPStatusCode": 404},
                },
                "GetObject",
            )
        body, content_type, etag = self.objects[Key]
        return {
            "ResponseMetadata": {"HTTPStatusCode": 200},
            "ContentLength": len(body),
            "ContentType": content_type,
            "ETag": etag,
            "Body": io.BytesIO(body),
        }

    def put_object(self, *, Bucket, Key, Body, ContentType, IfNoneMatch=None):
        from botocore.exceptions import ClientError

        assert Bucket == self.config.bucket_name
        if IfNoneMatch == "*" and Key in self.objects:
            raise ClientError(
                {
                    "Error": {"Code": "PreconditionFailed", "Message": "Exists"},
                    "ResponseMetadata": {"HTTPStatusCode": 412},
                },
                "PutObject",
            )
        etag = f'"{hashlib.md5(Body).hexdigest()}"'
        self.objects[Key] = (Body, ContentType, etag)
        self.published.append(Key)
        return {"ResponseMetadata": {"HTTPStatusCode": 200}, "ETag": etag}

    def delete_object(self, *, Bucket, Key):
        assert Bucket == self.config.bucket_name
        self.objects.pop(Key, None)
        return {"ResponseMetadata": {"HTTPStatusCode": 204}}


@pytest.fixture
def r2(monkeypatch):
    """Cloudflare R2, faked at its own storage client."""
    fake = FakeR2()
    for module in ("venue_image_service", "r2_storage_service"):
        monkeypatch.setattr(
            f"backend.services.{module}.get_r2_storage_config", fake.storage_config
        )
    monkeypatch.setattr(
        "backend.services.r2_storage_service.get_r2_client", fake.client
    )
    return fake
