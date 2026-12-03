"""Ingest endpoints: load synthetic FHIR R4 bundles and read the ingest run log.

Generated from the approved API spec. Each route declares its request model, its response
model and the errors it can return; the body is a stub until the ingest service (US-001.2)
is implemented.
"""

from typing import Annotated

from fastapi import APIRouter, Depends

from app import errors
from app.auth import current_user
from app.models import User
from app.schemas import BundleLoadReport, BundleLoadRequest, IngestRunRead

router = APIRouter(prefix="/api/ingest", tags=["Ingest"])


@router.post(
    "/bundles",
    response_model=BundleLoadReport,
    responses={
        errors.BUNDLE_FILE_NOT_FOUND.status: {"description": errors.BUNDLE_FILE_NOT_FOUND.message},
        errors.BUNDLE_NOT_PARSEABLE.status: {"description": errors.BUNDLE_NOT_PARSEABLE.message},
    },
)
def load_bundles(
    body: BundleLoadRequest,
    user: Annotated[User, Depends(current_user)],
) -> BundleLoadReport:
    """Load one or more synthetic FHIR R4 bundle files for a patient."""
    raise NotImplementedError


@router.get("/runs", response_model=list[IngestRunRead])
def list_ingest_runs(
    user: Annotated[User, Depends(current_user)],
) -> list[IngestRunRead]:
    """The ingest run log with counts, failures and elapsed time per run."""
    raise NotImplementedError
