"""Ingest service: parse a FHIR R4 bundle, store its resources and report the outcome.

Stores only the eight resource types the application uses (RESOURCE_TYPES), skips every
other type and every resource that fails FHIR R4 structural validation, and never aborts
the whole file for one bad resource (AC-002). A resource already stored for its patient is
updated in place rather than duplicated, keyed by (patient, resource type, FHIR id), so
loading the same file twice reports the content as replaced rather than doubled (AC-003).
"""

import csv
import io
import json
import os
import time
from dataclasses import dataclass
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any
from uuid import uuid4

from fhir.resources.R4B import get_fhir_model_class
from pydantic import ValidationError
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.demo_dataset import DEMO_SOURCE
from app.models import ClaimLine, CriteriaResultRow, FhirResource, IngestRun, ModelScore, Patient
from app.supplied_dataset import supplied_file

# The eight resource types the application stores (AC-001). Anything else in a bundle
# is skipped, not rejected: the file still loads (AC-002).
RESOURCE_TYPES = (
    "Patient",
    "Encounter",
    "Condition",
    "Observation",
    "MedicationRequest",
    "Procedure",
    "DiagnosticReport",
    "DocumentReference",
)

_DATE_FIELDS = (
    "effectiveDateTime",
    "onsetDateTime",
    "recordedDate",
    "authoredOn",
    "performedDateTime",
    "date",
)

# The local stand-in for the bucket the architecture names
# (docs/sdlc/architecture/adr/file-storage.md). A deployment points this at a mount or
# volume that holds the supplied synthetic bundle files; nothing else in this service
# changes if that storage later becomes a real S3 client.
BUNDLE_STORAGE_DIR = os.getenv("BUNDLE_STORAGE_DIR", "./data/bundles")

# The synthetic bundle files that ship with the application. A key not found in
# BUNDLE_STORAGE_DIR is looked for here, so a fresh deployment can load them at once.
SAMPLE_BUNDLE_DIR = Path(__file__).resolve().parent / "sample_bundles"


# The source file name the demonstration seed (a migration) gives the rows it inserts.
SEED_SOURCE = "demo-seed"


class BundleNotFound(Exception):
    """No bundle file exists for the given storage key."""


class BundleNotParseable(Exception):
    """The file is not a parseable FHIR R4 bundle, or names no storable patient."""


UNUSED_TYPE_REASON = "resource type is not used: it is not one the application uses"


@dataclass
class SkippedEntry:
    resource_type: str
    identifier: str
    reason: str

    @property
    def is_rejection(self) -> bool:
        """True for a resource that failed validation, false for one of an unused type."""
        return self.reason != UNUSED_TYPE_REASON


@dataclass
class LoadOutcome:
    patient_id: str
    counts_by_type: dict[str, int]
    skipped: list[SkippedEntry]
    replaced: bool
    elapsed_ms: int
    dataset_patient_id: str = ""


def read_bundle_file(s3_key: str) -> bytes:
    """The raw bytes of a supplied bundle file, by its storage key."""
    if not s3_key or ".." in Path(s3_key).parts or Path(s3_key).is_absolute():
        raise BundleNotFound(s3_key)
    for folder in (Path(BUNDLE_STORAGE_DIR), SAMPLE_BUNDLE_DIR):
        try:
            return (folder / s3_key).read_bytes()
        except OSError:
            continue
    supplied = supplied_file(s3_key)
    if supplied is not None:
        return supplied
    raise BundleNotFound(s3_key)


def _as_date(value: Any) -> date | None:
    if not isinstance(value, str) or not value:
        return None
    try:
        return datetime.fromisoformat(value[:10]).date()
    except ValueError:
        return None


def _resource_effective_date(raw: dict[str, Any]) -> date | None:
    for field_name in _DATE_FIELDS:
        if field_name in raw:
            parsed = _as_date(raw[field_name])
            if parsed is not None:
                return parsed
    period = raw.get("period")
    if isinstance(period, dict):
        return _as_date(period.get("start"))
    return None


def _patient_fields(raw: dict[str, Any]) -> tuple[str | None, date | None]:
    names = raw.get("name")
    display_name = None
    if isinstance(names, list) and names:
        first = names[0]
        if isinstance(first, dict):
            given = " ".join(first.get("given", []) or [])
            family = first.get("family", "") or ""
            display_name = " ".join(part for part in (given, family) if part) or None
    return display_name, _as_date(raw.get("birthDate"))


