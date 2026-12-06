"""Score the labelled cohort with the pack in force and compute the PRD metrics.

A patient's label is read from its stored Patient resource: `labelledPositive` (otherwise a
simulated diagnosis date makes the patient positive), `journey` ("strong", "weak" or
"side_door") and `lookAlikeType`. A patient is flagged when its score, as a share of the
pack's High threshold (capped at 1), reaches the operating threshold and its history is
sufficient. Everything is synthetic.
"""

import statistics
from dataclasses import dataclass
from datetime import UTC, date, datetime
from typing import Any
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app import evaluation_models as ev
from app.cohort_dataset import ensure_worklist_patients
from app.condition_pack import registry
from app.condition_pack.schema import Pack
from app.database import SessionLocal
from app.evidence_service import evidence_link_evaluation
from app.models import EvaluationRun, FhirResource, Patient
from app.replay_service import history_dates, simulated_diagnosis_date
from app.schemas import EvaluationMetrics, EvaluationRunRead
from app.services import INSUFFICIENT_TIER, score_patient


@dataclass
class Scored:
    patient: Patient
    positive: bool
    journey: str | None
    look_alike: str | None
    diagnosis: date | None
    share: float
    thin: bool
    insufficient: bool


def _label_fields(session: Session, patient: Patient) -> dict[str, Any]:
    resource = session.scalars(
        select(FhirResource).where(
            FhirResource.patient_id == patient.id, FhirResource.resource_type == "Patient"
        )
    ).first()
    raw: dict[str, Any] = dict(resource.resource or {}) if resource else {}
    for ext in raw.get("extension", []) or []:
        if isinstance(ext, dict) and ext.get("url"):
            key = str(ext["url"]).rsplit("/", 1)[-1]
            raw.setdefault(key, ext.get("valueString", ext.get("valueBoolean")))
    return raw


def share_of(result: dict[str, object], pack: Pack) -> float:
    """The score as a share (0 to 1) of the pack's High threshold; 0 without sufficient history."""
    if result["tier"] == INSUFFICIENT_TIER or pack.high_threshold <= 0:
        return 0.0
    return max(0.0, min(float(result["score"]) / pack.high_threshold, 1.0))  # type: ignore[arg-type]


def score_cohort(session: Session, pack: Pack) -> list[Scored]:
    rows: list[Scored] = []
    for patient in session.scalars(select(Patient).order_by(Patient.dataset_patient_id)):
        raw = _label_fields(session, patient)
        diagnosis = simulated_diagnosis_date(session, patient)
        result = score_patient(session, patient, pack)
        positive = raw.get("labelledPositive")
        rows.append(
            Scored(
                patient=patient,
                positive=bool(positive) if positive is not None else diagnosis is not None,
                journey=str(raw["journey"]) if raw.get("journey") else None,
                look_alike=str(raw["lookAlikeType"]) if raw.get("lookAlikeType") else None,
                diagnosis=diagnosis,
                share=share_of(result, pack),
                thin=bool(result["whatWeNeed"]),
                insufficient=result["tier"] == INSUFFICIENT_TIER,
            )
        )
    return rows


def _ratio(num: int, den: int) -> float | None:
    return round(num / den, 4) if den else None


def lead_days(session: Session, pack: Pack, row: Scored, threshold: float) -> int | None:
    """Days from the first date the patient was flagged to the simulated diagnosis date."""
    if row.diagnosis is None:
        return None
    for day in history_dates(session, row.patient):
        if share_of(score_patient(session, row.patient, pack, day), pack) >= threshold:
            return (row.diagnosis - day).days
    return None


def confusion(rows: list[Scored], threshold: float) -> dict[str, Any]:
    cells: dict[str, list[str]] = {"tp": [], "fp": [], "fn": [], "tn": []}
    for r in rows:
        flagged = r.share >= threshold and not r.insufficient
        key = ("t" if r.positive == flagged else "f") + ("p" if flagged else "n")
        cells[key].append(r.patient.dataset_patient_id)

    def cell(key: str) -> dict[str, Any]:
        return {"count": len(cells[key]), "patientIds": cells[key]}

    return {
        "threshold": threshold,
        "truePositive": cell("tp"),
        "falsePositive": cell("fp"),
        "falseNegative": cell("fn"),
        "trueNegative": cell("tn"),
        "totalScored": len(rows),
    }


