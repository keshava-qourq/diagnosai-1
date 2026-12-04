"""The case summary card as served: the page of the summary with the figures behind its tier.

It extends the page model with the score the tier rests on and with the code each evidence
item matched, so a reader can see which pack weight and which pack code produced it.
"""

from app.schemas import CaseSummaryPageResponse, TopEvidenceItem


class CardEvidenceItem(TopEvidenceItem):
    """A top evidence item with the code(s) of the pack code set it matched, when it has any."""

    code: str | None = None


class CaseSummaryCard(CaseSummaryPageResponse):
    """The summary page with the final score and the rules score the tier was read from."""

    top_evidence: list[CardEvidenceItem] = []
    score: int | None = None
    rules_score: int | None = None