def _validate_structurally(resource_type: str, resource_raw: dict[str, Any]) -> str | None:
    """None when the resource passes FHIR R4 structural validation, else the reason."""
    try:
        model_cls = get_fhir_model_class(resource_type)
        model_cls.model_validate(resource_raw)
    except ValidationError as exc:
        first = exc.errors()[0]
        where = ".".join(str(part) for part in first.get("loc", ())) or resource_type
        return f"failed FHIR R4 structural validation at {where}: {first['msg']}"
    return None


class ClaimsNotParseable(Exception):
    """The file is not a claims file: not JSON, or without a list of claim lines."""


@dataclass
class UnmatchedClaims:
    patient_identifier: str
    line_count: int
    reason: str


@dataclass
class ClaimsOutcome:
    patient_ids: list[str]
    lines_stored: int
    unmatched: list[UnmatchedClaims]
    elapsed_ms: int


def _codes(value: Any) -> list[str]:
    if isinstance(value, str):
        value = [part.strip() for part in value.replace("|", ";").split(";")]
    if not isinstance(value, list):
        return []
    return [str(code) for code in value if code]


def _text_or_none(value: Any) -> str | None:
    return str(value).strip() if value not in (None, "") and str(value).strip() else None


def _csv_rows(raw: bytes) -> tuple[list[str], list[dict[str, str]]]:
    """The header names (lower case, no underscores) and the rows of a CSV file."""
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError("the file is not text") from exc
    reader = csv.DictReader(io.StringIO(text))
    names = {name: name.strip().lower().replace("_", "") for name in reader.fieldnames or []}
    rows = [
        {names[k]: (v or "").strip() for k, v in row.items() if k in names}
        for row in reader
        if any((v or "").strip() for v in row.values() if isinstance(v, str))
    ]
    return list(names.values()), rows


_CLAIM_COLUMNS = {
    "patientid": "patientId",
    "patientidentifier": "patientId",
    "claimid": "claimId",
    "servicedate": "serviceDate",
    "diagnosiscodes": "diagnosisCodes",
    "procedurecodes": "procedureCodes",
    "placeofservice": "placeOfService",
    "provider": "provider",
    "description": "description",
}


def _claim_lines_from_csv(raw: bytes) -> list[dict[str, Any]]:
    try:
        header, rows = _csv_rows(raw)
    except (ValueError, csv.Error) as exc:
        raise ClaimsNotParseable("the file is not a claims file") from exc
    if "patientid" not in header and "patientidentifier" not in header:
        raise ClaimsNotParseable("the file has no patient identifier column")
    return [{_CLAIM_COLUMNS[k]: v for k, v in row.items() if k in _CLAIM_COLUMNS} for row in rows]


def load_claims(session: Session, *, raw: bytes, source_file: str) -> ClaimsOutcome:
    """Store each claim line against the loaded patient its identifier names.

    A line whose patient identifier matches no loaded Patient is reported and stored
    nowhere (AC-005). Reloading a file replaces its earlier lines for the same patient.
    """
    started = time.monotonic()
    try:
        document = json.loads(raw)
    except (json.JSONDecodeError, UnicodeDecodeError):
        lines: Any = _claim_lines_from_csv(raw)
    else:
        lines = document.get("claims") if isinstance(document, dict) else document
    if not isinstance(lines, list):
        raise ClaimsNotParseable("the file has no list of claim lines")

    by_patient: dict[str, list[dict[str, Any]]] = {}
    for line in lines:
        if not isinstance(line, dict):
            continue
        identifier = str(line.get("patientId") or "<missing patient identifier>")
        by_patient.setdefault(identifier, []).append(line)

    now = datetime.now(UTC)
    patient_ids: list[str] = []
    unmatched: list[UnmatchedClaims] = []
    stored = 0
    for identifier, group in by_patient.items():
        patient = session.scalars(
            select(Patient).where(Patient.dataset_patient_id == identifier)
        ).first()
        if patient is None:
            unmatched.append(
                UnmatchedClaims(
                    patient_identifier=identifier,
                    line_count=len(group),
                    reason="no loaded FHIR Patient matches this patient identifier",
                )
            )
            continue
        for old in session.scalars(
            select(ClaimLine).where(
                ClaimLine.patient_id == patient.id, ClaimLine.source_file == source_file
            )
        ).all():
            session.delete(old)
        for line in group:
            session.add(
                ClaimLine(
                    id=str(uuid4()),
                    patient_id=patient.id,
                    claim_id=_text_or_none(line.get("claimId")),
                    service_date=_as_date(line.get("serviceDate")),
                    diagnosis_codes=_codes(line.get("diagnosisCodes")),
                    procedure_codes=_codes(line.get("procedureCodes")),
                    place_of_service=_text_or_none(line.get("placeOfService")),
                    provider=_text_or_none(line.get("provider")),
                    source_file=source_file,
                    loaded_at=now,
                )
            )
            stored += 1
        patient_ids.append(patient.dataset_patient_id)

    session.flush()
    return ClaimsOutcome(
        patient_ids=patient_ids,
        lines_stored=stored,
        unmatched=unmatched,
        elapsed_ms=int((time.monotonic() - started) * 1000),
    )


