"""The post-workup cohort P-3101 to P-3110: patients flagged at a tier, awaiting a workup outcome.

Registering them in the synthetic cohort means they are created, with their records, the first
time a view asks for them (the worklist or an outcome), exactly like the rest of the cohort.
Everything here is synthetic.
"""

from datetime import date

from app.cohort_dataset import SEEDS, _profile, _Seed

_BORN = date(1985, 1, 1)

WORKUP_COHORT = (
    ("P-3101", "Elena Ward", "high"),
    ("P-3102", "Noah Fletcher", "moderate"),
    ("P-3103", "Iris Bennett", "high"),
    ("P-3104", "Ben Carter", "high"),
    ("P-3105", "Leo Marsh", "moderate"),
    ("P-3106", "Sara Klein", "moderate"),
    ("P-3107", "Omar Haddad", "moderate"),
    ("P-3108", "Tess Holloway", "low"),
    ("P-3109", "Victor Lund", "insufficient"),
    ("P-3110", "Hugo Martin", "high"),
)

for _ref, _name, _tier in WORKUP_COHORT:
    SEEDS.setdefault(_ref, _Seed(_name, _BORN, _profile(_tier)))
