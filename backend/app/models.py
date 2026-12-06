"""SQLAlchemy models: one class per entity in the approved data model."""

from datetime import date, datetime
from typing import Any

from sqlalchemy import (
    JSON,
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(50), nullable=False)
    must_change_password: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default="false"
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default="true"
    )


class UserSession(Base):
    """One sign-in: only the digest of its opaque token is stored."""

    __tablename__ = "sessions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    token_hash: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    last_active_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class Patient(Base):
    """One patient the synthetic dataset identifies, keyed by the FHIR Patient id."""

    __tablename__ = "patients"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    dataset_patient_id: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    display_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    birth_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    dataset_version: Mapped[str | None] = mapped_column(String(100), nullable=True)
    is_synthetic: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)


class AccessLink(Base):
    """An invite or share link for one patient: only the token's digest is stored."""

    __tablename__ = "access_links"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    patient_id: Mapped[str] = mapped_column(String(36), ForeignKey("patients.id"), nullable=False)
    kind: Mapped[str] = mapped_column(String(20), nullable=False)
    token_hash: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    created_by: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class Decision(Base):
    """A clinician's decision on one patient's case."""

    __tablename__ = "decisions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    patient_id: Mapped[str] = mapped_column(String(36), ForeignKey("patients.id"), nullable=False)
    decision: Mapped[str] = mapped_column(String(100), nullable=False)
    recorded_by: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class ClinicianDecision(Base):
    """One decision a clinician recorded on a case; rows are only ever added."""

    __tablename__ = "clinician_decisions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    patient_id: Mapped[str] = mapped_column(String(36), ForeignKey("patients.id"), nullable=False)
    decision: Mapped[str] = mapped_column(String(20), nullable=False)
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    author_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    tier_shown: Mapped[str] = mapped_column(String(50), nullable=False)
    pack_version: Mapped[str] = mapped_column(String(100), nullable=False)


class Outcome(Base):
    """The outcome a clinician records for one patient."""

    __tablename__ = "outcomes"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    patient_id: Mapped[str] = mapped_column(String(36), ForeignKey("patients.id"), nullable=False)
    outcome: Mapped[str] = mapped_column(String(255), nullable=False)
    recorded_by: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class WorkupOutcome(Base):
    """A workup outcome with the tier change it caused; the previous tier stays as history."""

    __tablename__ = "workup_outcomes"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    patient_id: Mapped[str] = mapped_column(String(36), ForeignKey("patients.id"), nullable=False)
    outcome: Mapped[str] = mapped_column(String(20), nullable=False)
    hla_b27_result: Mapped[str] = mapped_column(String(20), nullable=False)
    crp_result: Mapped[str] = mapped_column(String(20), nullable=False)
    crp_value_mg_l: Mapped[float | None] = mapped_column(Float, nullable=True)
    si_joint_mri_result: Mapped[str] = mapped_column(String(20), nullable=False)
    esr_result: Mapped[str | None] = mapped_column(String(20), nullable=True)
    workup_date: Mapped[str | None] = mapped_column(String(10), nullable=True)
    previous_tier: Mapped[str] = mapped_column(String(50), nullable=False)
    tier: Mapped[str] = mapped_column(String(50), nullable=False)
    reason: Mapped[str] = mapped_column(String(100), nullable=False)
    applied_rule: Mapped[str | None] = mapped_column(String(100), nullable=True)
    patient_update_text: Mapped[str] = mapped_column(Text, nullable=False)
    recorded_by: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class ReferralPacket(Base):
    """An exported referral packet, reachable for a limited time by its token."""

    __tablename__ = "referral_packets"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    patient_id: Mapped[str] = mapped_column(String(36), ForeignKey("patients.id"), nullable=False)
    token_hash: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    created_by: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class IntakeAnswer(Base):
    """A patient's answer to one intake question, given through a portal link."""

    __tablename__ = "intake_answers"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    patient_id: Mapped[str] = mapped_column(String(36), ForeignKey("patients.id"), nullable=False)
    question_id: Mapped[str] = mapped_column(String(100), nullable=False)
    answer: Mapped[str] = mapped_column(String(500), nullable=False)
    answered_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class FhirResource(Base):
    """One stored FHIR R4 resource, of one of the eight types the application uses."""

    __tablename__ = "fhir_resources"
    __table_args__ = (
        UniqueConstraint(
            "patient_id",
            "resource_type",
            "resource_fhir_id",
            name="uq_fhir_resources_patient_type_id",
        ),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    patient_id: Mapped[str] = mapped_column(String(36), ForeignKey("patients.id"), nullable=False)
    resource_type: Mapped[str] = mapped_column(String(50), nullable=False)
    resource_fhir_id: Mapped[str] = mapped_column(String(255), nullable=False)
    effective_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    resource: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    source_file: Mapped[str] = mapped_column(Text, nullable=False)
    loaded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class ClaimLine(Base):
    """One synthetic claim line, linked to the patient the FHIR bundle loaded."""

    __tablename__ = "claim_lines"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    patient_id: Mapped[str] = mapped_column(String(36), ForeignKey("patients.id"), nullable=False)
    claim_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    service_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    diagnosis_codes: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    procedure_codes: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    place_of_service: Mapped[str | None] = mapped_column(String(100), nullable=True)
    provider: Mapped[str | None] = mapped_column(String(255), nullable=True)
    source_file: Mapped[str] = mapped_column(Text, nullable=False)
    loaded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class ImagingFinding(Base):
    """A configured phrase matched in a radiology report, with its verbatim sentence."""

    __tablename__ = "imaging_findings"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    patient_id: Mapped[str] = mapped_column(String(36), ForeignKey("patients.id"), nullable=False)
    report_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("fhir_resources.id"), nullable=False
    )
    phrase: Mapped[str] = mapped_column(String(100), nullable=False)
    sentence: Mapped[str] = mapped_column(Text, nullable=False)
    start_offset: Mapped[int] = mapped_column(Integer, nullable=False)
    end_offset: Mapped[int] = mapped_column(Integer, nullable=False)
    report_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    modality: Mapped[str] = mapped_column(String(50), nullable=False)