class ModelScoresNotParseable(Exception):
    """The file is not a model score file, or names no model name and version."""


@dataclass
class ModelScoresOutcome:
    model_name: str
    model_version: str
    patient_ids: list[str]
    scores_stored: int
    patients_without_score: list[str]
    unmatched: list[str]
    elapsed_ms: int


def _score_entries_from_csv(raw: bytes) -> tuple[list[tuple[str, Any]], dict[str, Any]]:
    """The (patient identifier, score) rows of a CSV score file and its model header, if any."""
    try:
        header, rows = _csv_rows(raw)
    except (ValueError, csv.Error) as exc:
        raise ModelScoresNotParseable("the file is not a score file") from exc
    if "patientid" not in header or "score" not in header:
        raise ModelScoresNotParseable("the file holds no pre-computed scores")
    entries: list[tuple[str, Any]] = []
    for row in rows:
        try:
            value: Any = float(row.get("score", ""))
        except ValueError:
            value = None
        entries.append((row.get("patientid", ""), value))
    first = rows[0] if rows else {}
    return entries, {"modelName": first.get("modelname"), "modelVersion": first.get("modelversion")}


def _score_entries(document: Any) -> list[tuple[str, Any]]:
    entries = document.get("scores") if isinstance(document, dict) else document
    if isinstance(entries, dict):
        return [(str(k), v) for k, v in entries.items()]
    if not isinstance(entries, list):
        raise ModelScoresNotParseable("the file has no scores")
    return [(str(e.get("patientId") or ""), e.get("score")) for e in entries if isinstance(e, dict)]


MODEL_SCORE_IMPORT = "model-score-import"


def _mark_scored(session: Session, patient: Patient, when: datetime) -> None:
    """Give a patient with no scoring yet a last-scored date: the day its score was imported.

    The mark holds no criteria results; its as-of date is the latest date in the patient's
    records and claims, so the worklist judges the patient on the history it holds. A scoring
    that already exists is left alone.
    """
    known = session.scalars(
        select(CriteriaResultRow.id).where(CriteriaResultRow.patient_id == patient.id)
    ).first()
    if known is None:
        latest = [
            session.scalar(
                select(func.max(FhirResource.effective_date)).where(
                    FhirResource.patient_id == patient.id
                )
            ),
            session.scalar(
                select(func.max(ClaimLine.service_date)).where(ClaimLine.patient_id == patient.id)
            ),
        ]
        dates = [d for d in latest if d is not None]
        session.add(
            CriteriaResultRow(
                id=str(uuid4()),
                patient_id=patient.id,
                as_of=max(dates) if dates else None,
                results={},
                pack_checksum=MODEL_SCORE_IMPORT,
                scored_at=when,
            )
        )


