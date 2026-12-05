"""The case summary card as served: the page of the summary with the figures behind its tier.

It extends the page model with the score the tier rests on and with the code each evidence
item matched, so a reader can see which pack weight and which pack code produced it.
"""

from app.api_model import ApiModel
from app.schemas import CaseSummaryPageResponse, DecisionRead, SourceLink, TopEvidenceItem


class CardEvidenceItem(TopEvidenceItem):
    """A top evidence item with the code(s) of the pack code set it matched, when it has any."""

    code: str | None = None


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
    """The summary page with the final score and the rules score the tier was read from."""

    top_evidence: list[CardEvidenceItem] = []
    imaging_findings: list[ImagingFindingItem] = []
    score: int | None = None
    rules_score: int | None = None
    prior_decisions: list[DecisionRead] = []
