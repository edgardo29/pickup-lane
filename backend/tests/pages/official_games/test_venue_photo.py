"""F28 card photo: the venue's published photo, or none (Section 3.3).

The venue photo is the row a finished admin upload leaves, with the upload's
staging key and the published copy's key. Only Cloudflare R2's signed link is
faked.
"""

import uuid
from datetime import timedelta

from backend.models import VenueImage


def signed_link(*, account_id, bucket_name, object_key):
    """A read link as Cloudflare R2 signs it: the account's host, then the
    bucket and the photo's key, valid for an hour."""
    return (
        f"https://{account_id}.r2.cloudflarestorage.com/{bucket_name}/{object_key}"
        "?X-Amz-Algorithm=AWS4-HMAC-SHA256"
        "&X-Amz-Credential=synthetic-access-key%2F20261201%2Fauto%2Fs3%2Faws4_request"
        "&X-Amz-Date=20261201T180000Z&X-Amz-Expires=3600&X-Amz-SignedHeaders=host"
        f"&X-Amz-Signature={'0' * 64}"
    )


def test_a_card_carries_the_venue_photo_when_the_venue_has_one(
    db, now, staff, official_game, official_games, monkeypatch
):
    game = official_game(starts_at=now + timedelta(days=1))
    image_id = uuid.uuid4()
    published_key = f"venues/{game.venue_id}/published/{image_id}/{uuid.uuid4()}.jpg"
    db.add(
        VenueImage(
            id=image_id,
            venue_id=game.venue_id,
            uploaded_by_user_id=staff.id,
            storage_provider="r2",
            storage_object_key=f"venues/{game.venue_id}/staging/{image_id}.jpg",
            storage_bucket="synthetic-public-bucket",
            storage_account_id="synthetic-account",
            content_type="image/jpeg",
            size_bytes=10,
            publication_object_key=published_key,
            publication_content_type="image/jpeg",
            publication_size_bytes=10,
            publication_etag="synthetic-etag",
            # The upload finished before its upload link expired.
            upload_expires_at=now + timedelta(minutes=15),
            upload_completed_at=now,
            image_role="card",
            image_status="active",
            is_primary=True,
            sort_order=0,
        )
    )
    db.flush()
    signed = []

    def read_url(*, target, object_key):
        signed.append((target.bucket_name, object_key))
        return signed_link(
            account_id=target.account_id,
            bucket_name=target.bucket_name,
            object_key=object_key,
        )

    monkeypatch.setattr(
        "backend.services.official_game_query_service.create_object_read_url",
        read_url,
    )

    card = official_games()["games"][0]

    assert card["primary_venue_image_url"] == signed_link(
        account_id="synthetic-account",
        bucket_name="synthetic-public-bucket",
        object_key=published_key,
    )
    assert signed == [("synthetic-public-bucket", published_key)]
    # No host has been assigned yet; the photo is not reported missing.
    assert card["issues"] == ["missing_host"]


def test_a_card_has_no_photo_when_the_venue_has_none(
    now, official_game, official_games
):
    official_game(starts_at=now + timedelta(days=1))

    card = official_games()["games"][0]

    assert card["primary_venue_image_url"] is None
    assert card["issues"] == ["missing_host", "missing_photo"]