def import_model_scores(
    session: Session,
    *,
    raw: bytes,
    source_file: str,
    model_name: str | None = None,
    model_version: str | None = None,
) -> ModelScoresOutcome:
    """Store each supplied score against its patient. Import only: nothing is trained.

    A score is a number from 0 to 1. Identifiers matching no patient, and invalid scores,
    are reported as unmatched. Patients the file gave no score are listed (AC-036).
    """
    started = time.monotonic()
    try:
        document = json.loads(raw)
    except (json.JSONDecodeError, UnicodeDecodeError):
        entries, header = _score_entries_from_csv(raw)
    else:
        entries = _score_entries(document)
        header = document if isinstance(document, dict) else {}
    name = model_name or _text_or_none(header.get("modelName"))
    version = model_version or _text_or_none(header.get("modelVersion"))
    if not name or not version:
        raise ModelScoresNotParseable("the model name and version are not given")

    now = datetime.now(UTC)
    patient_ids: list[str] = []
    scored: set[str] = set()
    unmatched: list[str] = []
    for identifier, value in entries:
        patient = session.scalars(
            select(Patient).where(Patient.dataset_patient_id == identifier)
        ).first()
        valid = isinstance(value, int | float) and not isinstance(value, bool)
        label = identifier or "<missing patient identifier>"
        if patient is not None and not valid:
            unmatched.append(f"{label}: the score is not a number (non-numeric)")
            continue
        if patient is None or not 0 <= value <= 1:
            unmatched.append(label)
            continue
        if patient.id in scored:
            continue
        for old in session.scalars(select(ModelScore).where(ModelScore.patient_id == patient.id)):
            session.delete(old)
        session.add(
            ModelScore(
                id=str(uuid4()),
                patient_id=patient.id,
                model_name=name,
                model_version=version,
                score=float(value),
                source_file=source_file,
                loaded_at=now,
            )
        )
        scored.add(patient.id)
        patient_ids.append(patient.dataset_patient_id)
        _mark_scored(session, patient, now)
    session.flush()
    # A patient only the demonstration seed put there is not a loaded patient.
    loaded_ids = set(
        session.scalars(
            select(FhirResource.patient_id)
            .where(FhirResource.source_file.notin_((SEED_SOURCE, DEMO_SOURCE)))
            .distinct()
        )
    )
    without = [
        p.dataset_patient_id
        for p in session.scalars(select(Patient).order_by(Patient.dataset_patient_id))
        if p.id not in scored and p.id in loaded_ids
    ]
    return ModelScoresOutcome(
        model_name=name,
        model_version=version,
        patient_ids=patient_ids,
        scores_stored=len(patient_ids),
        patients_without_score=without,
        unmatched=unmatched,
        elapsed_ms=int((time.monotonic() - started) * 1000),
    )


def record_ingest_to_summary(session: Session, dataset_patient_id: str) -> None:
    """Record the time from the start of the patient's latest bundle ingest to now.

    Only the first summary opened after an ingest is measured (AC-017).
    """
    run = session.scalars(
        select(IngestRun)
        .where(
            IngestRun.kind == "bundle",
            IngestRun.patient_id == dataset_patient_id,
            IngestRun.ingest_to_summary_ms.is_(None),
        )
        .order_by(IngestRun.started_at.desc())
    ).first()
    if run is None:
        return
    started = run.started_at
    if started.tzinfo is None:
        started = started.replace(tzinfo=UTC)
    run.ingest_to_summary_ms = max(0, int((datetime.now(UTC) - started).total_seconds() * 1000))
    session.commit()


def _parse_json(raw: bytes) -> Any:
    try:
        return json.loads(raw)
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise BundleNotParseable("the file is not valid JSON") from exc


def _is_bundle(document: Any) -> bool:
    return isinstance(document, dict) and document.get("resourceType") == "Bundle"


def load_bundle(
    session: Session,
    *,
    raw: bytes,
    source_file: str,
    dataset_version: str | None = None,
) -> LoadOutcome:
    """Parse one bundle file and store its eight used resource types for its patient."""
    return _load_document(
        session, _parse_json(raw), source_file=source_file, dataset_version=dataset_version
    )


def load_bundle_file(
    session: Session,
    *,
    raw: bytes,
    source_file: str,
    dataset_version: str | None = None,
) -> list[LoadOutcome]:
    """Load a file that holds one FHIR Bundle, or a JSON list of bundles; one outcome each."""
    document = _parse_json(raw)
    if not isinstance(document, list):
        return [
            _load_document(
                session, document, source_file=source_file, dataset_version=dataset_version
            )
        ]
    if not document or not all(_is_bundle(item) for item in document):
        raise BundleNotParseable("the file is not a list of FHIR Bundles")
    return [
        _load_document(session, item, source_file=source_file, dataset_version=dataset_version)
        for item in document
    ]


