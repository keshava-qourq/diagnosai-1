"""Optional wording pass over the template summary.

Only the history account and pattern descriptions may be reworded. Facts, dates, pattern
titles and questions stay as the template made them. Any failure, or a result that adds or
drops a number or uses tier wording, returns the template summary unchanged.
"""

import logging
import os
import re
from collections.abc import Callable

from app.schemas import VisitPrepSummary

log = logging.getLogger(__name__)

TIMEOUT_SECONDS = 10.0
MODEL = "claude-3-5-haiku-latest"
_TIER_WORDS = re.compile(r"\b(risk|tier|score|high|moderate|low|likely)\b", re.IGNORECASE)
_NUMBERS = re.compile(r"\d+")


def enabled() -> bool:
    flag = os.environ.get("VISIT_PREP_FLUENCY_ENABLED", "").strip().lower()
    return flag in {"1", "true", "yes", "on"} and bool(os.environ.get("ANTHROPIC_API_KEY"))


def call_claude(text: str) -> str:
    import anthropic

    client = anthropic.Anthropic(timeout=TIMEOUT_SECONDS)
    reply = client.messages.create(
        model=MODEL,
        max_tokens=600,
        system=(
            "Reword the text in plain, friendly language. Keep every fact, number and date. "
            "Add nothing: no diagnosis, risk, score or advice. Return only the reworded text."
        ),
        messages=[{"role": "user", "content": text}],
    )
    return "".join(b.text for b in reply.content if getattr(b, "type", "") == "text").strip()


def _acceptable(original: str, new: str) -> bool:
    if not new:
        return False
    if _NUMBERS.findall(original) != _NUMBERS.findall(new):
        return False
    return not (_TIER_WORDS.search(new) and not _TIER_WORDS.search(original))


def polish(
    summary: VisitPrepSummary, rewrite: Callable[[str], str] | None = None
) -> VisitPrepSummary:
    """The summary with reworded text when the pass is enabled and works; else unchanged."""
    if rewrite is None:
        if not enabled():
            log.info("Visit-prep fluency pass not used (switched off or no key); template text")
            return summary
        rewrite = call_claude
    try:
        account = rewrite(summary.history_account)
        descriptions = [rewrite(p.description) for p in summary.patterns]
        if not _acceptable(summary.history_account, account) or not all(
            _acceptable(p.description, d)
            for p, d in zip(summary.patterns, descriptions, strict=True)
        ):
            log.warning("Visit-prep fluency pass rejected; template text used")
            return summary
    except Exception as exc:
        timed_out = isinstance(exc, TimeoutError) or "timeout" in type(exc).__name__.lower()
        reason = "timed out" if timed_out else "failed"
        log.exception(
            "Visit-prep fluency pass: wording pass failed (%s: %s); template text used",
            reason,
            exc,
        )
        return summary
    patterns = [
        p.model_copy(update={"description": d})
        for p, d in zip(summary.patterns, descriptions, strict=True)
    ]
    return summary.model_copy(update={"history_account": account, "patterns": patterns})
