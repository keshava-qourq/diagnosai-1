"""The care-seeking pattern: repeated visits across provider types, and repeat imaging."""

from app.schemas import DetectedSignal
from app.signals.base import Evidence, Item, make_signal

MIN_VISITS = 3
MIN_PROVIDER_TYPES = 2
PROVIDER_TYPES = (
    ("pcp", ("primary care", "pcp", "family medicine", "general practi")),
    ("physiotherapy", ("physio", "physical therapy")),
    ("chiropractic", ("chiropract",)),
    ("orthopaedics", ("orthop",)),
    ("pain", ("pain",)),
    ("emergency", ("emergency", "urgent")),
)
VISIT_TYPES = ("Encounter",)
IMAGING_TYPES = ("ImagingStudy", "DiagnosticReport")


def provider_type(item: Item) -> str | None:
    text = " ".join(
        [item.description, item.provider or "", str(item.raw.get("placeOfService") or "")]
    ).lower()
    for name, hints in PROVIDER_TYPES:
        if any(h in text for h in hints):
            return name
    return None


def detect_care_seeking(evidence: Evidence) -> list[DetectedSignal]:
    visits = [
        i
        for i in [*evidence.records, *evidence.claims]
        if (i.kind in VISIT_TYPES or i.source_type == "claim") and i.date
    ]
    typed = {t for i in visits if (t := provider_type(i))}
    if len(visits) < MIN_VISITS or len(typed) < MIN_PROVIDER_TYPES:
        return []
    imaging = [
        r
        for r in evidence.records
        if r.kind in IMAGING_TYPES
        and any(
            w in r.description.lower() for w in ("x-ray", "mri", "imaging", "radiograph", "ct ")
        )
    ]
    items = [*visits, *imaging]
    dates = [i.date for i in items if i.date]
    start, end = min(dates), max(dates)
    name = (
        "Care-seeking pattern with repeat imaging" if len(imaging) >= 2 else "Care-seeking pattern"
    )
    return [
        make_signal(
            "care-seeking-pattern",
            name,
            "utilisation",
            items,
            visit_count=len(visits),
            provider_type_count=len(typed),
            period_start=start.isoformat(),
            period_end=end.isoformat(),
        )
    ]
