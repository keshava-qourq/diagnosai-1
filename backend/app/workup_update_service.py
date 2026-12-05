"""The calm patient update built from a recorded negative workup outcome.

Plain words only: no risk score, no tier and no statement about a named disease. Nothing is
sent to the patient; the update is shown through the patient's existing invite link.
"""

from sqlalchemy.orm import Session

from app.models import Patient
from app.outcome_service import latest_outcome
from app.schemas import PortalWorkupUpdate

TESTS_DONE = {
    "crp": "A CRP blood test, which checks for signs of inflammation in the body",
    "hla": "An HLA-B27 blood test, which looks for a particular inherited marker",
    "mri": "An MRI scan of the joints at the base of your spine (the sacroiliac joints)",
    "esr": "An ESR blood test, which is another general check for inflammation in the body",
}
RULED_OUT = {
    "crp": "The CRP blood test did not show signs of inflammation.",
    "hla": "The HLA-B27 blood test did not find the marker it looks for.",
    "mri": "The MRI scan did not show inflammation in the joints at the base of your spine.",
    "esr": "The ESR blood test did not show signs of inflammation.",
}
SUMMARY = (
    "Your care team has reviewed the results of your tests. "
    "The tests did not find what they were looking for, and no further action is needed now."
)
IF_SYMPTOMS_CHANGE = (
    "If your symptoms change or you notice new ones, contact your care team "
    "and tell them what has changed."
)


def build_update(
    crp_result: str,
    hla_result: str,
    mri_result: str,
    recorded_at: str | None,
    esr_result: str | None = None,
) -> PortalWorkupUpdate:
    keys = ["crp", "hla", "mri"]
    values = [crp_result, hla_result, mri_result]
    if esr_result is not None:
        keys.append("esr")
        values.append(esr_result)
    results = dict(zip(keys, values, strict=True))
    return PortalWorkupUpdate(
        title="An update on your tests",
        summary=SUMMARY,
        tests_done=[TESTS_DONE[k] for k in keys],
        ruled_out=[RULED_OUT[k] for k in keys if results[k] == "negative"],
        if_symptoms_change=IF_SYMPTOMS_CHANGE,
        recorded_at=recorded_at,
    )


def patient_update(session: Session, patient: Patient) -> PortalWorkupUpdate | None:
    """The update for the patient's latest outcome, or None unless it is negative."""
    row = latest_outcome(session, patient)
    if row is None or row.outcome != "negative":
        return None
    return build_update(
        row.crp_result,
        row.hla_b27_result,
        row.si_joint_mri_result,
        row.recorded_at.isoformat(),
        row.esr_result,
    )
