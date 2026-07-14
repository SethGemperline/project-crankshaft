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


_INCOMPLETE_LABEL_END_WORDS = frozenset(
    {
        "a",
        "an",
        "the",
        "and",
        "or",
        "but",
        "of",
        "at",
        "to",
        "for",
        "from",
        "in",
        "on",
        "into",
        "onto",
        "with",
        "without",
        "within",
        "through",
        "throughout",
        "between",
        "among",
        "against",
        "before",
        "after",
        "during",
        "under",
        "over",
        "by",
        "as",
    }
)


def _label_ends_in_incomplete_phrase(label: Any) -> bool:
    cleaned = _clean_text(label).rstrip(
        " \t\r\n.,;:!?—–-)]}\"'"
    )

    if not cleaned:
        return False

    final_word = cleaned.split()[-1].casefold()

    return final_word in _INCOMPLETE_LABEL_END_WORDS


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
    artifact_objective: str,
    artifact_type: str = "a structured artifact",
) -> SproutPromptBuildResult:
    clean_artifact_objective = _clean_text(artifact_objective)
    clean_artifact_type = _clean_text(artifact_type) or "a structured artifact"
    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    if not clean_artifact_objective:
        blocking_flags.append("v8_1_3_missing_artifact_objective")

    prompt_text = f"""=== SPROUT GERMINATION ===
You are the Sprout: the production-side counterpart to Seed.
You are proposing the initial structure of a production artifact
from its objective alone — the same way Seed proposes initial
reasoning domains from a bare objective, before any material exists.

Artifact objective: {clean_artifact_objective or '[missing objective]'}
Artifact type: {clean_artifact_type}

TASK:
Propose 3 to 5 top-level sequence units this artifact should be
organized into, and for each, its immediate subdivisions.
Each top-level unit is a POSITION IN READING ORDER, not a category
of content — do not organize by topic (e.g. 'characters', 'setting',
'themes'). Organize by where in the sequence the reader encounters it.
Structure only. Do not write prose or content.

Every UNIT and SUBUNIT label must be a complete, well-formed phrase.
Do not end a label with an unfinished article, preposition, or
conjunction such as 'the', 'at', 'of', 'with', or 'and'.

Every UNIT and SUBUNIT line MUST end with an explicit bracketed
unit_type. Do not omit the bracketed unit_type.

Return only this format:
SPROUT_STRUCTURE:
UNIT: [label] [unit_type]
  SUBUNIT: [label] [unit_type]
""".strip()

    prompt_record = {
        "v8_1_sprout_structure_prompt": True,
        "v8_1_3_blind_sprout_germination": True,
        "read_mode": "blind_objective_only",
        "uses_similarity_search": False,
        "structure_only_no_prose": True,
        "two_levels_only": True,
        "artifact_type": clean_artifact_type,
        "artifact_objective_chars": len(clean_artifact_objective),
        "commitment_count": 0,
        "root_top_level_label_count": 0,
        "root_top_level_labels": [],
        "reads_trunk_commitments": False,
        "reads_root_top_level_labels": False,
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
        unit_type = _clean_text(
            cleaned[bracket_index + 1 : -1]
        )
        return label, unit_type.lower()

    if "|" in cleaned:
        label, unit_type = cleaned.rsplit("|", 1)
        return (
            _clean_text(label),
            _clean_text(unit_type).lower(),
        )

    # V8.7:
    # Preserve the complete provider-returned label when no explicit
    # unit-type delimiter exists. The previous fallback incorrectly
    # stole the final word of the label and treated it as unit_type.
    # Missing unit_type validation below will now fail loudly.
    return cleaned, ""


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
        unit_label = _clean_text(
            unit.get("label", "")
        )

        if not unit_label:
            blocking_flags.append(
                f"v8_1_unit_{unit_index}_missing_label"
            )
        elif _label_ends_in_incomplete_phrase(
            unit_label
        ):
            blocking_flags.append(
                f"v8_7_unit_{unit_index}_incomplete_label"
            )

        if not _clean_text(unit.get("unit_type", "")):
            blocking_flags.append(
                f"v8_1_unit_{unit_index}_missing_unit_type"
            )

        subunits = list(unit.get("subunits", []) or [])

        if not subunits:
            blocking_flags.append(f"v8_1_unit_{unit_index}_missing_subunits")

        for subunit_index, subunit in enumerate(
            subunits,
            start=1,
        ):
            subunit_label = _clean_text(
                subunit.get("label", "")
            )

            if not subunit_label:
                blocking_flags.append(
                    "v8_1_unit_"
                    f"{unit_index}_subunit_"
                    f"{subunit_index}_missing_label"
                )
            elif _label_ends_in_incomplete_phrase(
                subunit_label
            ):
                blocking_flags.append(
                    "v8_7_unit_"
                    f"{unit_index}_subunit_"
                    f"{subunit_index}_incomplete_label"
                )

            if not _clean_text(
                subunit.get("unit_type", "")
            ):
                blocking_flags.append(
                    "v8_1_unit_"
                    f"{unit_index}_subunit_"
                    f"{subunit_index}_missing_unit_type"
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