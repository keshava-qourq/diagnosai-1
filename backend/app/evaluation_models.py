"""Fixed wording and versions every evaluation result carries (AC-127, NFR-022, NFR-023)."""

DATASET_VERSION = "synthetic-labelled-cohort-v1"
SYNTHETIC_LABEL = "Computed on synthetic data: no real patient information is involved."
CLINICAL_NOTE = "This evaluation demonstrates mechanical behaviour and not clinical accuracy."
PREVALENCE = 0.05
JOURNEYS = ("strong", "weak", "side_door")
DEFAULT_LOOK_ALIKES = ("fibromyalgia", "osteitis condensans ilii")

QUEUED = "queued"
RUNNING = "running"
COMPLETE = "complete"
FAILED = "failed"
