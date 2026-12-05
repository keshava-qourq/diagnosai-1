"""The health story as served: the merged list plus its expandable summary lines.

A summary line states a count, such as the number of back-pain visits across providers, and
carries the individual dated items it counts, each with its plain description and source tag,
so the patient can expand the line to see them.
"""

from app.api_model import ApiModel
from app.schemas import PortalHealthStory, PortalStoryItem


class PortalStorySummaryLine(ApiModel):
    """One summary line and the dated items behind its number."""

    id: str
    description: str
    items: list[PortalStoryItem]


class PortalStory(PortalHealthStory):
    """The story with `summary_lines`; the number in each line is the count of its items."""

    summary_lines: list[PortalStorySummaryLine] = []
