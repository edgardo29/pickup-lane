"""Account snapshots and Firebase-only identities for Finish Profile."""

from types import SimpleNamespace

from sqlalchemy import select

from backend.models import User, UserSettings, UserStats


def accounts(db):
    return {
        model.__name__: db.execute(
            select(model.__table__).order_by(*model.__table__.primary_key)
        ).all()
        for model in (User, UserSettings, UserStats)
    }


def identity(firebase, uid="synthetic-f06-identity", email="finish@example.test"):
    return firebase.sign_in(SimpleNamespace(auth_user_id=uid, email=email))
