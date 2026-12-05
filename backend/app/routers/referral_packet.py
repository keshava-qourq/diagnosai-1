"""Referral packet export: a PDF of the case for the specialist, returned as a pre-signed link."""

import hashlib
import os
import secrets
import tempfile
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Annotated
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import errors
from app.auth import clinician_user
from app.cohort_dataset import ensure_patient
from app.condition_pack import registry
from app.database import get_db
from app.models import ReferralPacket, User
from app.referral_packet_pdf import render_pdf
from app.referral_packet_service import build_packet
from app.schemas import ReferralPacketResponse
from app.seeded_scoring import ensure_seeded_scoring
from app.services import SYNTHETIC_LABEL, find_patient

router = APIRouter(prefix="/api", tags=["Referral packet"])

PACKET_LIFETIME = timedelta(hours=24)


def _local_dir() -> Path:
    folder = Path(
        os.getenv("PACKET_STORAGE_DIR") or Path(tempfile.gettempdir()) / "referral-packets"
    )
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def _store(packet_id: str, token: str, pdf: bytes) -> str:
    """Stores the PDF and returns its time-limited link: pre-signed when S3 is configured."""
    bucket = os.getenv("S3_BUCKET")
    if bucket:
        import boto3

        client = boto3.client("s3", endpoint_url=os.getenv("S3_ENDPOINT_URL") or None)
        key = f"referral-packets/{packet_id}.pdf"
        client.put_object(Bucket=bucket, Key=key, Body=pdf, ContentType="application/pdf")
        return client.generate_presigned_url(
            "get_object",
            Params={"Bucket": bucket, "Key": key},
            ExpiresIn=int(PACKET_LIFETIME.total_seconds()),
        )
    (_local_dir() / f"{packet_id}.pdf").write_bytes(pdf)
    return f"/api/referral-packets/{token}/pdf"


@router.post(
    "/patients/{patient_id}/referral-packet",
    response_model=ReferralPacketResponse,
    status_code=201,
    responses={
        401: {"description": errors.NOT_SIGNED_IN.message},
        403: {"description": errors.ROLE_NOT_ALLOWED.message},
        404: {"description": errors.PATIENT_NOT_FOUND.message},
    },
)
def create_referral_packet(
    patient_id: str,
    user: Annotated[User, Depends(clinician_user)],
    session: Annotated[Session, Depends(get_db)],
) -> ReferralPacketResponse:
    """Renders the packet PDF, stores it and returns a time-limited pre-signed URL."""
    ensure_patient(session, patient_id)
    ensure_seeded_scoring(session, patient_id)
    patient = find_patient(session, patient_id)
    if patient is None:
        raise HTTPException(errors.PATIENT_NOT_FOUND.status, errors.PATIENT_NOT_FOUND.message)
    pack = registry.current_pack(session)
    if pack is None:
        raise HTTPException(
            errors.NO_ACTIVE_CONDITION_PACK.status, errors.NO_ACTIVE_CONDITION_PACK.message
        )
    now = datetime.now(UTC)
    content = build_packet(session, patient, pack, now)
    pdf = render_pdf(content)
    token = secrets.token_urlsafe(32)
    row = ReferralPacket(
        id=str(uuid4()),
        patient_id=patient.id,
        token_hash=hashlib.sha256(token.encode()).hexdigest(),
        created_by=user.id,
        created_at=now,
        expires_at=now + PACKET_LIFETIME,
    )
    link = _store(row.id, token, pdf)
    session.add(row)
    session.commit()
    return ReferralPacketResponse(
        packet_id=row.id,
        url=link,
        expires_at=row.expires_at.isoformat(),
        pack_version=content.pack_version,
        generated_at=content.generated_at,
        label=SYNTHETIC_LABEL,
    )


@router.get("/referral-packets/{token}/pdf", include_in_schema=False)
def download_referral_packet(token: str, session: Annotated[Session, Depends(get_db)]) -> Response:
    """The stored PDF behind a time-limited link; an unknown or expired token reveals nothing."""
    row = session.scalar(
        select(ReferralPacket).where(
            ReferralPacket.token_hash == hashlib.sha256(token.encode()).hexdigest()
        )
    )
    path = _local_dir() / f"{row.id}.pdf" if row else None
    if row is None or row.expires_at <= datetime.now(UTC) or path is None or not path.is_file():
        raise HTTPException(errors.LINK_NO_LONGER_VALID.status, errors.LINK_NO_LONGER_VALID.message)
    return Response(path.read_bytes(), media_type="application/pdf")
