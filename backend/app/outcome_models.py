"""The outcome request as served: the three required results plus an optional ESR result."""

from typing import Self

from pydantic import model_validator

from app.schemas import OutcomeCreateRequest, OutcomeResult


def _result_from_text(text: str) -> OutcomeResult | None:
    """The one result a plain-language outcome states, or None when it states none or mixed."""
    words = text.lower()
    found = {
        name
        for name, hit in (
            ("positive", "positive" in words),
            ("negative", "negative" in words),
            ("equivocal", "equivocal" in words or "borderline" in words),
        )
        if hit
    }
    if len(found) != 1:
        return None
    return found.pop()  # type: ignore[return-value]


class OutcomeCreate(OutcomeCreateRequest):
    """The workup results; `esr_result` is optional and, when given, is named in the update.

    A clinician may also state the overall outcome in words (`outcome`, for example 'negative
    workup result'). That applies to all three results only when none of them is given; a
    request that gives some results but not all is still refused with the missing one named.
    """

    esr_result: OutcomeResult | None = None
    outcome: str | None = None

    @model_validator(mode="after")
    def _fill_results_from_outcome(self) -> Self:
        given = (self.hla_b27_result, self.crp_result, self.si_joint_mri_result)
        if self.outcome and all(value is None for value in given):
            result = _result_from_text(self.outcome)
            if result is not None:
                self.hla_b27_result = result
                self.crp_result = result
                self.si_joint_mri_result = result
        return self
