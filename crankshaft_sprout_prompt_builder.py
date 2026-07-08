from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from crankshaft_canopy_tree import CanopyTree


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _field(value: Any, field_name: str, default: Any = "") -> Any:
    if isinstance(value, dict):
        return value.get(field_name, default)

    return getattr(value, field_name, default)


@dataclass(frozen=True)
class SproutPromptBuildResult:
    prompt_text: str
    prompt_record: dict[str, Any]
    blocking_flags: list[str] = field(default_factory=list)
    warning_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class SproutStructureParseResult:
    succeeded: bool
    blocking_flags: list[str]
    warning_flags: list[str]
    units: list[dict[str, Any]]
    raw_text: str
    canopy_tree: Optional[CanopyTree] = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "succeeded": self.succeeded,
            "blocking_flags": list(self.blocking_flags),
            "warning_flags": list(self.warning_flags),
            "units": list(self.units),
            "raw_text": self.raw_text,
            "canopy_tree": (
                self.canopy_tree.to_dict()
                if self.canopy_tree is not None
                else None
            ),
            "v8_1_sprout_structure_parse": True,
        }


def _commitment_sort_key(commitment: Any) -> tuple[int, str, str]:
    try:
        cycle = int(_field(commitment, "cycle", 0) or 0)
    except (TypeError, ValueError):
        cycle = 0

    return (
        cycle,
        _clean_text(_field(commitment, "node_key", "")),
        _clean_text(_field(commitment, "commitment_id", "")),
    )


def _format_commitment(commitment: Any, index: int) -> str:
    text = _clean_text(_field(commitment, "text", ""))
    commitment_id = _clean_text(_field(commitment, "commitment_id", ""))
    node_key = _clean_text(_field(commitment, "node_key", ""))
    depth = _field(commitment, "depth", "")
    cycle = _field(commitment, "cycle", "")
    type_tag = _clean_text(_field(commitment, "type_tag", "")) or "reasoning"
    superseded_by = _clean_text(_field(commitment, "superseded_by", ""))

    header = (
        f"[KEYED_TRUNK_COMMITMENT {index}]\n"
        f"commitment_id: {commitment_id}\n"
        f"node_key: {node_key}\n"
        f"depth: {depth}\n"
        f"cycle: {cycle}\n"
        f"type_tag: {type_tag}\n"
        f"superseded_by: {superseded_by or 'NONE'}\n"
        "text:\n"
    )

    return f"{header}{text}".rstrip()


def build_sprout_structure_prompt(
    *,
    trunk_commitments: list[Any],
    root_top_level_labels: Optional[list[str]] = None,
    artifact_type: str = "structured artifact",
) -> SproutPromptBuildResult:
    commitments = sorted(list(trunk_commitments or []), key=_commitment_sort_key)
    labels = [
        _clean_text(label)
        for label in list(root_top_level_labels or [])
        if _clean_text(label)
    ]
    clean_artifact_type = _clean_text(artifact_type) or "structured artifact"
    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    if not commitments:
        blocking_flags.append("v8_1_empty_trunk_commitments")

    trunk_text = "\n\n---\n\n".join(
        _format_commitment(commitment, index)
        for index, commitment in enumerate(commitments, start=1)
    )
    root_domain_context_text = (
        ", ".join(labels)
        if labels
        else "no supplied root domain labels"
    )

    prompt_text = f"""=== SPROUT STRUCTURE PROPOSAL ===
You are the Sprout: the production-side counterpart to Seed.
You are organizing a finished body of reasoning into the structure of a production artifact.

Artifact type: {clean_artifact_type}

BOUNDARY:
- Structure only.
- Do not write prose.
- Do not draft scenes, chapters, paragraphs, or content.
- Return labels and unit_type values only.
- Build the artifact's order.

The reasoning material came from these root-side domains, listed once for context only:
{root_domain_context_text}

Do not use those domains as the artifact's top-level structure.

You are not sorting this material into categories. You are sequencing it into a reading order.

A CATEGORY describes what kind of content something is — it exists throughout the whole artifact and does not belong to one section. Character, setting, plot, and theme are categories.

A SEQUENCE UNIT describes a position the reader encounters in order. A well-formed sequence unit draws from MULTIPLE categories at once — it needs some setting, some character movement, and some plot progression together, because that is what a reader actually experiences at that point.

BEFORE YOU PROPOSE A TOP-LEVEL UNIT, CHECK: does this map cleanly onto a single one of the categories above? If yes, it is not a sequence unit yet — it is a category wearing a new label. Rework it so it represents a reading position that draws on several categories together.

FULL KEYED TRUNK CONTENT:
{trunk_text}

TASK:
Propose the artifact's top-level sequence and, for each top-level unit, its immediate subdivisions.
Base this on what the ARTIFACT needs to present coherently in order, informed by the trunk.
Each top-level UNIT should represent a reading-order position, not a category bucket.
Use exactly two levels: UNIT and SUBUNIT.
The unit_type field remains free text. Choose whatever unit_type fits the artifact.

Return only this format:
SPROUT_STRUCTURE:
UNIT: [top-level label] [unit_type]
  SUBUNIT: [label] [unit_type]
  SUBUNIT: [label] [unit_type]
UNIT: [top-level label] [unit_type]
  SUBUNIT: [label] [unit_type]
""".strip()

    prompt_record = {
        "v8_1_sprout_structure_prompt": True,
        "read_mode": "keyed_full_trunk_read",
        "uses_similarity_search": False,
        "structure_only_no_prose": True,
        "two_levels_only": True,
        "artifact_type": clean_artifact_type,
        "commitment_count": len(commitments),
        "root_top_level_label_count": len(labels),
        "root_top_level_labels": labels,
        "prompt_text_chars": len(prompt_text),
    }

    return SproutPromptBuildResult(
        prompt_text=prompt_text,
        prompt_record=prompt_record,
        blocking_flags=blocking_flags,
        warning_flags=warning_flags,
    )


