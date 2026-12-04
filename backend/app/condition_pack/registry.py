"""The pack in force. A rejected reload leaves the previous pack untouched."""

import os
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.condition_pack.loader import load_pack_file, parse_pack
from app.condition_pack.schema import Pack, PackError
from app.models import ConditionPack

DEFAULT_PACK_PATH = Path(__file__).resolve().parent.parent / "condition_packs" / "axspa.yaml"

_active: Pack | None = None


def pack_path() -> Path:
    return Path(os.getenv("CONDITION_PACK_PATH") or DEFAULT_PACK_PATH)


def active_pack() -> Pack | None:
    return _active


def is_recorded(session: Session, pack: Pack) -> bool:
    """Whether this database records the pack as having been put in force."""
    found = session.scalars(
        select(ConditionPack.id).where(ConditionPack.checksum == pack.checksum)
    ).first()
    return found is not None


def reload_pack(
    session: Session | None = None, path: Path | None = None, text: str | None = None
) -> tuple[Pack, bool]:
    """Load the pack (the given text, else the file) and make it the active pack.

    Returns it and whether it changed. Raises FileNotFoundError or PackError and keeps the
    previous pack in force.
    """
    global _active
    pack = parse_pack(text) if text is not None else load_pack_file(path or pack_path())
    changed = _active is None or _active.checksum != pack.checksum
    _active = pack
    if session is not None and (changed or not is_recorded(session, pack)):
        session.add(
            ConditionPack(
                id=str(uuid4()),
                name=pack.name,
                version=pack.version,
                checksum=pack.checksum,
                loaded_at=datetime.now(UTC),
            )
        )
        session.flush()
    return pack, changed


def current_pack(session: Session) -> Pack | None:
    """The pack in force for this database.

    A pack this database never recorded as put in force (it was loaded against a database
    whose changes were later discarded) is not in force here: the shipped pack is loaded.
    """
    pack = _active
    if pack is not None and is_recorded(session, pack):
        return pack
    try:
        loaded, _ = reload_pack(session)
    except (OSError, PackError):
        return pack
    return loaded


def _load_default_at_import() -> None:
    """Put the shipped pack in force when the module is first used, so it is never absent."""
    global _active
    try:
        _active = load_pack_file(pack_path())
    except (OSError, PackError):
        _active = None


_load_default_at_import()


def clear_active() -> None:
    """Forget the active pack (tests)."""
    global _active
    _active = None
