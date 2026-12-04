"""Condition pack endpoints: reload the declarative pack and read the active one."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import errors
from app.api_model import ApiModel
from app.auth import current_user
from app.condition_pack import registry
from app.condition_pack.schema import PackError
from app.database import get_db
from app.ingest_service import BundleNotFound, read_bundle_file
from app.models import User
from app.schemas import ConditionPackRead, ConditionPackReloadResponse

router = APIRouter(prefix="/api/condition-pack", tags=["Condition pack"])


class PackReloadRequest(ApiModel):
    """The pack text to load, when it is sent rather than read from the pack file."""

    content: str | None = None
    text: str | None = None
    s3_key: str | None = None
    file: str | None = None
    file_name: str | None = None
    path: str | None = None


def _named_file_text(body: PackReloadRequest | None) -> str | None:
    """The text of the pack file the request names, read from the bundle storage."""
    if body is None:
        return None
    name = body.s3_key or body.file or body.file_name or body.path
    if not name:
        return None
    try:
        return read_bundle_file(name).decode("utf-8")
    except (BundleNotFound, UnicodeDecodeError):
        raise FileNotFoundError(name) from None


@router.post(
    "/reload",
    response_model=ConditionPackReloadResponse,
    responses={
        errors.CONDITION_PACK_FILE_NOT_FOUND.status: {
            "description": errors.CONDITION_PACK_FILE_NOT_FOUND.message
        },
        errors.CONDITION_PACK_INVALID.status: {
            "description": errors.CONDITION_PACK_INVALID.message
        },
    },
)
def reload_pack(
    user: Annotated[User, Depends(current_user)],
    session: Annotated[Session, Depends(get_db)],
    body: PackReloadRequest | None = None,
) -> ConditionPackReloadResponse:
    """Load or reload the pack file; a rejected pack leaves the previous one in force.

    The pack text may be sent in the request; without it the configured pack file is read.
    """
    supplied = (body.content or body.text) if body else None
    try:
        if supplied is None:
            supplied = _named_file_text(body)
        pack, changed = registry.reload_pack(session, text=supplied)
    except FileNotFoundError:
        raise HTTPException(
            errors.CONDITION_PACK_FILE_NOT_FOUND.status,
            errors.CONDITION_PACK_FILE_NOT_FOUND.message,
        ) from None
    except PackError as exc:
        raise HTTPException(
            errors.CONDITION_PACK_INVALID.status,
            f"{errors.CONDITION_PACK_INVALID.message} {exc}",
        ) from exc
    session.commit()
    return ConditionPackReloadResponse(
        name=pack.name, version=pack.version, checksum=pack.checksum, changed=changed
    )


@router.get(
    "/active",
    response_model=ConditionPackRead,
    responses={
        errors.NO_ACTIVE_CONDITION_PACK.status: {
            "description": errors.NO_ACTIVE_CONDITION_PACK.message
        },
    },
)
def active_pack(
    user: Annotated[User, Depends(current_user)],
) -> ConditionPackRead:
    """The active pack's name, version and checksum."""
    pack = registry.active_pack()
    if pack is None:
        raise HTTPException(
            errors.NO_ACTIVE_CONDITION_PACK.status, errors.NO_ACTIVE_CONDITION_PACK.message
        )
    return ConditionPackRead(name=pack.name, version=pack.version, checksum=pack.checksum)
