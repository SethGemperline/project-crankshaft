from __future__ import annotations

import re
import uuid
from dataclasses import asdict, dataclass, field
from typing import Any, Callable, Optional

from crankshaft_trunk_store import Commitment


REASONING_ANCHOR_SENTINEL_KEY = "__crankshaft_reasoning_anchor__"
REASONING_ANCHOR_TYPE_TAG = "reasoning_anchor"

REASONING_ANCHOR_MIN_OPERATIONAL_STEPS = 2
REASONING_ANCHOR_MAX_OPERATIONAL_STEPS = 12
REASONING_ANCHOR_MAX_IDENTITY_ELEMENTS = 8
REASONING_ANCHOR_ITEM_MAX_CHARS = 500

_OPERATIONAL_HEADERS = {
    "OPERATIONAL SHAPE",
    "OPERATIONAL SEQUENCE",
    "DELIVERABLE SHAPE",
    "PRODUCTION SEQUENCE",
}
_IDENTITY_HEADERS = {
    "IDENTITY ELEMENTS",
    "IDENTITY DECISIONS",
    "STABLE IDENTITY ELEMENTS",
    "DECIDED IDENTITY ELEMENTS",
}
_IDENTITY_NONE_VALUES = {
    "NONE",
    "NO OPEN IDENTITY ELEMENTS",
    "NO IDENTITY ELEMENTS",
    "NOT APPLICABLE",
    "N/A",
}


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


@dataclass(frozen=True)
class ReasoningAnchorPromptBuildResult:
    prompt_text: str
    prompt_record: dict[str, Any]
    blocking_flags: list[str] = field(default_factory=list)
    warning_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ReasoningAnchorParseResult:
    succeeded: bool
    operational_steps: list[str]
    identity_elements: list[str]
    identity_none_declared: bool
    anchor_text: str
    raw_text: str
    blocking_flags: list[str] = field(default_factory=list)
    warning_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ReasoningAnchorCommitResult:
    succeeded: bool
    commitment_id: str = ""
    operational_step_count: int = 0
    identity_element_count: int = 0
    identity_none_declared: bool = False
    anchor_text: str = ""
    superseded_commitment_ids: list[str] = field(default_factory=list)
    active_retrievable_after_write: bool = False
    commitment: Optional[Commitment] = None
    blocking_flags: list[str] = field(default_factory=list)
    warning_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["commitment"] = (
            asdict(self.commitment)
            if self.commitment is not None
            else None
        )
        return payload


def build_reasoning_anchor_extraction_prompt(
    *,
    artifact_objective: str,
) -> ReasoningAnchorPromptBuildResult:
    objective_text = _clean_text(artifact_objective)
    blocking_flags: list[str] = []

    if not objective_text:
        blocking_flags.append(
            "v8_8_missing_artifact_objective"
        )

    prompt_text = f"""=== REASONING ANCHOR EXTRACTION ===
The objective is: {objective_text or '[missing objective]'}

TASK, part one: What operational sequence does actually
PRODUCING this kind of deliverable require? Not what is
interesting to explore about the topic — what concrete
sequence of events, decisions, or steps does the deliverable
itself need to contain in order to exist as intended? State
this as a short, ordered list.

TASK, part two: Does the objective leave open any identity
element — such as a character's name or another specific
detail — that reasoning will need repeatedly and MUST NOT
invent differently in different places? If so, DECIDE it now,
once, plainly. If the objective already specifies it, restate
it exactly. If no identity element needs a tree-wide decision,
return NONE in the identity section.

Do not return thematic categories, areas of interest, topics to
explore, symbolism, lessons, or abstract interpretations in the
operational section. Describe the concrete shape the finished
deliverable must move through.

Return exactly these two bounded sections:

OPERATIONAL SHAPE:
1. [first concrete event, decision, or production step]
2. [next concrete event, decision, or production step]

IDENTITY ELEMENTS:
- [one stable identity decision]
- [another stable identity decision]

Use "- NONE" when no identity decision is needed.
Return only the two sections.
=== END REASONING ANCHOR EXTRACTION ===""".strip()

    return ReasoningAnchorPromptBuildResult(
        prompt_text=prompt_text,
        prompt_record={
            "v8_8_reasoning_anchor_extraction_prompt": True,
            "artifact_objective": objective_text,
            "read_mode": "blind_objective_only",
            "reads_trunk_commitments": False,
            "uses_similarity_search": False,
            "requires_operational_shape": True,
            "requires_identity_section": True,
            "operational_step_minimum": (
                REASONING_ANCHOR_MIN_OPERATIONAL_STEPS
            ),
            "operational_step_maximum": (
                REASONING_ANCHOR_MAX_OPERATIONAL_STEPS
            ),
            "identity_element_maximum": (
                REASONING_ANCHOR_MAX_IDENTITY_ELEMENTS
            ),
            "prompt_text_chars": len(prompt_text),
        },
        blocking_flags=blocking_flags,
        warning_flags=[],
    )


def _normalized_header(line: str) -> str:
    cleaned = (
        _clean_text(line)
        .strip("`*_# ")
        .rstrip(":")
        .strip()
    )

    return " ".join(cleaned.upper().split())


