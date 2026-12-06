"""Unit tests for the cohort evaluation (AC-124 to AC-127)."""

from types import SimpleNamespace

from sqlalchemy.orm import Session

from app.condition_pack.loader import parse_pack
from app.condition_pack.registry import DEFAULT_PACK_PATH
from app.evaluation_service import (
    Scored,
    compute_metrics,
    confusion,
    create_run,
    read_run,
    share_of,
)


def _row(pid: str, share: float, positive: bool, **kw: object) -> Scored:
    base: dict[str, object] = {
        "journey": None,
        "look_alike": None,
        "diagnosis": None,
        "thin": False,
        "insufficient": False,
    }
    base.update(kw)
    return Scored(
        patient=SimpleNamespace(dataset_patient_id=pid, id=pid),  # type: ignore[arg-type]
        positive=positive,
        share=share,
        **base,  # type: ignore[arg-type]
    )


def _pack():  # noqa: ANN202
    return parse_pack(DEFAULT_PACK_PATH.read_text(encoding="utf-8"))


def test_ac125_matrix_cells_list_their_patients_and_add_up() -> None:
    rows = [
        _row("a", 0.9, True),
        _row("b", 0.9, False),
        _row("c", 0.1, True),
        _row("d", 0.1, False),
        _row("e", 0.9, True, insufficient=True),
    ]
    m = confusion(rows, 0.7)
    assert m["truePositive"]["patientIds"] == ["a"]
    assert m["falsePositive"]["patientIds"] == ["b"]
    assert m["falseNegative"]["patientIds"] == ["c", "e"]
    assert m["trueNegative"]["count"] == 1
    assert m["totalScored"] == 5
    assert m["threshold"] == 0.7


def test_ac126_a_new_threshold_changes_the_matrix() -> None:
    rows = [_row("a", 0.6, True), _row("b", 0.2, False)]
    assert confusion(rows, 0.7)["truePositive"]["count"] == 0
    assert confusion(rows, 0.5)["truePositive"]["count"] == 1


def test_ac124_metrics_cover_journeys_look_alikes_and_ppv(db_session: Session) -> None:
    rows = [
        _row("a", 0.9, True, journey="strong"),
        _row("b", 0.1, True, journey="weak"),
        _row("c", 0.9, False, look_alike="fibromyalgia"),
        _row("d", 0.1, False, look_alike="osteitis condensans ilii", thin=True, insufficient=True),
    ]
    metrics, matrix = compute_metrics(db_session, _pack(), 0.7, rows)
    by = {s["journey"]: s for s in metrics["journeySensitivity"]}
    assert by["strong"]["sensitivity"] == 1.0
    assert by["weak"]["sensitivity"] == 0.0
    assert by["side_door"]["sensitivity"] is None
    rates = {r["lookAlikeType"]: r["rate"] for r in metrics["falseHighRates"]}
    assert rates["fibromyalgia"] == 1.0
    assert rates["osteitis condensans ilii"] == 0.0
    assert metrics["insufficientHistory"]["coverage"] == 1.0
    assert 0 < metrics["ppvAtPrevalence"]["ppv"] < 1
    assert metrics["ppvAtPrevalence"]["prevalence"] == 0.05
    assert matrix["totalScored"] == 4


def test_ac124_lead_time_is_none_without_diagnosis_dates(db_session: Session) -> None:
    rows = [_row("a", 0.9, True, diagnosis=None)]
    metrics, _ = compute_metrics(db_session, _pack(), 0.7, rows)
    assert metrics["medianLeadTime"]["medianDays"] is None


def test_ac126_share_is_capped_at_one_and_zero_when_insufficient() -> None:
    pack = _pack()
    assert share_of({"tier": "high", "score": pack.high_threshold * 3}, pack) == 1.0
    assert share_of({"tier": "Insufficient history", "score": 99}, pack) == 0.0


def test_ac127_run_is_labelled_with_versions_and_note(db_session: Session) -> None:
    run = create_run(db_session, 0.7, _pack())
    read = read_run(run)
    assert read.status == "queued"
    assert read.metrics is None
    assert read.confusion_matrix is None
    assert read.dataset_version == "synthetic-labelled-cohort-v1"
    assert read.pack_version == _pack().version
    assert "synthetic" in read.synthetic_label.lower()
    assert "mechanical behaviour and not clinical accuracy" in read.clinical_note
