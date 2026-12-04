"""The pack in force. A rejected reload leaves the previous pack untouched."""

import os
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from sqlalchemy.orm import Session

from app.condition_pack.loader import load_pack_file, parse_pack
from app.condition_pack.schema import Pack
from app.models import ConditionPack

DEFAULT_PACK_PATH = Path(__file__).resolve().parent.parent / "condition_packs" / "axspa.yaml"

_active: Pack | None = None


def pack_path() -> Path:
    return Path(os.getenv("CONDITION_PACK_PATH") or DEFAULT_PACK_PATH)


def active_pack() -> Pack | None:
    return _active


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
    if changed and session is not None:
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


def clear_active() -> None:
    """Forget the active pack (tests)."""
    global _active
    _active = None