def _strip_list_prefix(line: str) -> str:
    return re.sub(
        r"^(?:[-*•]\s+|\d{1,2}[.)]\s+|"
        r"(?:STEP|IDENTITY)\s*\d{0,2}\s*:\s*)",
        "",
        _clean_text(line),
        flags=re.IGNORECASE,
    ).strip().strip("`").strip()


def _append_unique_item(
    *,
    item: str,
    items: list[str],
    seen_items: set[str],
    duplicate_warning_flag: str,
    warning_flags: list[str],
    blocking_flags: list[str],
) -> None:
    cleaned = _clean_text(item)

    if not cleaned:
        return

    normalized = " ".join(
        cleaned.casefold().split()
    )

    if normalized in seen_items:
        warning_flags.append(
            duplicate_warning_flag
        )
        return

    if len(cleaned) > REASONING_ANCHOR_ITEM_MAX_CHARS:
        blocking_flags.append(
            "v8_8_reasoning_anchor_item_exceeds_max_chars"
        )
        return

    seen_items.add(normalized)
    items.append(cleaned)


def parse_reasoning_anchor_response(
    response_text: str,
) -> ReasoningAnchorParseResult:
    raw_text = str(response_text or "")

    if not raw_text.strip():
        return ReasoningAnchorParseResult(
            succeeded=False,
            operational_steps=[],
            identity_elements=[],
            identity_none_declared=False,
            anchor_text="",
            raw_text=raw_text,
            blocking_flags=[
                "v8_8_empty_reasoning_anchor_response"
            ],
            warning_flags=[],
        )

    operational_steps: list[str] = []
    identity_elements: list[str] = []
    seen_operational_steps: set[str] = set()
    seen_identity_elements: set[str] = set()
    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    current_section = ""
    operational_header_seen = False
    identity_header_seen = False
    identity_none_declared = False

    for raw_line in raw_text.splitlines():
        line = _clean_text(raw_line)

        if not line or line.startswith("```"):
            continue

        header = _normalized_header(line)

        if header in _OPERATIONAL_HEADERS:
            current_section = "operational"
            operational_header_seen = True
            continue

        if header in _IDENTITY_HEADERS:
            current_section = "identity"
            identity_header_seen = True
            continue

        if header in {
            "REASONING ANCHOR",
            "REASONING ANCHOR EXTRACTION",
        }:
            continue

        item = _strip_list_prefix(line)

        if not item:
            continue

        if current_section == "operational":
            _append_unique_item(
                item=item,
                items=operational_steps,
                seen_items=seen_operational_steps,
                duplicate_warning_flag=(
                    "v8_8_duplicate_operational_step_removed"
                ),
                warning_flags=warning_flags,
                blocking_flags=blocking_flags,
            )
            continue

        if current_section == "identity":
            normalized_identity = " ".join(
                item.upper().split()
            )

            if (
                normalized_identity
                in _IDENTITY_NONE_VALUES
            ):
                identity_none_declared = True
                continue

            _append_unique_item(
                item=item,
                items=identity_elements,
                seen_items=seen_identity_elements,
                duplicate_warning_flag=(
                    "v8_8_duplicate_identity_element_removed"
                ),
                warning_flags=warning_flags,
                blocking_flags=blocking_flags,
            )

    if not operational_header_seen:
        blocking_flags.append(
            "v8_8_missing_operational_shape_section"
        )

    if not identity_header_seen:
        blocking_flags.append(
            "v8_8_missing_identity_elements_section"
        )

    if (
        len(operational_steps)
        < REASONING_ANCHOR_MIN_OPERATIONAL_STEPS
    ):
        blocking_flags.append(
            "v8_8_operational_step_count_below_minimum"
        )

    if (
        len(operational_steps)
        > REASONING_ANCHOR_MAX_OPERATIONAL_STEPS
    ):
        blocking_flags.append(
            "v8_8_operational_step_count_above_maximum"
        )

    if (
        len(identity_elements)
        > REASONING_ANCHOR_MAX_IDENTITY_ELEMENTS
    ):
        blocking_flags.append(
            "v8_8_identity_element_count_above_maximum"
        )

    if identity_elements and identity_none_declared:
        blocking_flags.append(
            "v8_8_identity_none_conflicts_with_elements"
        )

    if (
        identity_header_seen
        and not identity_elements
        and not identity_none_declared
    ):
        blocking_flags.append(
            "v8_8_identity_section_empty_without_none"
        )

    succeeded = not blocking_flags
    anchor_text = ""

    if succeeded:
        operational_text = "\n".join(
            f"{index}. {step}"
            for index, step in enumerate(
                operational_steps,
                start=1,
            )
        )
        identity_text = (
            "\n".join(
                f"- {element}"
                for element in identity_elements
            )
            if identity_elements
            else "- NONE"
        )
        anchor_text = (
            "OPERATIONAL SHAPE:\n"
            f"{operational_text}\n\n"
            "IDENTITY ELEMENTS:\n"
            f"{identity_text}"
        )

    return ReasoningAnchorParseResult(
        succeeded=succeeded,
        operational_steps=(
            operational_steps
            if succeeded
            else []
        ),
        identity_elements=(
            identity_elements
            if succeeded
            else []
        ),
        identity_none_declared=bool(
            succeeded
            and identity_none_declared
        ),
        anchor_text=anchor_text,
        raw_text=raw_text,
        blocking_flags=blocking_flags,
        warning_flags=warning_flags,
    )


