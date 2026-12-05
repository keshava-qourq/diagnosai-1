"""Ingest endpoints: load synthetic FHIR R4 bundles and read the ingest run log."""

import time
from datetime import UTC, datetime
from typing import Annotated
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import errors
from app.auth import current_user
from app.database import get_db
from app.ingest_service import (
    BundleNotFound,
    BundleNotParseable,
    ClaimsNotParseable,
    ModelScoresNotParseable,
    import_model_scores,
    load_bundle_file,
    read_bundle_file,
)
from app.ingest_service import load_claims as store_claims
from app.models import IngestRun, User
from app.schemas import (
    BundleLoadReport,
    BundleLoadRequest,
    BundleLoadResponse,
    ClaimsLoadReport,
    ClaimsLoadRequest,
    FailedBundleFile,
    IngestRunRead,
    ModelScoresLoadReport,
    ModelScoresLoadRequest,
    SkippedResource,
    UnmatchedClaimIdentifier,
)

router = APIRouter(prefix="/api/ingest", tags=["Ingest"])


@router.post(
    "/bundles",
    response_model=BundleLoadResponse,
    responses={
        errors.BUNDLE_FILE_NOT_FOUND.status: {"description": errors.BUNDLE_FILE_NOT_FOUND.message},
        errors.BUNDLE_NOT_PARSEABLE.status: {"description": errors.BUNDLE_NOT_PARSEABLE.message},
    },
)
def load_bundles(
    body: BundleLoadRequest,
    user: Annotated[User, Depends(current_user)],
    session: Annotated[Session, Depends(get_db)],
) -> BundleLoadResponse:
    """Load one or more synthetic FHIR R4 bundle files, one report per file."""
    if not body.s3_keys:
        raise HTTPException(errors.BUNDLE_FILE_REQUIRED.status, errors.BUNDLE_FILE_REQUIRED.message)
    started_at = datetime.now(UTC)
    started = time.monotonic()
    single = len(body.s3_keys) == 1
    run_id = str(uuid4())
    outcomes = []
    failed_files: list[FailedBundleFile] = []
    for s3_key in body.s3_keys:
        try:
            raw = read_bundle_file(s3_key)
        except BundleNotFound:
            if single:
                raise HTTPException(
                    errors.BUNDLE_FILE_NOT_FOUND.status, errors.BUNDLE_FILE_NOT_FOUND.message
                ) from None
            failed_files.append(FailedBundleFile(source_file=s3_key, reason="file not found"))
            continue
        try:
            file_outcomes = load_bundle_file(
                session, raw=raw, source_file=s3_key, dataset_version=body.dataset_version
            )
        except BundleNotParseable as exc:
            if single:
                raise HTTPException(
                    errors.BUNDLE_NOT_PARSEABLE.status, errors.BUNDLE_NOT_PARSEABLE.message
                ) from None
            failed_files.append(FailedBundleFile(source_file=s3_key, reason=str(exc)))
            continue
        outcomes.extend(file_outcomes)

    elapsed_ms = int((time.monotonic() - started) * 1000)
    counts: dict[str, int] = {}
    for outcome in outcomes:
        for resource_type, count in outcome.counts_by_type.items():
            counts[resource_type] = counts.get(resource_type, 0) + count
    failures = [
        {"resourceType": "BundleFile", "identifier": f.source_file, "reason": f.reason}
        for f in failed_files
    ]
    rejected = 0
    if single:
        failures = [
            {"resourceType": s.resource_type, "identifier": s.identifier, "reason": s.reason}
            for o in outcomes
            for s in o.skipped
        ]
    rejected = sum(1 for o in outcomes for s in o.skipped if s.is_rejection)
    failure_total = len(failed_files) + rejected
    session.add(
        IngestRun(
            id=run_id,
            kind="bundle",
            source_file=", ".join(body.s3_keys) if single else f"{len(body.s3_keys)} bundle files",
            status="replaced" if single and outcomes[0].replaced else "succeeded",
            counts_by_type=counts,
            failures=failures,
            elapsed_ms=elapsed_ms,
            ingest_to_summary_ms=None,
            patients_loaded=len(outcomes),
            failure_count=failure_total,
            patient_id=outcomes[0].dataset_patient_id if len(outcomes) == 1 else None,
            started_at=started_at,
        )
    )
    session.commit()

    reports = [
        BundleLoadReport(
            ingest_run_id=run_id,
            patient_id=o.dataset_patient_id,
            counts_by_type=o.counts_by_type,
            skipped=[
                SkippedResource(
                    resource_type=s.resource_type, identifier=s.identifier, reason=s.reason
                )
                for s in o.skipped
            ],
            replaced=o.replaced,
            elapsed_ms=o.elapsed_ms,
        )
        for o in outcomes
    ]
    return BundleLoadResponse(
        reports=reports,
        failed_files=failed_files,
        patients_loaded=len(reports),
        failure_count=failure_total,
        elapsed_ms=elapsed_ms,
    )


