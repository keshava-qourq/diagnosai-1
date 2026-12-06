"""The case summary card as served: the page of the summary with the figures behind its tier.

It extends the page model with the score the tier rests on and with the code each evidence
item matched, so a reader can see which pack weight and which pack code produced it.
"""

from typing import Any

from pydantic import SerializerFunctionWrapHandler, model_serializer

from app.api_model import ApiModel
from app.schemas import (
    CaseSummaryPageResponse,
    CounterEvidenceRule,
    DecisionRead,
    EvidenceAgainstItem,
    NamedAlternative,
    OutcomeRead,
    SourceLink,
    TopEvidenceItem,
    WorkupItem,
)

DOMAIN_ASSUMPTION = (
    "Assumption to confirm: the discovery intake tagged this project 'Energy & Utilities', but "
    "the product is digital health. No energy-sector rule (NERC CIP, IEC 62443, meter data "
    "handling) has been applied. Please confirm or correct."
)


class CardEvidenceItem(TopEvidenceItem):
    """A top evidence item with the code(s) of the pack code set it matched, when it has any."""

    code: str | None = None


class CardWorkupItem(WorkupItem):
    """A workup item that names a done date and result only when the test is already done."""

    @model_serializer(mode="wrap")
    def _without_empty_done_fields(self, handler: SerializerFunctionWrapHandler) -> Any:
        data = handler(self)
        for key in ("doneDate", "doneResult", "done_date", "done_result"):
            if key in data and data[key] is None:
                del data[key]
        return data


class ConfiguredAlternative(NamedAlternative):
    """A named alternative with the condition pack whose look-alike rule configures it."""

    pack_name: str | None = None


class EvidenceAgainstSection(ApiModel):
    """The evidence against section: what weighs against the consideration, never hidden.

    `statement` says how many items weigh against it or, when the engine found none, states
    explicitly that no counter-evidence was found. `items` are the dated, sourced items and
    `counter_evidence` the pack rules that fired, each with its adjustment.
    """

    statement: str
    items: list[EvidenceAgainstItem] = []
    counter_evidence: list[CounterEvidenceRule] = []


class ImagingFindingItem(ApiModel):
    """A configured phrase found in a radiology report: its verbatim sentence, date, modality."""

    sentence: str
    date: str | None = None
    modality: str
    phrase: str
    source_type: str
    source_ref_id: str
    source_links: list[SourceLink] = []


class CaseSummaryCard(CaseSummaryPageResponse):
    """The summary page with the final score and the rules score the tier was read from.

    `asas` holds the ASAS entry criterion and each flag; `suggested_workup` the workup items,
    each with its one-line reason.
    """

    top_evidence: list[CardEvidenceItem] = []
    evidence_against: EvidenceAgainstSection | None = None  # type: ignore[assignment]
    alternatives: list[ConfiguredAlternative] = []  # type: ignore[assignment]
    asas: dict[str, object] | None = None
    suggested_workup: list[CardWorkupItem] = []
    workup_items: list[CardWorkupItem] = []  # type: ignore[assignment]
    imaging_findings: list[ImagingFindingItem] = []
    score: int | None = None
    rules_score: int | None = None
    prior_decisions: list[DecisionRead] = []
    workup_outcome: OutcomeRead | None = None
    tier_reason: str | None = None
    previous_tier: str | None = None
    tier_history: list[str] = []
