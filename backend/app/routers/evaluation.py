"""Cohort evaluation: start a run and poll it. Internal view, refused to demo-viewers."""

from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy.orm import Session

from app import errors
from app.auth import clinician_user
from app.condition_pack import registry
from app.database import get_db
from app.evaluation_service import create_run, execute_run, read_run
from app.models import EvaluationRun, User
from app.schemas import EvaluationRunAccepted, EvaluationRunRead, EvaluationRunRequest

router = APIRouter(prefix="/api", tags=["Evaluation"])


@router.post(
    "/evaluation/runs",
    response_model=EvaluationRunAccepted,
    status_code=202,
    responses={
        401: {"description": errors.NOT_SIGNED_IN.message},
        403: {"description": errors.ROLE_NOT_ALLOWED.message},
        422: {"description": errors.EVALUATION_THRESHOLD_INVALID.message},
    },
)
def start_evaluation_run(
    body: EvaluationRunRequest,
    background: BackgroundTasks,
    _user: Annotated[User, Depends(clinician_user)],
    session: Annotated[Session, Depends(get_db)],
) -> EvaluationRunAccepted:
    """Accepts a run at the threshold and returns its id while a worker computes."""
    if not 0.0 <= body.threshold <= 1.0:
        raise HTTPException(
            errors.EVALUATION_THRESHOLD_INVALID.status, errors.EVALUATION_THRESHOLD_INVALID.message
        )
    run = create_run(session, body.threshold, registry.current_pack(session))
    background.add_task(execute_run, run.id)
    return EvaluationRunAccepted(run_id=run.id, threshold=run.threshold, status=run.status)


@router.get(
    "/evaluation/runs/{run_id}",
    response_model=EvaluationRunRead,
    responses={
        401: {"description": errors.NOT_SIGNED_IN.message},
        403: {"description": errors.ROLE_NOT_ALLOWED.message},
        404: {"description": errors.EVALUATION_RUN_NOT_FOUND.message},
    },
)
def read_evaluation_run(
    run_id: str,
    _user: Annotated[User, Depends(clinician_user)],
    session: Annotated[Session, Depends(get_db)],
) -> EvaluationRunRead:
    """Returns the labelled result of the run."""
    run = session.get(EvaluationRun, run_id)
    if run is None:
        raise HTTPException(
            errors.EVALUATION_RUN_NOT_FOUND.status, errors.EVALUATION_RUN_NOT_FOUND.message
        )
    return read_run(run)
