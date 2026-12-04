"""Read a pack file and validate it; a rejection names the offending field and line."""

import hashlib
from pathlib import Path
from typing import Any

import yaml

from app.condition_pack.schema import Pack, PackError, Rule

Path_ = tuple[str | int, ...]
Lines = dict[Path_, int]

_SCALARS = {"int": int, "float": float, "bool": lambda v: v.lower() == "true"}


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


def _rules(
    data: dict[str, Any], key: str, points_field: str | None, sets: dict[str, Any], lines: Lines
) -> tuple[Rule, ...]:
    rules = []
    for i, item in enumerate(_list(data, key, (), lines)):
        path: Path_ = (key, i)
        extra = (points_field,) if points_field else ()
        obj = _object(item, path, lines, ("id", "label", "code_set", *extra))
        code_set = _text(obj, "code_set", path, lines)
        if code_set not in sets:
            raise _fail(lines, (*path, "code_set"), f"unknown code set '{code_set}'")
        points = _number(obj, points_field, path, lines) if points_field else 0
        rules.append(
            Rule(_text(obj, "id", path, lines), _text(obj, "label", path, lines), code_set, points)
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
    data = _object(
        _build(root, (), lines),
        (),
        lines,
        (
            "name",
            "version",
            "code_sets",
            "signals",
            "tiers",
            "counter_evidence",
            "look_alikes",
            "workup_text",
        ),
        ("combination",),
    )
    model_weight = 40
    if "combination" in data:
        combo = _object(data["combination"], ("combination",), lines, ("model_weight",))
        model_weight = _number(combo, "model_weight", ("combination",), lines)
    name = _text(data, "name", (), lines)
    version = _text(data, "version", (), lines)

    raw_sets = _object(data["code_sets"], ("code_sets",), lines, (), tuple(data["code_sets"] or {}))
    sets: dict[str, tuple[str, ...]] = {}
    for set_name, codes in raw_sets.items():
        path: Path_ = ("code_sets", set_name)
        if not isinstance(codes, list) or not codes:
            raise _fail(lines, path, "must be a non-empty list of codes")
        sets[set_name] = tuple(str(c) for c in codes)

    signals = _rules(data, "signals", "weight", sets, lines)
    tiers = _object(data["tiers"], ("tiers",), lines, ("high", "medium"))
    high = _number(tiers, "high", ("tiers",), lines)
    medium = _number(tiers, "medium", ("tiers",), lines)
    if medium >= high:
        raise _fail(lines, ("tiers", "medium"), "must be lower than the high threshold")
    counter = _rules(data, "counter_evidence", "penalty", sets, lines)
    look_alikes = _rules(data, "look_alikes", None, sets, lines)
    workup = _list(data, "workup_text", (), lines)
    for i, line in enumerate(workup):
        if not isinstance(line, str) or not line.strip():
            raise _fail(lines, ("workup_text", i), "must be a non-empty text")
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
    )


def load_pack_file(path: Path) -> Pack:
    """Read and validate the pack file; FileNotFoundError when it does not exist."""
    return parse_pack(path.read_text(encoding="utf-8"))
