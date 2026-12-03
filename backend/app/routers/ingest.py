"""Ingest endpoints: load synthetic FHIR R4 bundles and read the ingest run log."""

from datetime import UTC, datetime
from typing import Annotated
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import errors
from app.auth import current_user
from app.database import get_db
from app.ingest_service import BundleNotFound, BundleNotParseable, load_bundle, read_bundle_file
from app.models import IngestRun, User
from app.schemas import BundleLoadReport, BundleLoadRequest, IngestRunRead, SkippedResource

router = APIRouter(prefix="/api/ingest", tags=["Ingest"])


@router.post(
    "/bundles",
    response_model=list[BundleLoadReport],
    responses={
        errors.BUNDLE_FILE_NOT_FOUND.status: {"description": errors.BUNDLE_FILE_NOT_FOUND.message},
        errors.BUNDLE_NOT_PARSEABLE.status: {"description": errors.BUNDLE_NOT_PARSEABLE.message},
    },
)
def load_bundles(
    body: BundleLoadRequest,
    user: Annotated[User, Depends(current_user)],
    session: Annotated[Session, Depends(get_db)],
) -> list[BundleLoadReport]:
    """Load one or more synthetic FHIR R4 bundle files, one report per file."""
    if not body.s3_keys:
        raise HTTPException(422, "A bundle file is required: supply at least one key.")
    reports: list[BundleLoadReport] = []
    for s3_key in body.s3_keys:
        started_at = datetime.now(UTC)
        try:
            raw = read_bundle_file(s3_key)
        except BundleNotFound:
            raise HTTPException(
                errors.BUNDLE_FILE_NOT_FOUND.status, errors.BUNDLE_FILE_NOT_FOUND.message
            ) from None
        try:
            outcome = load_bundle(
                session, raw=raw, source_file=s3_key, dataset_version=body.dataset_version
            )
        except BundleNotParseable:
            raise HTTPException(
                errors.BUNDLE_NOT_PARSEABLE.status, errors.BUNDLE_NOT_PARSEABLE.message
            ) from None

        run = IngestRun(
            id=str(uuid4()),
            kind="bundle",
            source_file=s3_key,
            status="replaced" if outcome.replaced else "succeeded",
            counts_by_type=outcome.counts_by_type,
            failures=[
                {"resourceType": s.resource_type, "identifier": s.identifier, "reason": s.reason}
                for s in outcome.skipped
            ],
            elapsed_ms=outcome.elapsed_ms,
            ingest_to_summary_ms=None,
            started_at=started_at,
        )
        session.add(run)
        session.commit()

        reports.append(
            BundleLoadReport(
                ingest_run_id=run.id,
                patient_id=outcome.dataset_patient_id,
                counts_by_type=outcome.counts_by_type,
                skipped=[
                    SkippedResource(
                        resource_type=s.resource_type, identifier=s.identifier, reason=s.reason
                    )
                    for s in outcome.skipped
                ],
                replaced=outcome.replaced,
                elapsed_ms=outcome.elapsed_ms,
            )
        )
    return reports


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
            ingest_to_summary_ms=run.ingest_to_summary_ms,
            started_at=run.started_at.isoformat(),
        )
        for run in runs
    ]