def get_reasoning_anchor(
    trunk_store: Any,
) -> Optional[Commitment]:
    if trunk_store is None:
        return None

    active_matches = [
        commitment
        for commitment in trunk_store.read_by_node_key(
            REASONING_ANCHOR_SENTINEL_KEY
        )
        if (
            _clean_text(
                getattr(
                    commitment,
                    "type_tag",
                    "",
                )
            )
            == REASONING_ANCHOR_TYPE_TAG
            and not _clean_text(
                getattr(
                    commitment,
                    "superseded_by",
                    "",
                )
            )
        )
    ]

    if not active_matches:
        return None

    if len(active_matches) > 1:
        raise RuntimeError(
            "v8_8_multiple_active_reasoning_anchor_commitments"
        )

    return active_matches[0]


def write_reasoning_anchor_commitment(
    *,
    trunk_store: Any,
    anchor_response_text: str,
    cycle: int,
    commitment_id_factory: Callable[[], str] | None = None,
) -> ReasoningAnchorCommitResult:
    parsed = parse_reasoning_anchor_response(
        anchor_response_text
    )

    if not parsed.succeeded:
        return ReasoningAnchorCommitResult(
            succeeded=False,
            blocking_flags=list(
                parsed.blocking_flags
            ),
            warning_flags=list(
                parsed.warning_flags
            ),
        )

    result_kwargs = {
        "operational_step_count": len(
            parsed.operational_steps
        ),
        "identity_element_count": len(
            parsed.identity_elements
        ),
        "identity_none_declared": (
            parsed.identity_none_declared
        ),
        "anchor_text": parsed.anchor_text,
        "warning_flags": list(
            parsed.warning_flags
        ),
    }

    if trunk_store is None:
        return ReasoningAnchorCommitResult(
            succeeded=False,
            blocking_flags=[
                "v8_8_missing_trunk_store"
            ],
            **result_kwargs,
        )

    superseding_writer = getattr(
        trunk_store,
        "write_commitment_superseding_active",
        None,
    )

    if not callable(superseding_writer):
        return ReasoningAnchorCommitResult(
            succeeded=False,
            blocking_flags=[
                "v8_8_missing_atomic_supersession_writer"
            ],
            **result_kwargs,
        )

    factory = commitment_id_factory or (
        lambda: (
            "v8_8_reasoning_anchor_"
            f"{uuid.uuid4().hex}"
        )
    )
    commitment_id = (
        _clean_text(factory())
        or (
            "v8_8_reasoning_anchor_"
            f"{uuid.uuid4().hex}"
        )
    )

    commitment = Commitment(
        commitment_id=commitment_id,
        text=parsed.anchor_text,
        node_key=REASONING_ANCHOR_SENTINEL_KEY,
        depth=0,
        cycle=int(cycle or 0),
        type_tag=REASONING_ANCHOR_TYPE_TAG,
        global_sequence_index=None,
        superseded_by=None,
        embedding=None,
    )

    try:
        superseded_ids = superseding_writer(
            commitment=commitment,
            active_node_key=(
                REASONING_ANCHOR_SENTINEL_KEY
            ),
            active_type_tag=(
                REASONING_ANCHOR_TYPE_TAG
            ),
        )
    except Exception as exc:
        return ReasoningAnchorCommitResult(
            succeeded=False,
            commitment_id=commitment_id,
            commitment=commitment,
            blocking_flags=[
                "v8_8_reasoning_anchor_write_failed:"
                f"{exc}"
            ],
            **result_kwargs,
        )

    try:
        active = get_reasoning_anchor(
            trunk_store
        )
    except Exception as exc:
        return ReasoningAnchorCommitResult(
            succeeded=False,
            commitment_id=commitment_id,
            superseded_commitment_ids=list(
                superseded_ids or []
            ),
            commitment=commitment,
            blocking_flags=[
                "v8_8_reasoning_anchor_retrieval_"
                f"after_write_failed:{exc}"
            ],
            **result_kwargs,
        )

    active_retrievable = bool(
        active is not None
        and _clean_text(
            getattr(
                active,
                "commitment_id",
                "",
            )
        )
        == commitment_id
    )

    return ReasoningAnchorCommitResult(
        succeeded=active_retrievable,
        commitment_id=commitment_id,
        superseded_commitment_ids=list(
            superseded_ids or []
        ),
        active_retrievable_after_write=(
            active_retrievable
        ),
        commitment=commitment,
        blocking_flags=(
            []
            if active_retrievable
            else [
                "v8_8_reasoning_anchor_not_"
                "retrievable_after_write"
            ]
        ),
        **result_kwargs,
    )