@router.post(
    "/claims",
    response_model=ClaimsLoadReport,
    responses={
        errors.CLAIMS_FILE_NOT_FOUND.status: {"description": errors.CLAIMS_FILE_NOT_FOUND.message},
        errors.CLAIMS_NOT_PARSEABLE.status: {"description": errors.CLAIMS_NOT_PARSEABLE.message},
    },
)
def load_claims(
    body: ClaimsLoadRequest,
    user: Annotated[User, Depends(current_user)],
    session: Annotated[Session, Depends(get_db)],
) -> ClaimsLoadReport:
    """Load the synthetic claims file, linking each claim line to the same patient.

    Unmatched patient identifiers are reported as errors and attached to no patient.
    """
    started_at = datetime.now(UTC)
    try:
        raw = read_bundle_file(body.s3_key)
    except BundleNotFound:
        raise HTTPException(
            errors.CLAIMS_FILE_NOT_FOUND.status, errors.CLAIMS_FILE_NOT_FOUND.message
        ) from None
    try:
        outcome = store_claims(session, raw=raw, source_file=body.s3_key)
    except ClaimsNotParseable:
        raise HTTPException(
            errors.CLAIMS_NOT_PARSEABLE.status, errors.CLAIMS_NOT_PARSEABLE.message
        ) from None

    failures = [
        {
            "resourceType": "ClaimLine",
            "identifier": u.patient_identifier,
            "reason": u.reason,
        }
        for u in outcome.unmatched
    ]
    run = IngestRun(
        id=str(uuid4()),
        kind="claims",
        source_file=body.s3_key,
        status="failed" if failures and not outcome.lines_stored else "succeeded",
        counts_by_type={"ClaimLine": outcome.lines_stored},
        failures=failures,
        elapsed_ms=outcome.elapsed_ms,
        ingest_to_summary_ms=None,
        started_at=started_at,
    )
    session.add(run)
    session.commit()
    return ClaimsLoadReport(
        ingest_run_id=run.id,
        patient_ids=outcome.patient_ids,
        lines_stored=outcome.lines_stored,
        errors=[
            UnmatchedClaimIdentifier(
                patient_identifier=u.patient_identifier, line_count=u.line_count, reason=u.reason
            )
            for u in outcome.unmatched
        ],
        elapsed_ms=outcome.elapsed_ms,
    )


@router.post(
    "/model-scores",
    response_model=ModelScoresLoadReport,
    responses={
        errors.MODEL_SCORES_FILE_NOT_FOUND.status: {
            "description": errors.MODEL_SCORES_FILE_NOT_FOUND.message
        },
        errors.MODEL_SCORES_NOT_PARSEABLE.status: {
            "description": errors.MODEL_SCORES_NOT_PARSEABLE.message
        },
    },
)
def load_model_scores(
    body: ModelScoresLoadRequest,
    user: Annotated[User, Depends(current_user)],
    session: Annotated[Session, Depends(get_db)],
) -> ModelScoresLoadReport:
    """Import pre-computed boosted-tree scores keyed by patient identifier. Import only."""
    started_at = datetime.now(UTC)
    try:
        raw = read_bundle_file(body.s3_key)
    except BundleNotFound:
        raise HTTPException(
            errors.MODEL_SCORES_FILE_NOT_FOUND.status, errors.MODEL_SCORES_FILE_NOT_FOUND.message
        ) from None
    try:
        outcome = import_model_scores(
            session,
            raw=raw,
            source_file=body.s3_key,
            model_name=body.model_name,
            model_version=body.model_version,
        )
    except ModelScoresNotParseable:
        raise HTTPException(
            errors.MODEL_SCORES_NOT_PARSEABLE.status, errors.MODEL_SCORES_NOT_PARSEABLE.message
        ) from None
    failures = [
        {
            "resourceType": "ModelScore",
            "identifier": identifier,
            "reason": "no loaded patient matches this identifier, or the score is not 0 to 1",
        }
        for identifier in outcome.unmatched
    ]
    run = IngestRun(
        id=str(uuid4()),
        kind="model_scores",
        source_file=body.s3_key,
        status="failed" if failures and not outcome.scores_stored else "succeeded",
        counts_by_type={"ModelScore": outcome.scores_stored},
        failures=failures,
        elapsed_ms=outcome.elapsed_ms,
        ingest_to_summary_ms=None,
        started_at=started_at,
    )
    session.add(run)
    session.commit()
    return ModelScoresLoadReport(
        ingest_run_id=run.id,
        model_name=outcome.model_name,
        model_version=outcome.model_version,
        scores_stored=outcome.scores_stored,
        patient_ids=outcome.patient_ids,
        patients_without_score=outcome.patients_without_score,
        unmatched_identifiers=outcome.unmatched,
        elapsed_ms=outcome.elapsed_ms,
    )


@router.get("/runs", response_model=list[IngestRunRead])
def list_ingest_runs(
    user: Annotated[User, Depends(current_user)],
    session: Annotated[Session, Depends(get_db)],
) -> list[IngestRunRead]:
    """The ingest run log with counts, failures and elapsed time per run."""
    runs = session.scalars(select(IngestRun).order_by(IngestRun.started_at.desc())).all()
    return [
        IngestRunRead(
            id=run.id,
            kind=run.kind,
            source_file=run.source_file,
            status=run.status,
            counts_by_type=run.counts_by_type,
            failures=[SkippedResource(**failure) for failure in run.failures],
            elapsed_ms=run.elapsed_ms,
            patients_loaded=run.patients_loaded,
            failure_count=run.failure_count,
            patient_id=run.patient_id,
            ingest_to_summary_ms=run.ingest_to_summary_ms,
            started_at=run.started_at.isoformat(),
        )
        for run in runs
    ]
