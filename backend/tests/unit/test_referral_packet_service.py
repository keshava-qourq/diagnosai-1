"""AC-117, AC-118: the packet assembles every section from the case summary."""

import pytest
from sqlalchemy.orm import Session

from app.cohort_dataset import ensure_patient
from app.condition_pack import registry
from app.referral_packet_service import build_packet
from app.seeded_scoring import ensure_seeded_scoring
from app.services import find_patient


@pytest.fixture
def packet(db_session: Session):  # noqa: ANN201
    ensure_patient(db_session, "synth-hero-01")
    ensure_seeded_scoring(db_session, "synth-hero-01")
    patient = find_patient(db_session, "synth-hero-01")
    pack = registry.current_pack(db_session)
    assert patient is not None and pack is not None
    return build_packet(db_session, patient, pack), pack


def test_ac117_has_every_section(packet) -> None:  # noqa: ANN001
    content, _ = packet
    titles = [s.title for s in content.sections]
    assert titles[0] == "Evidence for"
    assert "Evidence against" in titles
    assert "Conflicting labels" in titles
    assert "Suggested workup, with reasoning" in titles
    assert "Recorded decision" in titles
    assert all(s.lines for s in content.sections)


def test_ac118_carries_pack_version_and_generation_date(packet) -> None:  # noqa: ANN001
    content, pack = packet
    assert content.pack_version == pack.version
    assert len(content.generated_at) == 10
