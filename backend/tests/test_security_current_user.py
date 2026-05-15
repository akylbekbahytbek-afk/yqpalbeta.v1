from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from app.core import security


def _make_user(*, user_id: int = 7, is_active: bool = True, role: str = "doctor", system_roles: list[str] | None = None):
    system_roles = system_roles or ["user"]
    return SimpleNamespace(
        id=user_id,
        is_active=is_active,
        role=SimpleNamespace(value=role),
        roles=[SimpleNamespace(name=name) for name in system_roles],
    )


@pytest.mark.anyio
async def test_get_current_user_rejects_disabled_user(monkeypatch):
    monkeypatch.setattr(security.SecurityUtils, "decode_token", lambda token: {"sub": "7"})
    monkeypatch.setattr(security.UserRepository, "get_by_id", lambda db, user_id: _make_user(is_active=False))

    credentials = SimpleNamespace(credentials="fake-token")

    with pytest.raises(HTTPException) as exc:
        await security.get_current_user(credentials=credentials, db=None)

    assert exc.value.status_code == 401
    assert exc.value.detail == "User account is disabled"


@pytest.mark.anyio
async def test_get_current_user_uses_current_roles_from_database(monkeypatch):
    monkeypatch.setattr(security.SecurityUtils, "decode_token", lambda token: {"sub": "7", "roles": [], "user_role": "doctor"})
    monkeypatch.setattr(
        security.UserRepository,
        "get_by_id",
        lambda db, user_id: _make_user(role="director", system_roles=["user", "admin"]),
    )

    credentials = SimpleNamespace(credentials="fake-token")
    current_user = await security.get_current_user(credentials=credentials, db=None)

    assert current_user["user_id"] == 7
    assert current_user["user_role"] == "director"
    assert current_user["roles"] == ["user", "admin"]
