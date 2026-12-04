"""Counter-evidence and look-alike rules, applied after the ASAS-style rules.

A rule of the condition pack fires on a code of its code set or on one of its phrases in the
text of the records. A counter-evidence rule subtracts its penalty from the score; a rule
(either kind) with a tier cap then keeps the tier from rising above it. Each fired rule
records the evidence that triggered it and, in words, the adjustment it caused.
"""

from app.condition_pack.schema import Pack, Rule

Triples = list[tuple[str, str, str | None]]


def rule_evidence(
    pack: Pack, rule: Rule, triples: Triples, texts: Triples
) -> list[dict[str, str | None]]:
    """The records, claim lines and texts that trigger the rule."""
    wanted = set(pack.code_sets.get(rule.code_set, ()))
    found: list[dict[str, str | None]] = [
        {"code": c, "source": s, "date": d} for c, s, d in triples if c in wanted
    ]
    for text, source, day in texts:
        lowered = text.lower()
        if any(p in lowered for p in rule.phrases):
            found.append({"code": None, "description": text, "source": source, "date": day})
    return found


def tier_rank(pack: Pack, tier: str) -> int:
    """0 for low, 1 for the middle tier (under either name), 2 for high."""
    return {"low": 0, "medium": 1, "moderate": 1, "high": 2}.get(tier.lower(), 2)


def tier_name(pack: Pack, rank: int) -> str:
    return ("low", pack.medium_label, "high")[rank]


def _adjustment(rule: Rule, tier_before: str, tier_after: str) -> str:
    if rule.tier_adjustment:
        return rule.tier_adjustment
    parts = []
    if rule.points:
        parts.append(f"subtracts {rule.points} points from the score")
    if rule.tier_cap:
        if tier_before != tier_after:
            parts.append(f"caps the tier at {rule.tier_cap}, lowering it from {tier_before}")
        else:
            parts.append(f"caps the tier at {rule.tier_cap}; the tier was already at or below it")
    return ("Rule " + " and ".join(parts)) if parts else "Rule flags the pattern; no adjustment"


def fired_rules(pack: Pack, triples: Triples, texts: Triples) -> tuple[list, list]:
    """(counter-evidence rules, look-alike rules) that fire, each with its evidence."""
    counter = [
        (r, ev) for r in pack.counter_evidence if (ev := rule_evidence(pack, r, triples, texts))
    ]
    look = [(r, ev) for r in pack.look_alikes if (ev := rule_evidence(pack, r, triples, texts))]
    return counter, look


def apply_caps(pack: Pack, tier: str, counter: list, look: list) -> tuple[str, list, list]:
    """The tier after every cap, and the counter-evidence and look-alike entries for the result."""
    final = tier_rank(pack, tier)
    for rule, _ in [*counter, *look]:
        if rule.tier_cap:
            final = min(final, tier_rank(pack, rule.tier_cap))
    final_name = tier_name(pack, final) if final < tier_rank(pack, tier) else tier

    def entry(rule: Rule, evidence: list) -> dict[str, object]:
        capped = bool(rule.tier_cap) and tier_rank(pack, tier) > tier_rank(pack, rule.tier_cap)
        after = tier_name(pack, tier_rank(pack, rule.tier_cap)) if capped else tier
        return {
            "id": rule.id,
            "name": rule.label,
            "points": rule.points,
            "tierCap": rule.tier_cap or None,
            "tierAdjustment": _adjustment(rule, tier, after),
            "evidence": evidence,
        }

    counter_out = [
        {**entry(r, ev), "statement": f"{r.label}: evidence against; a consideration only"}
        for r, ev in counter
    ]
    look_out = []
    for r, ev in look:
        alt = r.alternative or r.label
        look_out.append(
            {
                **entry(r, ev),
                "alternative": alt,
                "statement": f"Consider {alt}; this is a consideration, not a diagnosis.",
            }
        )
    return final_name, counter_out, look_out
