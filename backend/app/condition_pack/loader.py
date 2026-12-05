"""Read a pack file and validate it; a rejection names the offending field and line.

Two layouts are accepted. The full layout lists signals, counter-evidence and look-alikes
as rules with an id, a label and a code set, and gives the workup as `workup_text`. The
compact layout names a signal as a key (`signals: {name: {weight: 10}}`), names the other
rules with `name`, gives the workup as `workup: {text: ...}` and calls the middle tier
`moderate`.
"""

import hashlib
from pathlib import Path
from typing import Any

import yaml

from app.condition_pack.schema import OutcomeRule, Pack, PackError, Rule

Path_ = tuple[str | int, ...]
Lines = dict[Path_, int]

_SCALARS = {"int": int, "float": float, "bool": lambda v: v.lower() == "true"}

_TOP_REQUIRED = (
    "name",
    "version",
    "code_sets",
    "signals",
    "tiers",
    "counter_evidence",
    "look_alikes",
)
_TOP_OPTIONAL = (
    "workup_text",
    "workup",
    "combination",
    "criteria",
    "sufficiency",
    "outcome_rules",
)
COMPACT_SUFFICIENCY_MONTHS = 12
_SPARTAN_ITEMS = ("back_pain", "hla_b27", "raised_crp", "uveitis")


def _build(node: yaml.Node, path: Path_, lines: Lines) -> Any:
    """Python value of a YAML node, recording the line of every key and list item."""
    lines.setdefault(path, node.start_mark.line + 1)
    if isinstance(node, yaml.MappingNode):
        out: dict[str, Any] = {}
        for key_node, value_node in node.value:
            key = str(key_node.value)
            lines[(*path, key)] = key_node.start_mark.line + 1
            out[key] = _build(value_node, (*path, key), lines)
        return out
    if isinstance(node, yaml.SequenceNode):
        return [_build(item, (*path, i), lines) for i, item in enumerate(node.value)]
    kind = node.tag.rsplit(":", 1)[-1]
    if kind == "null":
        return None
    convert = _SCALARS.get(kind)
    return convert(node.value) if convert else node.value


def _fail(lines: Lines, path: Path_, problem: str) -> PackError:
    field = ".".join(str(p) for p in path) or "(pack)"
    return PackError(field, lines.get(path, 1), problem)


def _object(
    data: Any, path: Path_, lines: Lines, required: tuple[str, ...], optional: tuple[str, ...] = ()
) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise _fail(lines, path, "must be a mapping")
    for key in data:
        if key not in required and key not in optional:
            raise _fail(lines, (*path, key), "unknown field")
    for key in required:
        if key not in data:
            raise _fail(lines, path, f"missing required field '{key}'")
    return data


def _text(data: dict[str, Any], key: str, path: Path_, lines: Lines) -> str:
    value = data[key]
    if not isinstance(value, str) or not value.strip():
        raise _fail(lines, (*path, key), "must be a non-empty text")
    return value


def _number(data: dict[str, Any], key: str, path: Path_, lines: Lines) -> int:
    value = data[key]
    if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= 100:
        raise _fail(lines, (*path, key), "must be a whole number from 1 to 100")
    return value


def _list(data: dict[str, Any], key: str, path: Path_, lines: Lines) -> list[Any]:
    value = data[key]
    if not isinstance(value, list) or not value:
        raise _fail(lines, (*path, key), "must be a non-empty list")
    return value


def _known_set(obj: dict[str, Any], path: Path_, sets: dict[str, Any], lines: Lines) -> str:
    """The code set a compact rule names, or '' when it names none (it then matches nothing)."""
    if "code_set" not in obj:
        return ""
    code_set = _text(obj, "code_set", path, lines)
    if code_set not in sets:
        raise _fail(lines, (*path, "code_set"), f"unknown code set '{code_set}'")
    return code_set


