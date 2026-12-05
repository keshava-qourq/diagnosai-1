"""The shape of a loaded condition pack."""

from dataclasses import dataclass, field


class PackError(Exception):
    """The pack was rejected; the message names the offending field and its line."""

    def __init__(self, field: str, line: int, problem: str) -> None:
        self.field = field
        self.line = line
        self.problem = problem
        super().__init__(f"{field} (line {line}): {problem}")


@dataclass(frozen=True)
class Rule:
    """A signal, counter-evidence rule or look-alike rule tied to a code set.

    `points` is the weight of a signal or the penalty of counter-evidence, 0 for a look-alike.
    """

    id: str
    label: str
    code_set: str
    points: int = 0
    # True when every distinct matching code earns the points, not just the first.
    per_match: bool = False
    # For a signal tied to no code set: the phrase looked for in the text of the records.
    phrase: str = ""
    # Counter-evidence and look-alikes: phrases looked for in the text of the records,
    # the highest tier the rule still allows ("" for none) and the alternative it names.
    phrases: tuple[str, ...] = ()
    tier_cap: str = ""
    alternative: str = ""
    # The adjustment a counter-evidence rule states in words, when the pack gives one.
    tier_adjustment: str = ""


@dataclass(frozen=True)
class OutcomeRule:
    """Moves a patient at `from_tier` to `to_tier` when a workup outcome is `outcome`."""

    id: str
    outcome: str
    from_tier: str
    to_tier: str


@dataclass(frozen=True)
class Pack:
    name: str
    version: str
    checksum: str
    code_sets: dict[str, tuple[str, ...]]
    signals: tuple[Rule, ...]
    high_threshold: int
    medium_threshold: int
    counter_evidence: tuple[Rule, ...]
    look_alikes: tuple[Rule, ...]
    workup_text: tuple[str, ...]
    # Share, in percent, the imported model score takes in the combined score.
    model_weight: int = 40
    # What the pack calls the tier between low and high ("medium" or "moderate").
    medium_label: str = "medium"
    # Months of reachable history below which the patient is "Insufficient history" (0: never).
    sufficiency_months: int = 0
    # ASAS entry criterion: back pain of at least this many months, starting before this age.
    asas_min_months: int = 3
    asas_max_onset_age: int = 45
    # SPARTAN: points each item gives when present, and the total that triggers a referral.
    spartan_threshold: int = 6
    spartan_points: dict[str, int] = field(
        default_factory=lambda: {"back_pain": 3, "hla_b27": 2, "raised_crp": 1, "uveitis": 2}
    )
    # Tier changes a recorded workup outcome causes; an outcome with no rule changes no tier.
    outcome_rules: tuple[OutcomeRule, ...] = ()