def compute_metrics(
    session: Session, pack: Pack, threshold: float, rows: list[Scored] | None = None
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Every metric and the confusion matrix at `threshold`, as camelCase JSON."""
    rows = score_cohort(session, pack) if rows is None else rows

    def flagged(r: Scored) -> bool:
        return r.share >= threshold and not r.insufficient

    matrix = confusion(rows, threshold)
    tp, fp = matrix["truePositive"]["count"], matrix["falsePositive"]["count"]
    fn, tn = matrix["falseNegative"]["count"], matrix["trueNegative"]["count"]

    leads = [
        d
        for r in rows
        if r.positive and flagged(r)
        for d in [lead_days(session, pack, r, threshold)]
        if d is not None
    ]
    sensitivity = []
    for journey in ev.JOURNEYS:
        positives = [r for r in rows if r.positive and r.journey == journey]
        found = sum(flagged(r) for r in positives)
        sensitivity.append(
            {
                "journey": journey,
                "threshold": threshold,
                "sensitivity": _ratio(found, len(positives)),
                "positives": len(positives),
                "detected": found,
            }
        )
    types = sorted({r.look_alike for r in rows if r.look_alike} | set(ev.DEFAULT_LOOK_ALIKES))
    false_high = []
    for kind in types:
        group = [r for r in rows if r.look_alike == kind]
        high = sum(flagged(r) for r in group)
        false_high.append(
            {
                "lookAlikeType": kind,
                "threshold": threshold,
                "rate": _ratio(high, len(group)),
                "patients": len(group),
                "falseHigh": high,
            }
        )
    sens = _ratio(tp, tp + fn)
    spec = _ratio(tn, tn + fp)
    ppv = None
    if sens is not None and spec is not None:
        true_part = sens * ev.PREVALENCE
        denominator = true_part + (1 - spec) * (1 - ev.PREVALENCE)
        ppv = round(true_part / denominator, 4) if denominator else None
    thin = [r for r in rows if r.thin]
    labelled = sum(r.insufficient for r in thin)
    link = evidence_link_evaluation(session)
    metrics = {
        "medianLeadTime": {
            "threshold": threshold,
            "medianDays": float(statistics.median(leads)) if leads else None,
            "patientsCounted": len(leads),
        },
        "journeySensitivity": sensitivity,
        "falseHighRates": false_high,
        "ppvAtPrevalence": {"threshold": threshold, "prevalence": ev.PREVALENCE, "ppv": ppv},
        "insufficientHistory": {
            "threshold": threshold,
            "coverage": _ratio(labelled, len(thin)),
            "thinPatients": len(thin),
            "labelledInsufficient": labelled,
        },
        "evidenceLinkCompleteness": {
            "total": link["total"],
            "resolvable": link["resolvable"],
            "percentage": link["percentage"],
        },
    }
    return metrics, matrix


def create_run(session: Session, threshold: float, pack: Pack | None) -> EvaluationRun:
    """A queued run that already carries its labels and versions."""
    run = EvaluationRun(
        id=f"E-{uuid4().hex[:12]}",
        threshold=threshold,
        status=ev.QUEUED,
        result={},
        created_at=datetime.now(UTC),
        dataset_version=ev.DATASET_VERSION,
        pack_version=pack.version if pack else "",
        synthetic_label=ev.SYNTHETIC_LABEL,
        clinical_note=ev.CLINICAL_NOTE,
    )
    session.add(run)
    session.commit()
    return run


def execute_run(run_id: str, session_factory: Any = SessionLocal) -> None:
    """Compute a run in its own session (the background worker); a failure marks it failed."""
    with session_factory() as session:
        run = session.get(EvaluationRun, run_id)
        if run is None:
            return
        try:
            run.status = ev.RUNNING
            session.commit()
            ensure_worklist_patients(session)
            pack = registry.current_pack(session)
            if pack is None:
                raise RuntimeError("no condition pack is in force")
            metrics, matrix = compute_metrics(session, pack, run.threshold)
            run.pack_version = pack.version
            run.result = {"metrics": metrics, "confusionMatrix": matrix}
            run.status = ev.COMPLETE
        except Exception:
            session.rollback()
            run = session.get(EvaluationRun, run_id)
            if run is not None:
                run.status = ev.FAILED
        session.commit()


def read_run(run: EvaluationRun) -> EvaluationRunRead:
    done = run.status == ev.COMPLETE and bool(run.result)
    return EvaluationRunRead.model_validate(
        {
            "runId": run.id,
            "status": run.status,
            "threshold": run.threshold,
            "syntheticLabel": run.synthetic_label,
            "clinicalNote": run.clinical_note,
            "datasetVersion": run.dataset_version,
            "packVersion": run.pack_version,
            "createdAt": run.created_at.isoformat(),
            "metrics": EvaluationMetrics.model_validate(run.result["metrics"]) if done else None,
            "confusionMatrix": run.result["confusionMatrix"] if done else None,
        }
    )