def _rules(
    data: dict[str, Any], key: str, points_field: str | None, sets: dict[str, Any], lines: Lines
) -> tuple[Rule, ...]:
    rules = []
    for i, item in enumerate(_list(data, key, (), lines)):
        path: Path_ = (key, i)
        if isinstance(item, dict) and "name" in item:
            counter = key == "counter_evidence"
            extra = (
                "code_set",
                "label",
                "phrases",
                "tier_cap",
                "alternative",
                *(("evidence", "tier_adjustment") if counter else ()),
                *((points_field,) if points_field else ()),
            )
            named = _object(item, path, lines, ("name",), extra)
            if counter and "evidence" in named and "tier_adjustment" not in named:
                # A counter-evidence rule that can fire must state the adjustment it causes.
                raise _fail(lines, path, "missing required field 'tier_adjustment'")
            name = _text(named, "name", path, lines)
            points = 0
            if points_field and points_field in named:
                points = _number(named, points_field, path, lines)
            label = _text(named, "label", path, lines) if "label" in named else name
            named_extras = _rule_extras(named, path, lines)
            if "evidence" in named:
                phrase = _text(named, "evidence", path, lines).strip().lower()
                named_extras["phrases"] = (*named_extras.get("phrases", ()), phrase)
            if "tier_adjustment" in named:
                named_extras["tier_adjustment"] = _text(named, "tier_adjustment", path, lines)
            rules.append(
                Rule(name, label, _known_set(named, path, sets, lines), points, **named_extras)
            )
            continue
        is_signal = key == "signals"
        extra_required = (points_field,) if points_field else ()
        required = ("id", "label", *(("code_set",) if is_signal else ()), *extra_required)
        optional = () if is_signal else ("code_set", "phrases", "tier_cap", "alternative")
        obj = _object(item, path, lines, required, optional)
        if "code_set" not in obj and "phrases" not in obj:
            raise _fail(lines, path, "missing required field 'code_set'")
        code_set = ""
        if "code_set" in obj:
            code_set = _text(obj, "code_set", path, lines)
            if code_set not in sets:
                raise _fail(lines, (*path, "code_set"), f"unknown code set '{code_set}'")
        points = _number(obj, points_field, path, lines) if points_field else 0
        extras = _rule_extras(obj, path, lines)
        rules.append(
            Rule(
                _text(obj, "id", path, lines),
                _text(obj, "label", path, lines),
                code_set,
                points,
                **extras,
            )
        )
    return tuple(rules)


_TIER_NAMES = ("low", "medium", "moderate", "high")


def _rule_extras(obj: dict[str, Any], path: Path_, lines: Lines) -> dict[str, Any]:
    """The phrases, tier cap and alternative of a counter-evidence or look-alike rule."""
    out: dict[str, Any] = {}
    if "phrases" in obj:
        phrases = _list(obj, "phrases", path, lines)
        for i, phrase in enumerate(phrases):
            if not isinstance(phrase, str) or not phrase.strip():
                raise _fail(lines, (*path, "phrases", i), "must be a non-empty text")
        out["phrases"] = tuple(p.strip().lower() for p in phrases)
    if "tier_cap" in obj:
        cap = _text(obj, "tier_cap", path, lines).lower()
        if cap not in _TIER_NAMES:
            raise _fail(lines, (*path, "tier_cap"), "must be low, medium, moderate or high")
        out["tier_cap"] = cap
    if "alternative" in obj:
        out["alternative"] = _text(obj, "alternative", path, lines)
    return out


def _default_set(name: str, sets: dict[str, Any]) -> str:
    """The code set a compact signal uses when it names none: its own name, or `<set>_match`."""
    if name in sets:
        return name
    if name.endswith("_match") and name[: -len("_match")] in sets:
        return name[: -len("_match")]
    return ""


def _compact_signals(data: dict[str, Any], sets: dict[str, Any], lines: Lines) -> tuple[Rule, ...]:
    node = data["signals"]
    if not node:
        raise _fail(lines, ("signals",), "must name at least one signal")
    rules = []
    for name, spec in node.items():
        path: Path_ = ("signals", name)
        obj = _object(spec, path, lines, ("weight",), ("code_set", "label"))
        points = _number(obj, "weight", path, lines)
        code_set = _known_set(obj, path, sets, lines) or _default_set(name, sets)
        label = _text(obj, "label", path, lines) if "label" in obj else name
        phrase = "" if code_set else name.replace("_", " ").lower()
        rules.append(Rule(name, label, code_set, points, per_match=bool(code_set), phrase=phrase))
    return tuple(rules)


def _criteria(data: dict[str, Any], lines: Lines) -> dict[str, Any]:
    """The optional ASAS and SPARTAN configuration, as Pack keyword arguments."""
    if "criteria" not in data:
        return {}
    base: Path_ = ("criteria",)
    crit = _object(data["criteria"], base, lines, (), ("asas_entry", "spartan"))
    out: dict[str, Any] = {}
    if "asas_entry" in crit:
        path = (*base, "asas_entry")
        asas = _object(crit["asas_entry"], path, lines, ("min_months", "max_onset_age"))
        out["asas_min_months"] = _number(asas, "min_months", path, lines)
        out["asas_max_onset_age"] = _number(asas, "max_onset_age", path, lines)
    if "spartan" in crit:
        path = (*base, "spartan")
        sp = _object(crit["spartan"], path, lines, ("threshold", "points"))
        out["spartan_threshold"] = _number(sp, "threshold", path, lines)
        pts_path = (*path, "points")
        pts = _object(sp["points"], pts_path, lines, _SPARTAN_ITEMS)
        out["spartan_points"] = {k: _number(pts, k, pts_path, lines) for k in _SPARTAN_ITEMS}
    return out