class EvidenceItem(Base):
    """One evidence item of a scored patient: the signal it supports and the source it links to.

    `source_ref_id` is not a foreign key: a source can be removed after scoring, and the
    evidence-link completeness metric must then report the item as unresolvable.
    """

    __tablename__ = "evidence_items"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    patient_id: Mapped[str] = mapped_column(String(36), ForeignKey("patients.id"), nullable=False)
    signal_key: Mapped[str] = mapped_column(String(100), nullable=False)
    signal_name: Mapped[str] = mapped_column(String(255), nullable=False)
    source_type: Mapped[str] = mapped_column(String(20), nullable=False)
    source_ref_id: Mapped[str] = mapped_column(String(255), nullable=False)
    source_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    code: Mapped[str | None] = mapped_column(String(100), nullable=True)
    as_of: Mapped[date | None] = mapped_column(Date, nullable=True)
    scored_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class EvaluationRun(Base):
    """One evaluation run over the scored cohort, stored so it can be read again."""

    __tablename__ = "evaluation_runs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    threshold: Mapped[float] = mapped_column(Float, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False)
    result: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    dataset_version: Mapped[str] = mapped_column(
        String(100), nullable=False, default="", server_default=""
    )
    pack_version: Mapped[str] = mapped_column(
        String(100), nullable=False, default="", server_default=""
    )
    synthetic_label: Mapped[str] = mapped_column(
        Text, nullable=False, default="", server_default=""
    )
    clinical_note: Mapped[str] = mapped_column(Text, nullable=False, default="", server_default="")


class ModelScore(Base):
    """One imported pre-computed boosted-tree score for a patient. Never computed here."""

    __tablename__ = "model_scores"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    patient_id: Mapped[str] = mapped_column(String(36), ForeignKey("patients.id"), nullable=False)
    model_name: Mapped[str] = mapped_column(String(100), nullable=False)
    model_version: Mapped[str] = mapped_column(String(50), nullable=False)
    score: Mapped[float] = mapped_column(Float, nullable=False)
    source_file: Mapped[str] = mapped_column(Text, nullable=False)
    loaded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class ConditionPack(Base):
    """A condition pack that was put in force: its name, version and file checksum."""

    __tablename__ = "condition_packs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    version: Mapped[str] = mapped_column(String(50), nullable=False)
    checksum: Mapped[str] = mapped_column(String(64), nullable=False)
    loaded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class CriteriaResultRow(Base):
    """The ASAS and SPARTAN criteria results stored when a patient was last scored."""

    __tablename__ = "criteria_results"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    patient_id: Mapped[str] = mapped_column(String(36), ForeignKey("patients.id"), nullable=False)
    as_of: Mapped[date | None] = mapped_column(Date, nullable=True)
    results: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    pack_checksum: Mapped[str] = mapped_column(String(64), nullable=False)
    scored_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class IngestRun(Base):
    """One entry of the ingest run log: counts, failures and elapsed time for one load."""

    __tablename__ = "ingest_runs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    kind: Mapped[str] = mapped_column(String(50), nullable=False)
    source_file: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False)
    counts_by_type: Mapped[dict[str, int]] = mapped_column(JSON, nullable=False, default=dict)
    failures: Mapped[list[dict[str, Any]]] = mapped_column(JSON, nullable=False, default=list)
    elapsed_ms: Mapped[int] = mapped_column(Integer, nullable=False)
    ingest_to_summary_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    patients_loaded: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    failure_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    patient_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