def _parse_label_and_unit_type(payload: str) -> tuple[str, str]:
    cleaned = _clean_text(payload)

    if not cleaned:
        return "", ""

    if cleaned.endswith("]") and "[" in cleaned:
        bracket_index = cleaned.rfind("[")
        label = _clean_text(cleaned[:bracket_index])
        unit_type = _clean_text(cleaned[bracket_index + 1 : -1])
        return label, unit_type.lower()

    if "|" in cleaned:
        label, unit_type = cleaned.rsplit("|", 1)
        return _clean_text(label), _clean_text(unit_type).lower()

    parts = cleaned.rsplit(" ", 1)

    if len(parts) != 2:
        return cleaned, ""

    return _clean_text(parts[0]), _clean_text(parts[1]).lower()


def parse_sprout_structure_response(response_text: str) -> SproutStructureParseResult:
    raw_text = str(response_text or "")
    in_section = False
    units: list[dict[str, Any]] = []
    current_unit: Optional[dict[str, Any]] = None
    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    for raw_line in raw_text.splitlines():
        stripped = raw_line.strip()

        if not stripped:
            continue

        upper = stripped.upper()

        if upper.startswith("SPROUT_STRUCTURE:"):
            in_section = True
            remainder = stripped.split(":", 1)[1].strip()

            if remainder.upper().startswith("UNIT:"):
                stripped = remainder
                upper = stripped.upper()
            else:
                continue

        if not in_section:
            continue

        if upper.startswith("UNIT:"):
            if current_unit is not None:
                units.append(current_unit)

            label, unit_type = _parse_label_and_unit_type(stripped.split(":", 1)[1])
            current_unit = {
                "label": label,
                "unit_type": unit_type,
                "subunits": [],
            }
            continue

        if upper.startswith("SUBUNIT:"):
            if current_unit is None:
                blocking_flags.append("v8_1_subunit_before_unit")
                continue

            label, unit_type = _parse_label_and_unit_type(stripped.split(":", 1)[1])
            current_unit["subunits"].append(
                {
                    "label": label,
                    "unit_type": unit_type,
                }
            )
            continue

    if current_unit is not None:
        units.append(current_unit)

    if not units:
        blocking_flags.append("v8_1_missing_sprout_structure_units")

    for unit_index, unit in enumerate(units, start=1):
        if not _clean_text(unit.get("label", "")):
            blocking_flags.append(f"v8_1_unit_{unit_index}_missing_label")

        if not _clean_text(unit.get("unit_type", "")):
            blocking_flags.append(f"v8_1_unit_{unit_index}_missing_unit_type")

        subunits = list(unit.get("subunits", []) or [])

        if not subunits:
            blocking_flags.append(f"v8_1_unit_{unit_index}_missing_subunits")

        for subunit_index, subunit in enumerate(subunits, start=1):
            if not _clean_text(subunit.get("label", "")):
                blocking_flags.append(
                    f"v8_1_unit_{unit_index}_subunit_{subunit_index}_missing_label"
                )

            if not _clean_text(subunit.get("unit_type", "")):
                blocking_flags.append(
                    f"v8_1_unit_{unit_index}_subunit_{subunit_index}_missing_unit_type"
                )

    if blocking_flags:
        return SproutStructureParseResult(
            succeeded=False,
            blocking_flags=blocking_flags,
            warning_flags=warning_flags,
            units=[],
            raw_text=raw_text,
            canopy_tree=None,
        )

    canopy_tree = CanopyTree(tree_id="v8_1_sprout_canopy_tree")

    for unit_index, unit in enumerate(units, start=1):
        unit_node = canopy_tree.add_node(
            label=unit["label"],
            unit_type=unit["unit_type"],
            sequence_index=unit_index,
        )

        for subunit_index, subunit in enumerate(unit["subunits"], start=1):
            canopy_tree.add_node(
                label=subunit["label"],
                unit_type=subunit["unit_type"],
                parent_id=unit_node.node_id,
                sequence_index=subunit_index,
            )

    return SproutStructureParseResult(
        succeeded=True,
        blocking_flags=[],
        warning_flags=warning_flags,
        units=units,
        raw_text=raw_text,
        canopy_tree=canopy_tree,
    )