def _outcome_rules(data: dict[str, Any], lines: Lines) -> tuple[OutcomeRule, ...]:
    if "outcome_rules" not in data:
        return ()
    rules = []
    for i, item in enumerate(_list(data, "outcome_rules", (), lines)):
        path: Path_ = ("outcome_rules", i)
        obj = _object(item, path, lines, ("id", "outcome", "from", "to"))
        outcome = _text(obj, "outcome", path, lines).strip().lower()
        if outcome not in ("positive", "negative", "equivocal"):
            raise _fail(lines, (*path, "outcome"), "must be positive, negative or equivocal")
        rules.append(
            OutcomeRule(
                _text(obj, "id", path, lines),
                outcome,
                _text(obj, "from", path, lines),
                _text(obj, "to", path, lines),
            )
        )
    return tuple(rules)


def parse_pack(text: str) -> Pack:
    """Validate the pack text and return it, or raise PackError naming field and line."""
    try:
        root = yaml.compose(text)
    except yaml.YAMLError as exc:
        mark = getattr(exc, "problem_mark", None)
        raise PackError("(pack)", mark.line + 1 if mark else 1, "not valid YAML") from exc
    if root is None:
        raise PackError("(pack)", 1, "the file is empty")
    lines: Lines = {}
    data = _object(_build(root, (), lines), (), lines, _TOP_REQUIRED, _TOP_OPTIONAL)
    if "workup_text" not in data and "workup" not in data:
        raise _fail(lines, (), "missing required field 'workup_text'")
    model_weight = 40
    if "combination" in data:
        combo = _object(data["combination"], ("combination",), lines, ("model_weight",))
        model_weight = _number(combo, "model_weight", ("combination",), lines)
    # A compact pack that names no sufficiency block judges history shorter than a year
    # insufficient; the full layout keeps its explicit setting (none means no threshold).
    sufficiency_months = COMPACT_SUFFICIENCY_MONTHS if isinstance(data["signals"], dict) else 0
    if "sufficiency" in data:
        suff = _object(data["sufficiency"], ("sufficiency",), lines, ("min_months",))
        sufficiency_months = _number(suff, "min_months", ("sufficiency",), lines)
    name = _text(data, "name", (), lines)
    version = _text(data, "version", (), lines)

    raw_sets = _object(data["code_sets"], ("code_sets",), lines, (), tuple(data["code_sets"] or {}))
    sets: dict[str, tuple[str, ...]] = {}
    for set_name, codes in raw_sets.items():
        path: Path_ = ("code_sets", set_name)
        if not isinstance(codes, list) or not codes:
            raise _fail(lines, path, "must be a non-empty list of codes")
        sets[set_name] = tuple(str(c) for c in codes)

    if isinstance(data["signals"], dict):
        signals = _compact_signals(data, sets, lines)
    else:
        signals = _rules(data, "signals", "weight", sets, lines)
    tiers = _object(data["tiers"], ("tiers",), lines, ("high",), ("medium", "moderate"))
    middle = "medium" if "medium" in tiers else "moderate" if "moderate" in tiers else None
    if middle is None:
        raise _fail(lines, ("tiers",), "missing required field 'medium'")
    high = _number(tiers, "high", ("tiers",), lines)
    medium = _number(tiers, middle, ("tiers",), lines)
    if medium > high:
        raise _fail(lines, ("tiers", middle), "must be lower than the high threshold")
    counter = _rules(data, "counter_evidence", "penalty", sets, lines)
    look_alikes = _rules(data, "look_alikes", None, sets, lines)
    if "workup_text" in data:
        workup = _list(data, "workup_text", (), lines)
        for i, line in enumerate(workup):
            if not isinstance(line, str) or not line.strip():
                raise _fail(lines, ("workup_text", i), "must be a non-empty text")
    else:
        block = _object(data["workup"], ("workup",), lines, ("text",))
        workup = [_text(block, "text", ("workup",), lines)]
    return Pack(
        name=name,
        version=version,
        checksum=hashlib.sha256(text.encode()).hexdigest(),
        code_sets=sets,
        signals=signals,
        high_threshold=high,
        medium_threshold=medium,
        counter_evidence=counter,
        look_alikes=look_alikes,
        workup_text=tuple(workup),
        model_weight=model_weight,
        medium_label=middle,
        sufficiency_months=sufficiency_months,
        outcome_rules=_outcome_rules(data, lines),
        **_criteria(data, lines),
    )


def load_pack_file(path: Path) -> Pack:
    """Read and validate the pack file; FileNotFoundError when it does not exist."""
    return parse_pack(path.read_text(encoding="utf-8"))
