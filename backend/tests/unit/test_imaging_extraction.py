"""Unit tests for deterministic imaging finding extraction (AC-032, AC-034, AC-035)."""

from datetime import UTC, date, datetime
from uuid import uuid4

from sqlalchemy.orm import Session

from app.imaging_extraction import extract_findings, store_findings
from app.models import FhirResource, Patient
from app.source_service import resolve_source
from app.timeline_service import build_items

TEXT = "MRI of the sacroiliac joints. Bone marrow edema on the iliac side only. No erosions."


def _report(db: Session, text: str) -> tuple[Patient, FhirResource]:
    p = Patient(id=str(uuid4()), dataset_patient_id=f"P-{uuid4().hex[:8]}")
    db.add(p)
    db.flush()
    r = FhirResource(
        id=str(uuid4()),
        patient_id=p.id,
        resource_type="DiagnosticReport",
        resource_fhir_id="d1",
        effective_date=date(2024, 3, 1),
        resource={"modality": "MRI", "conclusion": text},
        source_file="f",
        loaded_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    db.add(r)
    db.flush()
    return p, r


def test_ac032_each_phrase_quotes_the_verbatim_sentence() -> None:
    found = extract_findings(TEXT, date(2024, 3, 1), "mri")
    assert {f.phrase for f in found} == {"bone marrow edema", "iliac side only", "no erosions"}
    quoted = {f.sentence for f in found}
    assert "Bone marrow edema on the iliac side only." in quoted
    assert "No erosions." in quoted
    assert all(TEXT[f.start : f.end] == f.sentence for f in found)
    assert all(f.modality == "mri" and f.report_date == date(2024, 3, 1) for f in found)


def test_ac034_no_phrase_means_no_findings(db_session: Session) -> None:
    assert extract_findings("Normal study. Nothing to report.", None, "mri") == []
    p, r = _report(db_session, "Normal study.")
    assert store_findings(db_session, r) == []
    items = build_items(db_session, p)
    assert [i.category for i in items] == ["imaging"]
    assert [s.source_type for s in items[0].source_links] == ["record"]


def test_ac035_same_report_twice_gives_identical_findings(db_session: Session) -> None:
    _, r = _report(db_session, TEXT)
    first = [(f.id, f.phrase, f.sentence) for f in store_findings(db_session, r)]
    second = [(f.id, f.phrase, f.sentence) for f in store_findings(db_session, r)]
    assert first == second and len(first) == 3


def test_ac033_finding_resolves_to_report_text_with_offsets(db_session: Session) -> None:
    p, r = _report(db_session, TEXT)
    items = build_items(db_session, p)
    links = [s for s in items[0].source_links if s.source_type == "finding"]
    assert len(links) == 3
    for link in links:
        d = resolve_source(db_session, "finding", link.source_ref_id)
        assert d is not None and d.text == TEXT
        o = d.quote_offsets[0]
        assert d.text[o.start : o.end] == d.raw_values["sentence"]
        assert d.raw_values["modality"] == "mri"