def _load_document(
    session: Session,
    document: Any,
    *,
    source_file: str,
    dataset_version: str | None = None,
) -> LoadOutcome:
    started = time.monotonic()
    if not _is_bundle(document):
        raise BundleNotParseable("the file is not a FHIR Bundle")
    entries = document.get("entry")
    if not isinstance(entries, list):
        entries = []

    skipped: list[SkippedEntry] = []
    accepted: list[dict[str, Any]] = []
    patient_raw: dict[str, Any] | None = None

    for entry in entries:
        if not isinstance(entry, dict):
            continue
        resource_raw = entry.get("resource")
        if not isinstance(resource_raw, dict):
            continue
        resource_type = resource_raw.get("resourceType") or ""
        identifier = str(resource_raw.get("id") or "<missing id>")
        if resource_type not in RESOURCE_TYPES:
            skipped.append(
                SkippedEntry(
                    resource_type=resource_type or "<unknown>",
                    identifier=identifier,
                    reason=UNUSED_TYPE_REASON,
                )
            )
            continue
        reason = _validate_structurally(resource_type, resource_raw)
        if reason is not None:
            skipped.append(
                SkippedEntry(resource_type=resource_type, identifier=identifier, reason=reason)
            )
            continue
        if resource_type == "Patient" and patient_raw is None:
            patient_raw = resource_raw
        accepted.append(resource_raw)

    if patient_raw is None and not accepted and skipped:
        # Nothing in the file is usable: store nothing, but report each skipped resource.
        return LoadOutcome(
            patient_id="",
            counts_by_type={},
            skipped=skipped,
            replaced=False,
            elapsed_ms=int((time.monotonic() - started) * 1000),
        )

    if patient_raw is None:
        raise BundleNotParseable("the bundle has no valid Patient resource to store against")

    dataset_patient_id = str(patient_raw["id"])
    display_name, birth_date = _patient_fields(patient_raw)

    existing_patient = session.scalars(
        select(Patient).where(Patient.dataset_patient_id == dataset_patient_id)
    ).first()
    # Records the demonstration seed put there do not count as an earlier load of a file.
    replaced = existing_patient is not None and (
        session.scalars(
            select(FhirResource.id).where(
                FhirResource.patient_id == existing_patient.id,
                FhirResource.source_file.notin_((SEED_SOURCE, DEMO_SOURCE)),
            )
        ).first()
        is not None
    )

    if existing_patient is None:
        patient = Patient(
            id=str(uuid4()),
            dataset_patient_id=dataset_patient_id,
            display_name=display_name,
            birth_date=birth_date,
            dataset_version=dataset_version,
            is_synthetic=True,
        )
        session.add(patient)
        session.flush()
    else:
        patient = existing_patient
        patient.display_name = display_name
        patient.birth_date = birth_date
        if dataset_version:
            patient.dataset_version = dataset_version

    counts_by_type: dict[str, int] = {}
    now = datetime.now(UTC)
    # One query for the patient's stored resources, not one per resource.
    stored = {
        (r.resource_type, r.resource_fhir_id): r
        for r in session.scalars(select(FhirResource).where(FhirResource.patient_id == patient.id))
    }
    for resource_raw in accepted:
        resource_type = str(resource_raw["resourceType"])
        resource_fhir_id = str(resource_raw["id"])
        existing = stored.get((resource_type, resource_fhir_id))
        if existing is None:
            created = FhirResource(
                id=str(uuid4()),
                patient_id=patient.id,
                resource_type=resource_type,
                resource_fhir_id=resource_fhir_id,
                effective_date=_resource_effective_date(resource_raw),
                resource=resource_raw,
                source_file=source_file,
                loaded_at=now,
            )
            session.add(created)
            stored[(resource_type, resource_fhir_id)] = created
        else:
            existing.resource = resource_raw
            existing.effective_date = _resource_effective_date(resource_raw)
            existing.source_file = source_file
            existing.loaded_at = now
        counts_by_type[resource_type] = counts_by_type.get(resource_type, 0) + 1

    session.flush()
    elapsed_ms = int((time.monotonic() - started) * 1000)
    return LoadOutcome(
        patient_id=patient.id,
        counts_by_type=counts_by_type,
        skipped=skipped,
        replaced=replaced,
        elapsed_ms=elapsed_ms,
        dataset_patient_id=dataset_patient_id,
    )
