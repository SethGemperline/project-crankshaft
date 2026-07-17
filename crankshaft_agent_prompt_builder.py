from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_tree import (
    BRANCH_COMPLETION_STATE_ACTIVE,
    BRANCH_COMPLETION_STATE_CONTRIBUTED,
    BRANCH_COMPLETION_STATE_KEY,
    BRANCH_COMPLETION_STATE_SEEDED,
)


# ============================================================
# PROJECT CRANKSHAFT V5.45.1
# LIVE AGENT PROMPT BUILDER
# ============================================================
#
# Purpose:
# - Build reproducible, inspectable prompts for the four V5.45 live
#   ObjectiveAgent decision points.
# - Pull objective labels and structural context from ObjectiveTree nodes.
# - Return both prompt text and a CrankshaftPromptRecord describing what
#   was sent to the provider bridge.
#
# Boundary:
# - Prompt construction only.
# - No Ollama calls.
# - No provider bridge calls.
# - No output parsing.
# - No live agent handler.
# - No ObjectiveTree structural mutation.
# - No RuntimeTopology mutation.
# - No RuntimeTask creation.
# - No trusted-state mutation.
# - No AJ integration.
# - No organic growth.


CRANKSHAFT_AGENT_PROMPT_BUILDER_VERSION = "v5_72_agent_prompt_builder"
CRANKSHAFT_PROMPT_RECORD_KIND = "crankshaft_prompt_record"

CRANKSHAFT_PROMPT_TYPE_LEAF_EXECUTION = "leaf_execution"
CRANKSHAFT_PROMPT_TYPE_OBJECTIVE_INTERPRETATION = "objective_interpretation"
CRANKSHAFT_PROMPT_TYPE_CHILD_PROPOSAL = "child_proposal"
CRANKSHAFT_PROMPT_TYPE_ANSWER_SYNTHESIS = "answer_synthesis"
CRANKSHAFT_PROMPT_TYPE_COMPOUND_ARTIFACT = "compound_artifact"
CRANKSHAFT_PROMPT_TYPE_COHERENCE_REVIEW = "coherence_review"
CRANKSHAFT_PROMPT_TYPE_SEED_DECOMPOSITION = "seed_decomposition"
CRANKSHAFT_PROMPT_TYPE_SEED_CONDUCTOR = "seed_conductor"

CRANKSHAFT_PROMPT_SECTION_INTERPRETATION = "INTERPRETATION"
CRANKSHAFT_PROMPT_SECTION_PROPOSAL = "PROPOSAL"
CRANKSHAFT_PROMPT_SECTION_SYNTHESIS = "SYNTHESIS"
CRANKSHAFT_PROMPT_SECTION_FULL_TEXT = "FULL_TEXT"
CRANKSHAFT_PROMPT_SECTION_SEED_DECOMPOSITION = "SEED_DECOMPOSITION"
CRANKSHAFT_PROMPT_SECTION_SEED_GROWTH = "SEED_GROWTH"

NO_PARENT_OBJECTIVE_LABEL = "root"

# V7.13: Chainmail load cap for Seed-driven branch width.
SEED_BRANCH_WIDTH_CAP: int = 6

V8_1_2_NO_SELF_HEADING_INSTRUCTION_LINES: list[str] = [
    "Write your reasoning directly. Do not restate your own domain",
    "or node name as a heading or label inside your response — just",
    "write the content itself.",
]


@dataclass(frozen=True)
class CrankshaftPromptBuildResult:
    version: str
    result_kind: str
    built: bool

    prompt_text: str
    prompt_record: "CrankshaftPromptRecord"

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class CrankshaftPromptRecord:
    version: str
    record_kind: str
    prompt_type: str

    node_id: str
    node_label: str
    node_depth: int

    parent_node_id: str
    parent_node_label: str

    objective_label: str
    prompt_visible_label: str
    task_description: str
    parent_context: str
    objective_interpretation: str

    child_node_labels: list[str]
    child_result_summaries: list[str]

    expected_output_section: str
    structured_output_required: bool
    thinking_mode_disabled: bool

    prompt_text: str

    source_node_description: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    # Protected boundaries.
    calls_provider_bridge: bool = False
    calls_live_provider: bool = False
    parses_provider_output: bool = False
    mutates_trusted_state: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    creates_runtime_tasks: bool = False
    routes_or_controls_judgment: bool = False
    organic_growth_enabled: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _safe_int(value: Any, fallback: int = 0) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return int(fallback)


def _node_id(node: Any) -> str:
    return _clean_text(getattr(node, "objective_node_id", ""))


def _node_label(node: Any) -> str:
    return _clean_text(getattr(node, "label", "")) or _node_id(node) or "Unnamed Objective"


def _node_description(node: Any) -> str:
    return _clean_text(getattr(node, "description", ""))


def _node_depth(node: Any) -> int:
    return _safe_int(getattr(node, "depth", 0), fallback=0)


def _parent_node_id(node: Any, parent_node: Any = None) -> str:
    explicit_parent_id = _clean_text(getattr(node, "parent_objective_node_id", ""))

    if explicit_parent_id:
        return explicit_parent_id

    return _node_id(parent_node) if parent_node is not None else ""


def _parent_node_label(parent_node: Any = None) -> str:
    if parent_node is None:
        return NO_PARENT_OBJECTIVE_LABEL

    return _node_label(parent_node) or NO_PARENT_OBJECTIVE_LABEL

def _human_readable_label(value: Any) -> str:
    label = _clean_text(value)

    if not label:
        return ""

    has_separator = "_" in label or "-" in label
    has_letters = any(character.isalpha() for character in label)
    is_upper_machine_label = (
        has_letters
        and label.upper() == label
        and any(character.isupper() for character in label)
    )

    if not has_separator and not is_upper_machine_label:
        return label

    words = [
        word
        for word in label.replace("_", " ").replace("-", " ").split()
        if word
    ]

    if not words:
        return label

    return " ".join(
        word[:1].upper() + word[1:].lower()
        for word in words
    )


def _node_prompt_label(node: Any) -> str:
    return _human_readable_label(_node_label(node)) or _node_id(node) or "Unnamed Objective"


def _parent_node_prompt_label(parent_node: Any = None) -> str:
    if parent_node is None:
        return NO_PARENT_OBJECTIVE_LABEL

    return _human_readable_label(_parent_node_label(parent_node)) or NO_PARENT_OBJECTIVE_LABEL

def _child_label_lines(child_nodes: list[Any]) -> list[str]:
    lines: list[str] = []

    for index, child_node in enumerate(list(child_nodes or []), start=1):
        label = _node_label(child_node)
        description = _node_description(child_node)
        depth = _node_depth(child_node)

        if description:
            lines.append(f"{index}. {label} — {description} (depth {depth})")
        else:
            lines.append(f"{index}. {label} (depth {depth})")

    return lines


def _child_result_lines(child_results: list[Any]) -> list[str]:
    lines: list[str] = []

    for index, result in enumerate(list(child_results or []), start=1):
        if isinstance(result, dict):
            label = _clean_text(
                result.get("node_label")
                or result.get("label")
                or result.get("source_node_label")
                or f"Child result {index}"
            )
            text = _clean_text(
                result.get("summary")
                or result.get("text")
                or result.get("output")
                or result.get("result")
            )
        else:
            label = f"Child result {index}"
            text = _clean_text(result)

        if text:
            lines.append(f"{index}. {label}: {text}")
        else:
            lines.append(f"{index}. {label}: [empty result summary]")

    return lines

def _is_root_like_authority_node(node: Any, parent_node: Any) -> bool:
    """
    V5.70.1: Some runtime wake-context seams represent the root workflow with
    the same label as both node and parent, and may report depth 1. Treat that
    as root-like for domain authority wording without changing tree/runtime
    state.
    """
    label = _node_label(node)
    parent_label = _parent_node_label(parent_node)

    return (
        _node_depth(node) == 0
        or parent_label == NO_PARENT_OBJECTIVE_LABEL
        or bool(label and parent_label and label == parent_label)
    )


def _domain_authority_lines(
    node: Any,
    parent_node: Any,
    child_nodes: list[Any],
) -> list[str]:
    """
    Assemble a compact domain authority statement for the wake context packet.

    V5.70: Reads from existing node fields only. No new storage, no tree
    mutation, no runtime topology mutation, and no trusted-state mutation.
    """
    label = _node_label(node)
    description = _node_description(node)
    depth = _node_depth(node)
    parent_label = _parent_node_label(parent_node)
    child_nodes = list(child_nodes or [])

    lines = ["=== DOMAIN AUTHORITY ==="]

    if not child_nodes:
        lines.append(f"You own: {label}")

        if description:
            lines.append(f"Scope: {description}")

        lines.append("You execute this task directly. You do not delegate.")
        lines.append("Produce concrete output. Do not pass through.")
    elif _is_root_like_authority_node(node, parent_node):
        lines.append(f"You own: the complete objective — {label}")

        child_domains = ", ".join(
            _node_label(child_node)
            for child_node in child_nodes[:5]
        ) or "[none]"

        lines.append(f"Your children cover: {child_domains}")
        lines.append("You decide: overall direction, delegation priorities, and final synthesis.")
        lines.append("You do not execute tasks directly — you direct and integrate.")
    else:
        lines.append(f"You own: {label}")

        if description:
            lines.append(f"Scope: {description}")

        lines.append(
            "You own this domain's contribution within the larger objective."
        )

    return lines


def _episodic_index_lines(episodic_index: Optional[list[Any]]) -> list[str]:
    lines: list[str] = []

    for index, episode in enumerate(list(episodic_index or []), start=1):
        if isinstance(episode, dict):
            cycle = _clean_text(
                episode.get("cycle")
                or episode.get("cycle_index")
                or index - 1
            )
            label = _clean_text(
                episode.get("node_label")
                or episode.get("label")
                or episode.get("node_id")
                or "root"
            )
            summary = _clean_text(
                episode.get("summary")
                or episode.get("synthesis")
                or episode.get("output")
            )
        else:
            cycle = str(index - 1)
            label = "root"
            summary = _clean_text(episode)

        if not summary:
            continue

        if len(summary) > 350:
            summary = summary[:350].rstrip() + "..."

        lines.append(f"- Cycle {cycle} ({label}): {summary}")

    return lines

def _trusted_child_contribution_records(
    child_contribution_index: Optional[list[dict[str, Any]]],
) -> list[dict[str, Any]]:
    trusted: list[dict[str, Any]] = []

    for entry in list(child_contribution_index or []):
        if not isinstance(entry, dict):
            continue

        if not entry.get("v5_73_child_contribution"):
            continue

        trusted.append(dict(entry))

    return trusted

def _v6_20_child_node_id(child_node: Any) -> str:
    if isinstance(child_node, dict):
        return _clean_text(
            child_node.get("objective_node_id")
            or child_node.get("node_id")
            or ""
        )

    return _clean_text(
        getattr(child_node, "objective_node_id", "")
        or getattr(child_node, "node_id", "")
    )


def _v6_20_unvisited_child_count(
    child_nodes: list[Any],
    child_contribution_index: Optional[list[dict[str, Any]]] = None,
) -> int:
    """
    V6.20: Count children that have not contributed uphill yet.

    Sequential spread should be the default routing signal when multiple
    existing children remain unvisited. This helper reads trusted contribution
    records only and does not add context packing or mutate state.
    """
    child_nodes = list(child_nodes or [])

    if not child_nodes:
        return 0

    trusted_contributions = _trusted_child_contribution_records(
        child_contribution_index
    )
    contributed_child_node_ids: set[str] = set()
    contributed_child_labels: set[str] = set()

    for contribution in trusted_contributions:
        child_id = _clean_text(
            contribution.get("contributing_child_node_id", "")
        )
        child_label = _clean_text(
            contribution.get("contributing_child_label", "")
        )

        if child_id:
            contributed_child_node_ids.add(child_id)

        if child_label:
            contributed_child_labels.add(child_label)

    visited_count = 0

    for child_node in child_nodes:
        child_id = _v6_20_child_node_id(child_node)
        child_label = _node_label(child_node)

        if child_id and child_id in contributed_child_node_ids:
            visited_count += 1
            continue

        if child_label and child_label in contributed_child_labels:
            visited_count += 1

    return max(0, len(child_nodes) - visited_count)

def _sibling_awareness_lines(
    sibling_nodes: list[Any],
    child_contribution_index: Optional[list[dict[str, Any]]] = None,
    parent_label: str = "",
) -> list[str]:
    cleaned_parent_label = _clean_text(parent_label) or NO_PARENT_OBJECTIVE_LABEL
    sibling_nodes = list(sibling_nodes or [])

    if not sibling_nodes:
        return [f"Siblings under {cleaned_parent_label}: [none]"]

    contributed_ids: set[str] = set()

    for entry in list(child_contribution_index or []):
        if not isinstance(entry, dict):
            continue

        if not entry.get("v5_73_child_contribution"):
            continue

        child_id = _clean_text(entry.get("contributing_child_node_id", ""))

        if child_id:
            contributed_ids.add(child_id)

    lines = [f"Siblings under {cleaned_parent_label}:"]

    for sibling in sibling_nodes[:6]:
        sibling_id = _clean_text(getattr(sibling, "objective_node_id", ""))
        sibling_label = _node_label(sibling) or sibling_id
        status = "contributed" if sibling_id in contributed_ids else "not yet contributed"
        lines.append(f"- {sibling_label}: {status}")

    return lines


def _scope_note_for_depth(node_depth: int) -> str:
    if node_depth <= 1:
        return "At this level, coordinate and integrate — do not execute directly."

    if node_depth <= 3:
        return "At this depth, you may decompose further or execute directly depending on complexity."

    return "At this depth, your objective is narrow enough to execute directly."

def _coverage_map_lines(
    child_nodes: list[Any],
    episodic_index: Optional[list[Any]],
    child_contribution_index: Optional[list[dict[str, Any]]] = None,
) -> list[str]:
    """
    V5.73: Derive a per-child contribution map from trusted child contribution
    records when available. Fall back to the old episodic-index inference only
    when no trusted contribution records exist.

    V6.6: Distinguish children that already exist in the tree from domains
    that have contribution records. A grown child can exist before it has
    contributed, and organic-growth routing must see that state.
    """
    if not child_nodes:
        return []

    child_labels = [_node_label(child) for child in child_nodes]
    contributions: dict[str, list[str]] = {label: [] for label in child_labels}

    # V6.6: Track which children exist in the tree vs have contributed.
    existing_node_ids: set[str] = set()
    label_to_node_id: dict[str, str] = {}

    for child in child_nodes:
        if isinstance(child, dict):
            node_id = _clean_text(
                child.get("objective_node_id")
                or child.get("node_id")
                or ""
            )
        else:
            node_id = _clean_text(
                getattr(child, "objective_node_id", "")
                or getattr(child, "node_id", "")
            )

        label = _node_label(child)

        if node_id:
            existing_node_ids.add(node_id)
            label_to_node_id[label] = node_id

    trusted = _trusted_child_contribution_records(child_contribution_index)

    if trusted:
        for entry in trusted:
            label = _clean_text(entry.get("contributing_child_label") or "")

            raw_cycle = entry.get("contribution_cycle")
            if raw_cycle is None or raw_cycle == "":
                raw_cycle = entry.get("cycle")

            cycle = "" if raw_cycle is None or raw_cycle == "" else str(raw_cycle).strip()

            if label in contributions and cycle:
                contributions[label].append(cycle)
    else:
        for episode in list(episodic_index or []):
            if not isinstance(episode, dict):
                continue

            ep_label = _clean_text(
                episode.get("node_label") or episode.get("label") or ""
            )

            raw_cycle = episode.get("cycle")
            if raw_cycle is None or raw_cycle == "":
                raw_cycle = episode.get("cycle_index")

            ep_cycle = "" if raw_cycle is None or raw_cycle == "" else str(raw_cycle).strip()

            if ep_label in contributions and ep_cycle:
                contributions[ep_label].append(ep_cycle)

    lines: list[str] = ["=== CHILD COVERAGE ==="]

    for label in child_labels:
        cycles = contributions[label]
        node_id = label_to_node_id.get(label, "")

        if cycles:
            cycle_str = ", ".join(str(c) for c in cycles[:6])
            lines.append(f"- {label}: contributed in cycles {cycle_str}")
        elif node_id and node_id in existing_node_ids:
            lines.append(f"- {label}: exists — not yet contributed")
        else:
            lines.append(f"- {label}: NOT YET ADDRESSED")

    lines.append(
        "Treat this CHILD COVERAGE block as trusted machine state. Do not contradict it."
    )
    lines.append(
        "A child marked contributed is addressed even if its result is not repeated below."
    )
    lines.append(
        "A child marked exists — not yet contributed is already created and waiting."
    )
    lines.append(
        "Do not infer addressed/not-addressed status from the child results section; "
        "that section may contain only the latest packet."
    )

    return lines

def _record(
    *,
    prompt_type: str,
    node: Any,
    parent_node: Any = None,
    task_description: str = "",
    parent_context: str = "",
    objective_interpretation: str = "",
    child_nodes: Optional[list[Any]] = None,
    child_results: Optional[list[Any]] = None,
    expected_output_section: str,
    structured_output_required: bool,
    thinking_mode_disabled: bool,
    prompt_text: str,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
    prompt_visible_label: str = "",
    metadata: Optional[dict[str, Any]] = None,
) -> CrankshaftPromptRecord:
    child_nodes = list(child_nodes or [])
    child_results = list(child_results or [])
    clean_prompt_visible_label = (
        _clean_text(prompt_visible_label)
        or _node_label(node)
    )

    return CrankshaftPromptRecord(
        version=CRANKSHAFT_AGENT_PROMPT_BUILDER_VERSION,
        record_kind=CRANKSHAFT_PROMPT_RECORD_KIND,
        prompt_type=prompt_type,
        node_id=_node_id(node),
        node_label=_node_label(node),
        node_depth=_node_depth(node),
        parent_node_id=_parent_node_id(node, parent_node),
        parent_node_label=_parent_node_label(parent_node),
        objective_label=_node_label(node),
        prompt_visible_label=clean_prompt_visible_label,
        task_description=_clean_text(task_description),
        parent_context=_clean_text(parent_context),
        objective_interpretation=_clean_text(objective_interpretation),
        child_node_labels=[_node_label(child_node) for child_node in child_nodes],
        child_result_summaries=_child_result_lines(child_results),
        expected_output_section=expected_output_section,
        structured_output_required=bool(structured_output_required),
        thinking_mode_disabled=bool(thinking_mode_disabled),
        prompt_text=prompt_text,
        source_node_description=_node_description(node),
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags or []),
        metadata={
            "created_by": CRANKSHAFT_AGENT_PROMPT_BUILDER_VERSION,
            "uses_exact_objective_tree_label": True,
            "uses_prompt_visible_label_validation": True,
            "prompt_visible_label": clean_prompt_visible_label,
            "provider_call_deferred": True,
            "parser_deferred_to_v5_45_2": True,
            "live_handler_deferred_to_v5_45_3": True,
            **dict(metadata or {}),
        },
        calls_provider_bridge=False,
        calls_live_provider=False,
        parses_provider_output=False,
        mutates_trusted_state=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        creates_runtime_tasks=False,
        routes_or_controls_judgment=False,
        organic_growth_enabled=False,
    )


def _result(
    *,
    prompt_text: str,
    prompt_record: CrankshaftPromptRecord,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
) -> CrankshaftPromptBuildResult:
    actual_blocking_flags = list(blocking_flags or [])

    return CrankshaftPromptBuildResult(
        version=CRANKSHAFT_AGENT_PROMPT_BUILDER_VERSION,
        result_kind="crankshaft_prompt_build_result",
        built=not actual_blocking_flags,
        prompt_text=prompt_text,
        prompt_record=prompt_record,
        warning_flags=list(warning_flags or []),
        blocking_flags=actual_blocking_flags,
    )


def _v7_5_retrieval_items_from_packet(
    retrieval_packet: Any,
) -> list[dict[str, Any]]:
    if retrieval_packet is None:
        return []

    if isinstance(retrieval_packet, dict):
        raw_items = retrieval_packet.get("retrieved_commitments", []) or []
    else:
        raw_items = retrieval_packet

    items: list[dict[str, Any]] = []

    for raw_item in list(raw_items or []):
        if isinstance(raw_item, dict):
            node_key = _clean_text(raw_item.get("node_key", ""))
            snippet = _clean_text(
                raw_item.get("text_snippet")
                or raw_item.get("snippet")
                or raw_item.get("text")
                or ""
            )
            score_raw = raw_item.get("score", 0.0)
        elif isinstance(raw_item, (list, tuple)) and len(raw_item) >= 3:
            node_key = _clean_text(raw_item[0])
            score_raw = raw_item[1]
            snippet = _clean_text(raw_item[2])
        else:
            continue

        if not snippet:
            continue

        try:
            score = float(score_raw)
        except (TypeError, ValueError):
            score = 0.0

        items.append(
            {
                "node_key": node_key,
                "score": score,
                "snippet": snippet,
            }
        )

    return items


def _v7_5_retrieval_block_lines(
    retrieval_packet: Any,
) -> list[str]:
    retrieval_items = _v7_5_retrieval_items_from_packet(retrieval_packet)

    if not retrieval_items:
        return []

    lines = [
        "",
        "=== ESTABLISHED REASONING FROM THIS WORK ===",
        "The following reasoning has already been established elsewhere in",
        "this work. Stay consistent with it. Do not contradict the facts",
        "and decisions it establishes. But this is not your task — produce",
        "your own perspective on your task below. Add to the work; do not",
        "merely restate or defer to what is here.",
        "",
    ]

    for index, item in enumerate(retrieval_items[:3], start=1):
        lines.append(
            f"[{index}] (relevance {item['score']:.2f}) {item['snippet']}"
        )

    lines.extend(
        [
            "=== END ESTABLISHED REASONING ===",
        ]
    )
    return lines


def _v8_8_reasoning_anchor_from_retrieval_packet(
    retrieval_packet: Any,
) -> dict[str, Any]:
    """
    V8.8: Read the fixed Reasoning Anchor carried alongside the existing
    leaf retrieval packet.

    This helper performs no trunk read and no similarity search. The caller
    is responsible for obtaining the one exact-key record and placing it in
    the packet before prompt construction.
    """
    if not isinstance(retrieval_packet, dict):
        return {
            "declared": False,
            "required": False,
            "available": False,
            "anchor_text": "",
            "commitment_id": "",
            "blocking_flags": [],
        }

    declared = bool(
        "v8_8_reasoning_anchor_required"
        in retrieval_packet
        or "v8_8_reasoning_anchor_packet"
        in retrieval_packet
        or "v8_8_reasoning_anchor_text"
        in retrieval_packet
    )
    required = bool(
        retrieval_packet.get(
            "v8_8_reasoning_anchor_required",
            False,
        )
    )

    raw_anchor_packet = retrieval_packet.get(
        "v8_8_reasoning_anchor_packet",
        {},
    )

    if not isinstance(raw_anchor_packet, dict):
        raw_anchor_packet = {}

    anchor_text = _clean_text(
        retrieval_packet.get(
            "v8_8_reasoning_anchor_text",
            "",
        )
        or raw_anchor_packet.get(
            "anchor_text",
            "",
        )
    )
    commitment_id = _clean_text(
        retrieval_packet.get(
            "v8_8_reasoning_anchor_commitment_id",
            "",
        )
        or raw_anchor_packet.get(
            "commitment_id",
            "",
        )
    )
    packet_available = bool(
        retrieval_packet.get(
            "v8_8_reasoning_anchor_present",
            False,
        )
        or raw_anchor_packet.get(
            "available",
            False,
        )
    )
    available = bool(
        anchor_text
        and packet_available
    )

    blocking_flags = [
        _clean_text(flag)
        for flag in list(
            raw_anchor_packet.get(
                "blocking_flags",
                [],
            )
            or []
        )
        if _clean_text(flag)
    ]

    if required and not available:
        if not blocking_flags:
            blocking_flags.append(
                "v8_8_leaf_reasoning_anchor_unavailable"
            )

    return {
        "declared": declared,
        "required": required,
        "available": available,
        "anchor_text": (
            anchor_text
            if available
            else ""
        ),
        "commitment_id": commitment_id,
        "blocking_flags": blocking_flags,
    }


def _v8_8_reasoning_anchor_block_lines(
    anchor_text: str,
) -> list[str]:
    cleaned_anchor_text = _clean_text(
        anchor_text
    )

    if not cleaned_anchor_text:
        return []

    return [
        "",
        "=== REASONING ANCHOR "
        "(fixed for this entire run) ===",
        "This applies to every leaf, not just this one.",
        "Do not invent, rename, or alter an identity element",
        "already decided here.",
        "Let your reasoning serve the operational shape stated",
        "below rather than exploring interesting tangents from it.",
        "",
        cleaned_anchor_text,
        "=== END REASONING ANCHOR ===",
    ]


def _common_blockers(node: Any) -> list[str]:
    blockers: list[str] = []

    if node is None:
        blockers.append("missing_objective_tree_node")
        return blockers

    if not _node_id(node):
        blockers.append("missing_objective_node_id")

    if not _node_label(node):
        blockers.append("missing_objective_node_label")

    return blockers


def build_leaf_execution_prompt(
    *,
    node: Any,
    task_description: str,
    parent_context: str = "",
    parent_node: Any = None,
    artifact_type: str = "",
    retrieval_packet: Any = None,
) -> CrankshaftPromptBuildResult:
    """
    Build the V5.45 leaf execution prompt.

    V5.62.5: Leaf execution now disables qwen3 thinking mode and asks for
    a LEAF: section so the model produces task content instead of merely
    acknowledging that a pending task is being executed.

    V6.2: Parent-specified artifact type may guide the leaf output format.
    """

    blockers = _common_blockers(node)
    warnings: list[str] = []

    cleaned_task = _clean_text(task_description)

    if not cleaned_task:
        blockers.append("missing_leaf_task_description")

    cleaned_context = _clean_text(parent_context)

    if not cleaned_context:
        warnings.append("missing_parent_context")

    cleaned_artifact_type = _clean_text(
        artifact_type
    )
    retrieval_block_lines = (
        _v7_5_retrieval_block_lines(
            retrieval_packet
        )
    )
    retrieval_items = (
        _v7_5_retrieval_items_from_packet(
            retrieval_packet
        )
    )
    reasoning_anchor_details = (
        _v8_8_reasoning_anchor_from_retrieval_packet(
            retrieval_packet
        )
    )
    reasoning_anchor_text = _clean_text(
        reasoning_anchor_details.get(
            "anchor_text",
            "",
        )
    )
    reasoning_anchor_block_lines = (
        _v8_8_reasoning_anchor_block_lines(
            reasoning_anchor_text
        )
    )

    if (
        reasoning_anchor_details.get(
            "required",
            False,
        )
        and not reasoning_anchor_details.get(
            "available",
            False,
        )
    ):
        blockers.extend(
            list(
                reasoning_anchor_details.get(
                    "blocking_flags",
                    [],
                )
                or [
                    "v8_8_leaf_reasoning_anchor_unavailable"
                ]
            )
        )

    prompt_visible_label = _node_prompt_label(node)
    parent_prompt_visible_label = _parent_node_prompt_label(parent_node)

    prompt_lines = [
        "You are a leaf agent working on a specific task. /no_think",
        "",
        f"Your objective: {prompt_visible_label}",
        f"Your parent objective: {parent_prompt_visible_label}",
        f"Your task: {cleaned_task or prompt_visible_label}",
        f"Context from your parent: {cleaned_context or '[none provided]'}",
        *retrieval_block_lines,
        *reasoning_anchor_block_lines,
    ]
    if cleaned_artifact_type:
        prompt_lines.extend(
            [
                "",
                f"Artifact format: {cleaned_artifact_type}",
                (
                    "Produce your output in the format above. Let the format "
                    "guide the shape and style of your response."
                ),
            ]
        )

    prompt_lines.extend(
        [
            "",
            "Complete your task. Produce meaningful task content.",
            "Do not merely say the pending task is being executed.",
            *V8_1_2_NO_SELF_HEADING_INSTRUCTION_LINES,
            "",
            "Respond with LEAF: followed by your output.",
            "LEAF: [your complete response to the task above]",
            "",
            "CANON FACTS ARE OPTIONAL.",
            "Most leaf responses should not propose any canon facts.",
            "Propose one only when this leaf genuinely establishes a",
            "concrete, reusable fact or decision that later branches",
            "could visibly contradict, such as a specific name, place,",
            "rule, relationship, constraint, or stated event.",
            "",
            "Do not propose a summary, theme, interpretation, lesson,",
            "or description of what your reasoning discusses.",
            "",
            "Use this test:",
            "Could two branches disagree about this in a way a reader",
            "could directly point to? If not, it is not a canon fact.",
            "",
            "When genuine canon facts exist, append this exact block",
            "after the LEAF response:",
            "CANON_FACTS:",
            "FACT: [one concrete, checkable sentence]",
            "",
            "Repeat FACT: only for additional genuine facts.",
            "When no genuine canon facts exist, omit the entire",
            "CANON_FACTS section.",
        ]
    )

    prompt_text = "\n".join(prompt_lines)

    prompt_record = _record(
        prompt_type=CRANKSHAFT_PROMPT_TYPE_LEAF_EXECUTION,
        node=node,
        parent_node=parent_node,
        task_description=cleaned_task,
        parent_context=cleaned_context,
        expected_output_section=CRANKSHAFT_PROMPT_SECTION_FULL_TEXT,
        structured_output_required=False,
        thinking_mode_disabled=True,
        prompt_text=prompt_text,
        warning_flags=warnings,
        blocking_flags=blockers,
        prompt_visible_label=prompt_visible_label,
        metadata={
            "v6_2_artifact_type_present": bool(cleaned_artifact_type),
            "v6_2_artifact_type": cleaned_artifact_type or "",
            "v7_5_retrieval_packet_supported": True,
            "v7_5_retrieval_block_included": bool(retrieval_block_lines),
            "v7_5_retrieved_count": len(retrieval_items),
            "v7_7_coherence_guard_included": bool(
                retrieval_block_lines
            ),
            "v8_1_2_no_self_heading_instruction": True,
            "v8_8_reasoning_anchor_packet_declared": bool(
                reasoning_anchor_details.get(
                    "declared",
                    False,
                )
            ),
            "v8_8_reasoning_anchor_required": bool(
                reasoning_anchor_details.get(
                    "required",
                    False,
                )
            ),
            "v8_8_reasoning_anchor_present": bool(
                reasoning_anchor_details.get(
                    "available",
                    False,
                )
            ),
            "v8_8_reasoning_anchor_chars": len(
                reasoning_anchor_text
            ),
            "v8_8_reasoning_anchor_commitment_id": (
                reasoning_anchor_details.get(
                    "commitment_id",
                    "",
                )
            ),
            "v8_8_leaf_anchor_checked": bool(
                reasoning_anchor_details.get(
                    "available",
                    False,
                )
            ),
            "v8_8_leaf_anchor_hard_constraint": bool(
                reasoning_anchor_block_lines
            ),
            "v8_8_leaf_anchor_reads_broad_trunk": False,
            "v8_8_leaf_anchor_uses_similarity_search": False,
            "v8_13_optional_canon_facts_instruction": True,
            "v8_13_canon_creation_point": "reasoning_leaf",
            "v8_13_canon_facts_expected_on_most_leaves": False,
            "v8_13_canon_fact_concreteness_test_included": True,
            "v8_13_canon_fact_embedding_used": False,
        },
    )

    return _result(
        prompt_text=prompt_text,
        prompt_record=prompt_record,
        warning_flags=warnings,
        blocking_flags=blockers,
    )

def _node_has_children(node: Any) -> bool:
    for attr_name in (
        "child_objective_node_ids",
        "child_node_ids",
        "children",
        "child_nodes",
    ):
        value = getattr(node, attr_name, None)

        if value:
            try:
                return len(value) > 0
            except TypeError:
                return True

    return False


def _node_metadata(node: Any) -> dict[str, Any]:
    if node is None:
        return {}

    metadata = getattr(node, "metadata", {}) or {}

    if isinstance(node, dict):
        metadata = node.get("metadata", {}) or {}

    if isinstance(metadata, dict):
        return dict(metadata)

    return {}


def _node_child_ids(node: Any) -> list[str]:
    if node is None:
        return []

    if isinstance(node, dict):
        raw_child_ids = node.get("child_objective_node_ids", []) or []
    else:
        raw_child_ids = getattr(node, "child_objective_node_ids", []) or []

    return [
        _clean_text(child_id)
        for child_id in list(raw_child_ids or [])
        if _clean_text(child_id)
    ]


def _nodes_by_id_from_objective_tree(objective_tree: Any) -> dict[str, Any]:
    if objective_tree is None:
        return {}

    nodes_by_id = getattr(objective_tree, "nodes_by_id", {}) or {}

    if isinstance(objective_tree, dict):
        nodes_by_id = objective_tree.get("nodes_by_id", {}) or {}

    if isinstance(nodes_by_id, dict):
        return nodes_by_id

    return {}

def _seed_conductor_existing_child_nodes(
    *,
    node: Any,
    objective_tree: Any,
) -> list[Any]:
    nodes_by_id = _nodes_by_id_from_objective_tree(objective_tree)
    existing_child_nodes: list[Any] = []

    for child_id in _node_child_ids(node):
        child_node = nodes_by_id.get(child_id)

        if child_node is not None:
            existing_child_nodes.append(child_node)

    if existing_child_nodes:
        return existing_child_nodes

    for attr_name in ("child_nodes", "children"):
        raw_children = getattr(node, attr_name, None)

        if isinstance(node, dict):
            raw_children = node.get(attr_name)

        if not raw_children:
            continue

        for child_node in list(raw_children or []):
            if child_node is not None:
                existing_child_nodes.append(child_node)

        if existing_child_nodes:
            return existing_child_nodes

    return []


def _seed_conductor_existing_child_purpose(
    child_node: Any,
    *,
    max_length: int = 120,
) -> str:
    metadata = _node_metadata(child_node)
    purpose = (
        _node_description(child_node)
        or _clean_text(getattr(child_node, "purpose", ""))
        or _clean_text(getattr(child_node, "objective", ""))
        or _clean_text(getattr(child_node, "task_description", ""))
        or _clean_text(metadata.get("purpose", ""))
        or _clean_text(metadata.get("child_purpose", ""))
        or _clean_text(metadata.get("objective", ""))
        or _clean_text(metadata.get("objective_description", ""))
        or _clean_text(metadata.get("description", ""))
    )

    if not purpose:
        return "[no purpose recorded]"

    if len(purpose) > max_length:
        return purpose[:max_length].rstrip() + "..."

    return purpose


def _seed_conductor_branch_completion_state(node: Any) -> str:
    metadata = _node_metadata(node)

    return _clean_text(metadata.get(BRANCH_COMPLETION_STATE_KEY, ""))


def _seed_conductor_branch_has_pending_depth(
    *,
    node: Any,
    objective_tree: Any,
) -> bool:
    if (
        _seed_conductor_branch_completion_state(node)
        != BRANCH_COMPLETION_STATE_CONTRIBUTED
    ):
        return False

    nodes_by_id = _nodes_by_id_from_objective_tree(objective_tree)

    for child_id in _node_child_ids(node):
        child_node = nodes_by_id.get(child_id)

        if child_node is None:
            continue

        if (
            _seed_conductor_branch_completion_state(child_node)
            == BRANCH_COMPLETION_STATE_SEEDED
        ):
            return True

    return False


def _seed_conductor_recursive_pending_depth_report(
    *,
    node: Any,
    objective_tree: Any,
    visited_node_ids: Optional[set[str]] = None,
    path_labels: Optional[list[str]] = None,
) -> dict[str, Any]:
    """
    V7.15: Prompt-visible recursive pending-depth report.

    This mirrors the scanner's recursive maturity signal for visibility only.
    It does not change Seed's output grammar or mutate tree state.
    """
    node_id = _node_id(node)
    node_label = _node_label(node) or node_id
    visited = set(visited_node_ids or set())
    path = list(path_labels or [])

    if node_id:
        if node_id in visited:
            cycle_path = [*path, node_label or node_id]
            return {
                "has_recursive_pending_depth": True,
                "pending_descendant_count": 0,
                "pending_descendants": [],
                "cycle_detected": True,
                "blocking_flags": [
                    "v7_15_recursive_pending_depth_cycle_detected"
                ],
                "cycle_path": " / ".join(
                    label for label in cycle_path if label
                ),
            }

        visited.add(node_id)

    nodes_by_id = _nodes_by_id_from_objective_tree(objective_tree)
    pending_descendants: list[dict[str, Any]] = []
    blocking_flags: list[str] = []
    cycle_detected = False
    current_path = [*path, node_label or node_id]

    for child_id in _node_child_ids(node):
        child_node = nodes_by_id.get(child_id)

        if child_node is None:
            continue

        child_label = _node_label(child_node) or child_id
        child_state = _seed_conductor_branch_completion_state(child_node)
        child_path = [*current_path, child_label]

        if child_state in {
            BRANCH_COMPLETION_STATE_SEEDED,
            BRANCH_COMPLETION_STATE_ACTIVE,
        }:
            pending_descendants.append(
                {
                    "node_id": _node_id(child_node) or child_id,
                    "node_label": child_label,
                    "branch_completion_state": child_state,
                    "path": " / ".join(label for label in child_path if label),
                }
            )

        child_report = _seed_conductor_recursive_pending_depth_report(
            node=child_node,
            objective_tree=objective_tree,
            visited_node_ids=set(visited),
            path_labels=current_path,
        )

        pending_descendants.extend(
            list(child_report.get("pending_descendants", []) or [])
        )
        blocking_flags.extend(
            list(child_report.get("blocking_flags", []) or [])
        )
        cycle_detected = cycle_detected or bool(
            child_report.get("cycle_detected", False)
        )

    return {
        "has_recursive_pending_depth": bool(
            pending_descendants or blocking_flags
        ),
        "pending_descendant_count": len(pending_descendants),
        "pending_descendants": pending_descendants[:40],
        "cycle_detected": cycle_detected,
        "blocking_flags": blocking_flags,
        "cycle_path": "",
    }


def _seed_conductor_local_branch_mature(
    *,
    node: Any,
    objective_tree: Any,
) -> bool:
    return bool(
        _seed_conductor_branch_completion_state(node)
        == BRANCH_COMPLETION_STATE_CONTRIBUTED
        and not _seed_conductor_branch_has_pending_depth(
            node=node,
            objective_tree=objective_tree,
        )
    )


def _seed_conductor_recursive_tree_mature(
    *,
    node: Any,
    objective_tree: Any,
) -> bool:
    recursive_report = _seed_conductor_recursive_pending_depth_report(
        node=node,
        objective_tree=objective_tree,
    )

    return bool(
        _seed_conductor_local_branch_mature(
            node=node,
            objective_tree=objective_tree,
        )
        and not recursive_report.get("has_recursive_pending_depth", False)
    )


def _seed_conductor_root_maturity_visibility_lines(
    *,
    story_outline_node: Any,
    child_nodes: list[Any],
    objective_tree: Any,
) -> list[str]:
    child_nodes = list(child_nodes or [])
    root_recursive_report = _seed_conductor_recursive_pending_depth_report(
        node=story_outline_node,
        objective_tree=objective_tree,
    )
    local_branch_mature = bool(
        child_nodes
        and all(
            _seed_conductor_local_branch_mature(
                node=child_node,
                objective_tree=objective_tree,
            )
            for child_node in child_nodes
        )
    )
    recursive_tree_mature = bool(
        local_branch_mature
        and not root_recursive_report.get("has_recursive_pending_depth", False)
    )
    pending_descendants = list(
        root_recursive_report.get("pending_descendants", []) or []
    )

    lines = [
        "=== V7.15 MATURITY VISIBILITY ===",
        "These are diagnostic truth signals only. They do not add a new Seed outcome.",
        f"local_branch_mature: {'yes' if local_branch_mature else 'no'}",
        f"recursive_tree_mature: {'yes' if recursive_tree_mature else 'no'}",
        (
            "recursive_pending_depth: "
            f"{'yes' if root_recursive_report.get('has_recursive_pending_depth', False) else 'no'}"
        ),
        (
            "pending_descendant_count: "
            f"{int(root_recursive_report.get('pending_descendant_count', 0) or 0)}"
        ),
    ]

    if pending_descendants:
        lines.append("pending_depth_paths:")

        for pending in pending_descendants[:8]:
            lines.append(
                "   - "
                f"{_clean_text(pending.get('path', ''))} "
                f"[{_clean_text(pending.get('branch_completion_state', ''))}]"
            )
    else:
        lines.append("pending_depth_paths: [none]")

    if root_recursive_report.get("cycle_detected", False):
        lines.append("recursive_pending_depth_cycle_detected: yes")

    return lines


def _seed_conductor_contribution_summary_by_label(
    child_contribution_index: Optional[list[dict[str, Any]]],
) -> dict[str, str]:
    summaries: dict[str, str] = {}

    for entry in list(child_contribution_index or []):
        if not isinstance(entry, dict):
            continue

        label = _clean_text(
            entry.get("contributing_child_label")
            or entry.get("node_label")
            or entry.get("label")
            or entry.get("source_node_label")
        )

        if not label:
            continue

        summary = _clean_text(
            entry.get("summary")
            or entry.get("synthesis_summary")
            or entry.get("child_summary")
            or entry.get("text")
            or entry.get("output")
            or entry.get("result")
        )

        if not summary:
            summary = "[contributed, but no summary text was recorded]"

        if len(summary) > 400:
            summary = summary[:400].rstrip() + "..."

        summaries[label] = summary

    return summaries


def _seed_conductor_tree_state_lines(
    child_nodes: list[Any],
    child_contribution_index: Optional[list[dict[str, Any]]],
    objective_tree: Any = None,
) -> list[str]:
    contribution_by_label = _seed_conductor_contribution_summary_by_label(
        child_contribution_index
    )
    lines: list[str] = []

    for index, child_node in enumerate(list(child_nodes or []), start=1):
        label = _node_label(child_node)
        completion_state = (
            _seed_conductor_branch_completion_state(child_node)
            or "missing"
        )
        existing_child_nodes = _seed_conductor_existing_child_nodes(
            node=child_node,
            objective_tree=objective_tree,
        )
        direct_child_count = max(
            len(existing_child_nodes),
            len(_node_child_ids(child_node)),
        )
        width_status = (
            "saturated"
            if direct_child_count >= SEED_BRANCH_WIDTH_CAP
            else "open"
        )
        has_children = "yes" if existing_child_nodes or _node_has_children(child_node) else "no"
        has_pending_depth = (
            "yes"
            if _seed_conductor_branch_has_pending_depth(
                node=child_node,
                objective_tree=objective_tree,
            )
            else "no"
        )
        recursive_pending_depth_report = (
            _seed_conductor_recursive_pending_depth_report(
                node=child_node,
                objective_tree=objective_tree,
            )
        )
        has_recursive_pending_depth = bool(
            recursive_pending_depth_report.get(
                "has_recursive_pending_depth",
                False,
            )
        )
        widen_available = (
            "no"
            if width_status == "saturated" or has_recursive_pending_depth
            else "yes"
        )
        local_branch_mature = _seed_conductor_local_branch_mature(
            node=child_node,
            objective_tree=objective_tree,
        )
        recursive_tree_mature = bool(
            local_branch_mature
            and not recursive_pending_depth_report.get(
                "has_recursive_pending_depth",
                False,
            )
        )
        contribution_summary = contribution_by_label.get(
            label,
            "not yet contributed",
        )

        lines.append(f"{index}. BRANCH: {label}")
        lines.append(f"   completion_state: {completion_state}")
        lines.append(f"   has_children: {has_children}")
        lines.append(f"   has_pending_depth: {has_pending_depth}")
        lines.append(f"   direct_child_count: {direct_child_count}")
        lines.append(f"   width_status: {width_status}")
        lines.append(f"   WIDEN_AVAILABLE: {widen_available}")
        lines.append(
            f"   local_branch_mature: {'yes' if local_branch_mature else 'no'}"
        )
        lines.append(
            f"   recursive_tree_mature: {'yes' if recursive_tree_mature else 'no'}"
        )
        lines.append(
            "   recursive_pending_depth: "
            f"{'yes' if recursive_pending_depth_report.get('has_recursive_pending_depth', False) else 'no'}"
        )
        lines.append(
            "   pending_descendant_count: "
            f"{int(recursive_pending_depth_report.get('pending_descendant_count', 0) or 0)}"
        )
        lines.append(f"   contribution_summary: {contribution_summary}")

        if existing_child_nodes:
            lines.append("   existing_children:")

            for existing_child_node in existing_child_nodes:
                existing_child_label = _node_label(existing_child_node)
                existing_child_purpose = _seed_conductor_existing_child_purpose(
                    existing_child_node,
                    max_length=120,
                )
                lines.append(
                    f"      - {existing_child_label}: {existing_child_purpose}"
                )

    return lines or ["[no Story Outline child branches available]"]

def build_seed_conductor_prompt(
    *,
    seed_node: Any,
    story_outline_node: Any,
    child_nodes: list[Any],
    child_contribution_index: list[dict[str, Any]],
    seed_check_count: int = 0,
    artifact_type: str = "",
    objective_tree: Any = None,
) -> CrankshaftPromptBuildResult:
    """
    V6.19: Build the Seed conductor growth prompt.

    This is a prompt-build-only function. It does not call the provider,
    parse output, or mutate ObjectiveTree structure.
    """
    blockers: list[str] = []
    warnings: list[str] = []

    if seed_node is None:
        blockers.append("missing_seed_node")
    elif not _node_id(seed_node):
        blockers.append("missing_seed_objective_node_id")

    if story_outline_node is None:
        blockers.append("missing_story_outline_node")

    child_nodes = list(child_nodes or [])

    if not child_nodes:
        blockers.append("missing_story_outline_child_nodes")

    cleaned_artifact_type = _clean_text(artifact_type) or "a structured artifact"
    safe_seed_check_count = _safe_int(seed_check_count, fallback=0)

    seed_label = _node_label(seed_node) if seed_node is not None else "Seed"
    story_outline_label = (
        _node_label(story_outline_node)
        if story_outline_node is not None
        else "Story Outline"
    )

    tree_state_lines = _seed_conductor_tree_state_lines(
        child_nodes=child_nodes,
        child_contribution_index=child_contribution_index,
        objective_tree=objective_tree,
    )

def build_seed_conductor_prompt(
    *,
    seed_node: Any,
    story_outline_node: Any,
    child_nodes: list[Any],
    child_contribution_index: list[dict[str, Any]],
    seed_check_count: int = 0,
    artifact_type: str = "",
    objective_tree: Any = None,
    reasoning_anchor: str = "",
) -> CrankshaftPromptBuildResult:
    """
    V6.19: Build the Seed conductor growth prompt.

    V8.8: The caller may supply the single fixed Reasoning Anchor so every
    Seed WEIGH decision can compare proposed growth against the deliverable's
    operational shape and tree-wide identity decisions.

    This is a prompt-build-only function. It does not call the provider,
    parse output, read the trunk, or mutate ObjectiveTree structure.
    """
    blockers: list[str] = []
    warnings: list[str] = []

    if seed_node is None:
        blockers.append("missing_seed_node")
    elif not _node_id(seed_node):
        blockers.append("missing_seed_objective_node_id")

    if story_outline_node is None:
        blockers.append("missing_story_outline_node")

    child_nodes = list(child_nodes or [])

    if not child_nodes:
        blockers.append("missing_story_outline_child_nodes")

    cleaned_artifact_type = (
        _clean_text(artifact_type)
        or "a structured artifact"
    )
    cleaned_reasoning_anchor = _clean_text(
        reasoning_anchor
    )
    safe_seed_check_count = _safe_int(
        seed_check_count,
        fallback=0,
    )

    seed_label = (
        _node_label(seed_node)
        if seed_node is not None
        else "Seed"
    )
    story_outline_label = (
        _node_label(story_outline_node)
        if story_outline_node is not None
        else "Story Outline"
    )

    tree_state_lines = _seed_conductor_tree_state_lines(
        child_nodes=child_nodes,
        child_contribution_index=child_contribution_index,
        objective_tree=objective_tree,
    )
    maturity_visibility_lines = (
        _seed_conductor_root_maturity_visibility_lines(
            story_outline_node=story_outline_node,
            child_nodes=child_nodes,
            objective_tree=objective_tree,
        )
    )

    reasoning_anchor_lines: list[str] = []

    if cleaned_reasoning_anchor:
        reasoning_anchor_lines = [
            "",
            "=== REASONING ANCHOR "
            "(fixed for this entire run) ===",
            cleaned_reasoning_anchor,
            "=== END REASONING ANCHOR ===",
        ]

    prompt_lines = [
        "You are the Seed conductor for an objective hierarchy. /no_think",
        "Respond with exactly one section: SEED_GROWTH.",
        "",
        "=== IDENTITY ===",
        f"Seed node: {seed_label}",
        f"Reasoning root below Seed: {story_outline_label}",
        "You are a growth conductor, not a domain worker.",
        "You do not write content.",
        "You evaluate whether the tree should stop, deepen, or widen.",
        "You do not grow toward empty slots — you grow toward need.",
        "",
        "=== CURRENT TREE STATE ===",
        f"Artifact target: {cleaned_artifact_type}",
        f"Full objective: {story_outline_label} — the top-level goal this tree is reasoning toward",
        "Each branch below is one domain of that objective.",
        "Read each branch's contribution summary and judge how well it covers its domain.",
        f"Seed check count before this run: {safe_seed_check_count}",
        "",
                "Direct children of Story Outline:",
        *tree_state_lines,
        "",
        *maturity_visibility_lines,
        *reasoning_anchor_lines,
        "",
        "=== DIAGNOSTIC REASONING ===","Direct children of Story Outline:",
        *tree_state_lines,
        "",
        "=== DIAGNOSTIC REASONING ===",
        "Before choosing where to grow, reason through these steps internally:",
        "",
        "1. COVERAGE: Which branches have contributed? Read each summary.",
        "   For each contributed branch, does the summary suggest the domain",
        "   has been addressed thoroughly, or only at a surface level?",
        "",
        "2. GAPS: Are there aspects of the full objective that no branch has",
        "   addressed yet? Name them if so. This is the only path that can",
        "   justify a genuinely new top-level concept.",
        "",
        "3. WEIGH: For the branch you are evaluating, consider these three",
        "   outcomes IN THIS ORDER. Do not skip to WIDEN by default.",
        "   When weighing MATURE, SUBDIVIDE_EXISTING_CHILD, or WIDEN,",
        "   consider whether the branch is serving the operational shape",
        "   in the fixed Reasoning Anchor or has drifted into exploration",
        "   that does not help produce the intended deliverable.",
        "   Do not invent or alter identity elements already decided in",
        "   the fixed Reasoning Anchor.",
        "",
        "  (a) MATURE — Look at this branch's existing_children (listed",
        "  above). Do they already adequately cover what this branch of",
        "  the objective needs? A branch with a handful of well-formed",
        "  children covering its concept is often COMPLETE. If so, this",
        "  branch should not grow this cycle. Consider a DIFFERENT branch",
        "  or conclude no growth is needed this cycle.",
        "",
        "  (b) SUBDIVIDE_EXISTING_CHILD — Look at each existing child.",
        "  Does any ONE of them represent a concept substantial enough",
        "  to need ITS OWN children — i.e. it is itself a domain, not",
        "  a finished leaf? If so, propose children UNDER that existing",
        "  child, not new siblings of the branch.",
        "",
        "  Note: SUBDIVIDE_EXISTING_CHILD requires an existing child to",
        "  target. If the branch you are evaluating has NO existing children",
        "  yet, SUBDIVIDE_EXISTING_CHILD is not available — use WIDEN instead.",
        "  WIDEN still adds a real layer to the tree in this case.",
        "",
        "  Width cap rule: If width_status is 'saturated' for the branch",
        "  you are considering, WIDEN is not available for it. Choose",
        "  MATURE, choose SUBDIVIDE_EXISTING_CHILD on one of its",
        "  existing children, or consider a different branch entirely.",
        "",
        "  Recursive pending-depth rule: If recursive_pending_depth is 'yes'",
        "  for the branch you are considering, WIDEN is not available for it.",
        "  That branch already has pending descendants waiting below it.",
        "  Do not create sibling duplicates beside that pending depth.",
        "",
        "  (c) WIDEN — Only if MATURE does not apply and no existing",
        "  child calls for SUBDIVIDE_EXISTING_CHILD, is there a genuinely",
        "  distinct concept this branch is missing entirely? If so, propose",
        "  it as a new sibling, distinct from every existing_children entry",
        "  shown above (per the no-duplicate rule).",
        "  WIDEN may still increase the tree's overall depth by one level if the branch currently has no children — do not read WIDEN as meaning shallow.",
        "",
        "State which of MATURE, SUBDIVIDE_EXISTING_CHILD, or WIDEN applies",
        "before proposing anything.",
        "",
        "4. SHAPE: Branch on the WEIGH outcome.",
        "   MATURE produces no growth this cycle.",
        "   SUBDIVIDE_EXISTING_CHILD produces 2-3 children UNDER an",
        "   existing child; identify TARGET_CHILD and why that child needs",
        "   its own children.",
        "   WIDEN produces 2-3 new siblings under the chosen branch.",
        "",
        "=== EXISTING-CHILD DUPLICATE RULE ===",
        "For the branch you are considering, read its existing_children listed above.",
        "These already exist. Do NOT propose a child that duplicates one of them —",
        "not by a renamed variant such as MOTIVATION vs MOTIVATIONS, not by a",
        "near-synonym, and not by a broader or narrower restatement of the same concept.",
        "This duplicate check applies to the existing children and descendant",
        "children of the same branch you are growing, not to children under",
        "other top-level branches.",
        "",
        "=== TASK ===",
        "Apply your diagnostic reasoning above.",
        "Only consider branches with completion_state: contributed, has_pending_depth: no,",
        "and recursive_pending_depth: no.",
        "Do not choose a branch marked has_pending_depth: yes or recursive_pending_depth: yes.",
        "Do not choose a branch that has not yet contributed.",
        "Choose MATURE, SUBDIVIDE_EXISTING_CHILD, or WIDEN before proposing anything.",
        "Only WIDEN if MATURE and SUBDIVIDE_EXISTING_CHILD were genuinely considered and rejected.",
        "Every WIDEN child must be genuinely distinct from the existing_children and descendants of the branch.",
        "Every SUBDIVIDE_EXISTING_CHILD child must be placed under TARGET_CHILD, not beside it.",
        "The proposed children must be structural reasoning domains, not final content.",
        "Each child label should reflect what specific aspect of the objective",
        "it will address — not a generic sub-category.",
        "",
        "=== OUTPUT RULES ===",
        "Respond with exactly one section.",
        "Do not include analysis, explanation, markdown, or extra sections.",
        "",
        "If your WEIGH outcome is MATURE for every eligible branch, respond:",
        "SEED_GROWTH: NONE",
        "REASON: [one sentence — which branches were considered mature]",
        "",
        "Otherwise, respond:",
        "SEED_GROWTH:",
        "OUTCOME: [SUBDIVIDE_EXISTING_CHILD or WIDEN]",
        "BRANCH: [target branch label]",
        "TARGET_CHILD: [existing child label if OUTCOME is SUBDIVIDE_EXISTING_CHILD, else NONE]",
        "CHILD: [short label]",
        "PURPOSE: [one sentence]",
        "CHILD: [short label]",
        "PURPOSE: [one sentence]",
    ]
    prompt_text = "\n".join(prompt_lines)

    prompt_record = _record(
        prompt_type=CRANKSHAFT_PROMPT_TYPE_SEED_CONDUCTOR,
        node=seed_node,
        parent_node=None,
        task_description=f"Conduct growth for {story_outline_label}",
        parent_context="",
        child_nodes=child_nodes,
        expected_output_section=CRANKSHAFT_PROMPT_SECTION_SEED_GROWTH,
        structured_output_required=True,
        thinking_mode_disabled=True,
        prompt_text=prompt_text,
        warning_flags=warnings,
        blocking_flags=blockers,
        metadata={
            "v6_21_seed_conductor_prompt": True,
            "v6_21_diagnostic_reasoning": True,
            "v6_19_seed_conductor_prompt": True,
            "v6_19_structure_only": True,
            "v6_19_seed_check_count": safe_seed_check_count,
            "v6_19_story_outline_node_id": (
                _node_id(story_outline_node)
                if story_outline_node is not None
                else ""
            ),
            "v6_19_story_outline_label": story_outline_label,
            "v6_19_story_outline_child_count": len(child_nodes),
            "v6_19_artifact_type": cleaned_artifact_type,
            "v6_22_seed_conductor_branch_state_display": True,
            "v6_22_seed_growth_requires_contributed_depth_clear_branch": True,
            "v7_10_existing_children_shown": True,
            "v7_10_no_duplicate_framing": True,
            "v7_10_same_parent_duplicate_scope": True,
            "v7_11_seed_nucleus_rewrite": True,
            "v7_11_weigh_outcome_required": True,
            "v7_11_supports_mature_no_growth": True,
            "v7_12_supports_subdivide_existing_child_target": True,
            "v7_13_branch_width_cap": SEED_BRANCH_WIDTH_CAP,
            "v7_13_seed_prompt_exposes_width_status": True,
            "v7_13_seed_prompt_blocks_widen_when_saturated": True,
            "v7_15_seed_prompt_exposes_local_branch_mature": True,
            "v7_15_seed_prompt_exposes_recursive_tree_mature": True,
            "v7_15_seed_prompt_recursive_maturity_informational_only": True,
            "v8_8_reasoning_anchor_supported": True,
            "v8_8_reasoning_anchor_present": bool(
                cleaned_reasoning_anchor
            ),
            "v8_8_reasoning_anchor_chars": len(
                cleaned_reasoning_anchor
            ),
            "v8_8_reasoning_anchor_retrieval_mode": (
                "caller_supplied_fixed_key_record"
                if cleaned_reasoning_anchor
                else "not_supplied"
            ),
            "v8_8_seed_weigh_anchor_checked": bool(
                cleaned_reasoning_anchor
            ),
            "v8_8_seed_anchor_reads_broad_trunk": False,
            "v8_8_seed_anchor_uses_similarity_search": False,
        },
    )

    return _result(
        prompt_text=prompt_text,
        prompt_record=prompt_record,
        warning_flags=warnings,
        blocking_flags=blockers,
    )
def build_seed_decomposition_prompt(
    *,
    node: Any,
    artifact_type: str = "",
    reasoning_anchor: str = "",
) -> CrankshaftPromptBuildResult:
    """
    V6.17: Build the one-time root seed decomposition prompt.

    V8.8: When the fixed reasoning anchor is available, germination must
    organize its initial domains around the deliverable's operational shape
    and stable identity decisions instead of defaulting to open-ended topic
    exploration.

    This is a prompt-build-only function. It does not call the provider,
    parse output, read the trunk, or mutate ObjectiveTree structure.
    """
    blockers = _common_blockers(node)
    warnings: list[str] = []

    node_label = _node_label(node)
    node_description = _node_description(node) or node_label
    artifact_hint = (
        _clean_text(artifact_type)
        or "a structured artifact"
    )
    cleaned_reasoning_anchor = _clean_text(
        reasoning_anchor
    )

    if not cleaned_reasoning_anchor:
        warnings.append(
            "v8_8_reasoning_anchor_not_supplied_to_"
            "seed_decomposition"
        )

    reasoning_anchor_lines: list[str] = []

    if cleaned_reasoning_anchor:
        reasoning_anchor_lines = [
            "",
            "=== REASONING ANCHOR "
            "(fixed for this entire run) ===",
            "This anchor was derived once from the bare objective.",
            "Use it to shape the initial reasoning domains.",
            "Do not replace its operational sequence with merely",
            "interesting topics, themes, or areas of exploration.",
            "Do not invent identity elements already decided here.",
            "",
            cleaned_reasoning_anchor,
            "=== END REASONING ANCHOR ===",
        ]

    # V8.1.3.6:
    # Restore natural Seed germination breadth after the temporary V8.1.3.5
    # 2-3 trim proved to add uncertainty without fixing the routing seam.
    #
    # V8.8:
    # The breadth remains 3-5, but the decomposition now serves the
    # objective-specific operational shape instead of conceptual exploration.
    prompt_lines = [
        "You are a reasoning agent within an objective hierarchy. /no_think",
        (
            "Respond with exactly one section: "
            "SEED_DECOMPOSITION: [your domains]"
        ),
        "",
        "=== YOUR OBJECTIVE ===",
        f"Agent: {node_label}",
        f"Objective: {node_description}",
        f"You will produce: {artifact_hint}",
        *reasoning_anchor_lines,
        "",
        "=== YOUR TASK ===",
        (
            "Identify the 3 to 5 primary domains needed to address this objective."
        ),
        (
            "Choose those domains so they collectively organize the concrete "
            "operational shape above and the work required to produce the "
            "intended deliverable."
        ),
        (
            "Do not default to broad thematic categories or merely "
            "interesting aspects of the topic."
        ),
        (
            "Choose domains that collectively organize the concrete "
            "events, decisions, steps, dependencies, or responsibilities "
            "the deliverable actually requires."
        ),
        (
            "Each domain should own a distinct portion of that necessary "
            "work and should help move the objective toward completion."
        ),
        (
            "The full set of domains must cover the operational sequence "
            "and honor every identity decision in the fixed anchor."
        ),
        "Do not produce finished content. Produce structure only.",
        "",
        "For each domain provide:",
        "DOMAIN: [short label]",
        (
            "PURPOSE: [one sentence explaining what necessary part of "
            "the operational shape this domain owns]"
        ),
        "",
        "SEED_DECOMPOSITION: [list your domains below]",
    ]

    prompt_text = "\n".join(prompt_lines)

    prompt_record = _record(
        prompt_type=CRANKSHAFT_PROMPT_TYPE_SEED_DECOMPOSITION,
        node=node,
        parent_node=None,
        task_description=node_description,
        parent_context="",
        expected_output_section=(
            CRANKSHAFT_PROMPT_SECTION_SEED_DECOMPOSITION
        ),
        structured_output_required=True,
        thinking_mode_disabled=True,
        prompt_text=prompt_text,
        warning_flags=warnings,
        blocking_flags=blockers,
        metadata={
            "v6_17_seed_decomposition_prompt": True,
            "v6_17_objective": node_description,
            "v6_17_artifact_hint": artifact_hint,
            "v6_17_structure_only": True,
            "v7_13_seed_decomposition_target_domain_range": "3-5",
            "v8_1_3_5_germination_trim_active": False,
            "v8_1_3_6_germination_restored": True,
            "v8_1_3_6_germination_restore_reason": (
                "restore_natural_seed_breadth_after_"
                "recursive_pending_depth_repair"
            ),
            "v8_8_reasoning_anchor_supported": True,
            "v8_8_reasoning_anchor_present": bool(
                cleaned_reasoning_anchor
            ),
            "v8_8_reasoning_anchor_chars": len(
                cleaned_reasoning_anchor
            ),
            "v8_8_reasoning_anchor_read_mode": (
                "caller_supplied_fixed_anchor"
                if cleaned_reasoning_anchor
                else "not_supplied"
            ),
            "v8_8_seed_decomposition_operationally_shaped": bool(
                cleaned_reasoning_anchor
            ),
            "v8_8_seed_decomposition_identity_anchored": bool(
                cleaned_reasoning_anchor
            ),
            "v8_8_seed_decomposition_reads_trunk": False,
            "v8_8_seed_decomposition_uses_similarity_search": False,
        },
    )

    return _result(
        prompt_text=prompt_text,
        prompt_record=prompt_record,
        warning_flags=warnings,
        blocking_flags=blockers,
    )

def build_objective_interpretation_prompt(
    *,
    node: Any,
    parent_context: str = "",
    parent_node: Any = None,
    prior_synthesis: str = "",
    episodic_index: Optional[list[Any]] = None,
    child_contribution_index: Optional[list[dict[str, Any]]] = None,
    agent_cycle_index: int = 0,
    agent_last_assignment: str = "",
    agent_last_artifact_ref: str = "",
    child_nodes: Optional[list[Any]] = None,
    sibling_nodes: Optional[list[Any]] = None,
    include_domain_authority: bool = True,
    leaf_creation_available: bool = True,
    child_proposal_available: bool = False,
    artifact_type: str = "",
) -> CrankshaftPromptBuildResult:
    """
    Build the V5.45/V5.66 objective interpretation prompt.

    V6.15 replaces the accumulated wake-context patch stack with a clean
    WHO I AM / WHAT EXISTS / MY PURPOSE / AVAILABLE ACTIONS / MY TASK
    structure while preserving parser-facing output markers.
    """

    blockers = _common_blockers(node)
    cleaned_context = _clean_text(parent_context)
    cleaned_prior = _clean_text(prior_synthesis)
    cleaned_artifact_type = _clean_text(artifact_type)
    episodic_lines = _episodic_index_lines(episodic_index)
    trusted_child_contributions = _trusted_child_contribution_records(
        child_contribution_index
    )
    child_nodes = list(child_nodes or [])
    sibling_nodes = list(sibling_nodes or [])
    node_depth = _node_depth(node)
    node_label = _node_label(node)
    parent_label = _parent_node_label(parent_node)
    responsibility = _node_description(node) or node_label
    is_root_node = _is_root_like_authority_node(node, parent_node)
    scope_note = (
        ""
        if is_root_node
        else _scope_note_for_depth(node_depth)
    )
    purpose_artifact = cleaned_artifact_type or "a synthesis of my domain"

    coverage_lines: list[str] = []

    if child_nodes:
        coverage_lines = _coverage_map_lines(
            child_nodes,
            episodic_index,
            child_contribution_index,
        )

    sibling_lines = _sibling_awareness_lines(
        sibling_nodes=sibling_nodes,
        child_contribution_index=child_contribution_index,
        parent_label=parent_label,
    )

    child_exists_lines: list[str]

    if coverage_lines:
        child_exists_lines = coverage_lines
    else:
        child_exists_lines = ["[none]"]

    prior_cycle_lines: list[str]

    if episodic_lines:
        prior_cycle_lines = episodic_lines
    else:
        prior_cycle_lines = ["[none]"]

    accumulated_lines: list[str]

    if cleaned_prior:
        accumulated_lines = [cleaned_prior]
    else:
        accumulated_lines = ["[nothing yet]"]

    prompt_lines = [
        "You are a reasoning agent within an objective hierarchy. /no_think",
        "Respond with exactly one section: INTERPRETATION: [your analysis]",
        "",
        "=== WHO I AM ===",
        f"Agent: {node_label}",
        f"Depth: {node_depth}",
        f"Responsibility: {responsibility}",
        f"Serving: {parent_label}",
        "",
        "=== WHAT EXISTS ===",
        "",
        *sibling_lines,
        "",
        "My children:",
        *child_exists_lines,
        "",
        "Prior cycles:",
        *prior_cycle_lines,
        "",
        "What I have accumulated:",
        *accumulated_lines,
        "",
        "=== MY PURPOSE ===",
        f"I am gathering material to produce: {purpose_artifact}",
        "What I produce flows upward to: my parent",
        scope_note,
        "",
        "=== AVAILABLE ACTIONS ===",
        f"leaf_creation_available: {str(bool(leaf_creation_available)).lower()}",
        f"child_proposal_available: {str(bool(child_proposal_available)).lower()}",
        "",
        "=== MY TASK ===",
        f"Objective: {responsibility}",
        f"What my parent needs from me: {cleaned_context or '[no specific directive provided]'}",
        "",
        "Reason about your state above before responding.",
        "",
        "INTERPRETATION: [your analysis of this objective — what it means, what work it needs, what action to take next]",
    ]

    prompt_text = "\n".join(prompt_lines)

    prompt_record = _record(
        prompt_type=CRANKSHAFT_PROMPT_TYPE_OBJECTIVE_INTERPRETATION,
        node=node,
        parent_node=parent_node,
        parent_context=cleaned_context,
        child_nodes=child_nodes,
        expected_output_section=CRANKSHAFT_PROMPT_SECTION_INTERPRETATION,
        structured_output_required=True,
        thinking_mode_disabled=True,
        prompt_text=prompt_text,
        blocking_flags=blockers,
        metadata={
            "v5_63_1_prior_synthesis_supported": True,
            "v5_63_1_prior_synthesis_included": bool(cleaned_prior),
            "v5_64_accumulated_output_supported": True,
            "v5_64_accumulated_output_included": bool(cleaned_prior),
            "v5_66_wake_context_packet_supported": True,
            "v5_66_wake_context_packet_included": True,
            "v5_66_accumulated_output_in_wake_context": bool(cleaned_prior),
            "v5_70_domain_authority_supported": True,
            "v5_70_domain_authority_included": False,
            "v5_70_node_is_leaf": not bool(child_nodes),
            "v5_70_node_is_root": _is_root_like_authority_node(node, parent_node),
            "v5_70_node_is_middle": (
                bool(child_nodes)
                and not _is_root_like_authority_node(node, parent_node)
            ),
            "v5_68_pre_a_episodic_index_supported": True,
            "v5_68_pre_a_episodic_index_included": bool(episodic_lines),
            "v5_68_pre_a_episodic_index_count": len(episodic_lines),
            "v5_72_1_coverage_map_supported": True,
            "v5_72_1_coverage_map_included": bool(coverage_lines),
            "v5_72_1_child_count_in_coverage_map": len(child_nodes),
            "v5_73_child_contribution_index_supported": True,
            "v5_73_child_contribution_index_used": bool(trusted_child_contributions),
            "v5_73_child_contribution_count": len(trusted_child_contributions),
            "v5_73_coverage_map_truthful": bool(trusted_child_contributions),
            "v6_6_coverage_map_existence_aware": True,
            "v6_4_leaf_creation_available": bool(leaf_creation_available),
            "v6_4_child_proposal_available": bool(child_proposal_available),
            "v6_4_available_actions_injected": True,
            "v6_7_2_root_organic_available_actions_injected": bool(
                _is_root_like_authority_node(node, parent_node)
                and child_proposal_available
            ),
            "v6_7_2_organic_sibling_expansion_policy": False,
            "v6_9_coverage_map_routing_instructions_removed": True,
            "v6_9_td_002_closed": True,
            "v6_10_prompt_bias_removed": True,
            "v6_10_behavioral_directives_stripped": True,
            "v6_15_prompt_redesign": True,
            "v6_15_sibling_awareness_included": bool(sibling_nodes),
            "v6_15_sibling_count": len(sibling_nodes),
            "v6_15_purpose_statement_included": True,
            "v6_15_parent_need_reframe": True,
            "v6_15_redundancies_removed": 4,
            "agent_cycle_index": agent_cycle_index,
            "agent_last_assignment_present": bool(_clean_text(agent_last_assignment)),
            "agent_last_artifact_ref_present": bool(_clean_text(agent_last_artifact_ref)),
            "child_node_count": len(child_nodes),
        },
    )

    return _result(
        prompt_text=prompt_text,
        prompt_record=prompt_record,
        blocking_flags=blockers,
    )

def build_child_proposal_prompt(
    *,
    node: Any,
    interpretation: str,
    child_nodes: list[Any],
    parent_context: str = "",
    parent_node: Any = None,
    prior_synthesis: str = "",
    spread_eligible: bool = False,
    spread_decision_scaffold: bool = True,
    episodic_index: Optional[list[Any]] = None,
    child_contribution_index: Optional[list[dict[str, Any]]] = None,
    child_proposal_available: bool = False,
) -> CrankshaftPromptBuildResult:
    """
    Build the V5.45/V5.59/V5.68 child proposal prompt.

    V6.15 simplifies the proposal prompt so routing follows the agent's
    immediately prior interpretation and factual branch state.
    """

    blockers = _common_blockers(node)
    warnings: list[str] = []

    cleaned_context = _clean_text(parent_context)
    cleaned_interpretation = _clean_text(interpretation)
    cleaned_prior = _clean_text(prior_synthesis)
    episodic_lines = _episodic_index_lines(episodic_index)
    trusted_child_contributions = _trusted_child_contribution_records(
        child_contribution_index
    )
    coverage_lines: list[str] = []

    if not cleaned_interpretation:
        blockers.append("missing_objective_interpretation")

    child_nodes = list(child_nodes or [])
    v6_20_unvisited_count = _v6_20_unvisited_child_count(
        child_nodes,
        child_contribution_index,
    )
    v6_20_multi_child_sequential_default = bool(
        spread_eligible and v6_20_unvisited_count > 1
    )

    if not child_nodes and not child_proposal_available:
        warnings.append("missing_child_nodes_for_proposal")

    if child_nodes:
        coverage_lines = _coverage_map_lines(
            child_nodes,
            episodic_index,
            child_contribution_index,
        )

    children_state_lines = coverage_lines or ["[no children yet]"]
    prior_cycle_lines = episodic_lines or ["[none]"]
    accumulated_lines = [cleaned_prior] if cleaned_prior else ["[nothing yet]"]

    proposal_lines = [
        "=== ROUTING CONTEXT === /no_think",
        f"Agent: {_node_label(node)}",
        f"Serving: {_parent_node_label(parent_node)}",
        f"What {_parent_node_label(parent_node)} needs from me: {cleaned_context or '[no specific directive provided]'}",
        "",
        f"My interpretation: {cleaned_interpretation or '[missing interpretation]'}",
        "",
        "=== WHAT EXISTS ===",
        "",
        "My children:",
        *children_state_lines,
        "",
        "Prior cycles:",
        *prior_cycle_lines,
        "",
        "What I have accumulated:",
        *accumulated_lines,
    ]

    if child_proposal_available:
        proposal_lines.extend(
            [
                "",
                "=== ORGANIC GROWTH ===",
                "You may propose a new child domain when no existing child covers the needed decomposition.",
                "Use this format instead of TARGET/PROPOSAL when creating a child:",
                "PROPOSE_CHILD: [label]",
                "CHILD_DESCRIPTION: [one sentence — what this child domain is responsible for]",
                "CHILD_REASON: [why this decomposition serves your objective]",
            ]
        )

    v6_20_sequential_instruction_lines: list[str] = []

    if v6_20_multi_child_sequential_default:
        v6_20_sequential_instruction_lines.extend(
            [
                "",
                "Route to ALL children that need this directive using sequential mode.",
                "List each as a separate TARGET line. ROUTING_MODE: sequential",
            ]
        )

    proposal_lines.extend(
        [
            "",
            "Route the next question to the child best positioned to address",
            "what is still missing. If no child covers it and growth is available,",
            "propose a new child domain.",
            *v6_20_sequential_instruction_lines,
            "",
            "TARGET: [child node label]",
            "PROPOSAL: [the specific question or task for that child]",
            "ROUTING_REASON: [why this child and this question]",
            "ARTIFACT_TYPE: [optional — what format the leaf should produce]",
        ]
    )

    if v6_20_multi_child_sequential_default:
        proposal_lines.extend(
            [
                "",
                (
                    "ROUTING_MODE: sequential   "
                    "(use this when routing to multiple children — sequential "
                    "means each child receives prior results as context before running)"
                ),
            ]
        )

    prompt_text = "\n".join(proposal_lines)

    prompt_record = _record(
        prompt_type=CRANKSHAFT_PROMPT_TYPE_CHILD_PROPOSAL,
        node=node,
        parent_node=parent_node,
        parent_context=cleaned_context,
        objective_interpretation=cleaned_interpretation,
        child_nodes=child_nodes,
        expected_output_section=CRANKSHAFT_PROMPT_SECTION_PROPOSAL,
        structured_output_required=True,
        thinking_mode_disabled=True,
        prompt_text=prompt_text,
        warning_flags=warnings,
        blocking_flags=blockers,
        metadata={
            "v5_59_routing_intelligence_prompt": True,
            "requires_target_line": True,
            "v5_64_accumulated_output_supported": True,
            "v5_64_accumulated_output_included": bool(cleaned_prior),
            "v5_68_spread_eligible": bool(spread_eligible),
            "v5_68_spread_mode": (
                "sequential"
                if spread_eligible
                else ""
            ),
            "v5_68_multi_target_prompt_supported": True,
            "v5_68_4_spread_pressure_removed": True,
            "v5_68_4_autonomous_spread_decision": True,
            "v5_69_spread_decision_scaffold": True,
            "v5_69_spread_decision_scaffold_included": bool(
                spread_eligible and spread_decision_scaffold
            ),
            "v5_72_independence_question_added": bool(
                spread_eligible and spread_decision_scaffold
            ),
            "v5_72_parallel_routing_eligible": bool(spread_eligible),
            "v5_68_episodic_index_available_for_proposal": bool(episodic_lines),
            "v5_68_episodic_index_count_for_proposal": len(episodic_lines),
            "v5_72_1_coverage_map_supported": True,
            "v5_72_1_coverage_map_included": bool(coverage_lines),
            "v5_72_1_child_count_in_coverage_map": len(child_nodes),
            "v5_73_child_contribution_index_supported": True,
            "v5_73_child_contribution_index_used": bool(trusted_child_contributions),
            "v5_73_child_contribution_count": len(trusted_child_contributions),
            "v5_73_coverage_map_truthful": bool(trusted_child_contributions),
            "v6_6_coverage_map_existence_aware": True,
            "v6_3_artifact_type_field_in_prompt": True,
            "v6_5_child_proposal_available": bool(child_proposal_available),
            "v6_5_organic_growth_proposal_block_injected": bool(
                child_proposal_available
            ),
            "v6_7_2_organic_sibling_expansion_prompt": bool(
                child_proposal_available
            ),
            "v6_9_coverage_map_routing_instructions_removed": True,
            "v6_9_td_002_closed": True,
            "v6_10_prompt_bias_removed": True,
            "v6_10_behavioral_directives_stripped": True,
            "v6_15_child_proposal_prompt_redesign": True,
            "v6_20_sequential_default_signal": bool(
                v6_20_multi_child_sequential_default
            ),
            "v6_20_unvisited_child_count": v6_20_unvisited_count,
            "v6_20_routing_mode_line_included": bool(
                v6_20_multi_child_sequential_default
            ),
        },
    )

    return _result(
        prompt_text=prompt_text,
        prompt_record=prompt_record,
        warning_flags=warnings,
        blocking_flags=blockers,
    )

def _v7_8_synthesis_packet_commitments(
    synthesis_packet: Any,
    packet_key: str,
) -> list[dict[str, str]]:
    if not isinstance(synthesis_packet, dict):
        return []

    commitments: list[dict[str, str]] = []

    for raw_commitment in list(synthesis_packet.get(packet_key, []) or []):
        if not isinstance(raw_commitment, dict):
            continue

        text = _clean_text(
            raw_commitment.get("text")
            or raw_commitment.get("full_text")
            or raw_commitment.get("text_snippet")
            or ""
        )

        if not text:
            continue

        node_key = _clean_text(raw_commitment.get("node_key", ""))
        node_label = _clean_text(
            raw_commitment.get("node_label")
            or raw_commitment.get("label")
            or node_key
        )

        commitments.append(
            {
                "node_key": node_key,
                "node_label": node_label,
                "text": text,
            }
        )

    return commitments


def _v7_8_synthesis_packet_block_lines(
    *,
    child_commitments: list[dict[str, str]],
    sibling_commitments: list[dict[str, str]],
) -> list[str]:
    lines: list[str] = []

    if child_commitments:
        lines.extend(
            [
                "",
                "=== FULL REASONING FROM YOUR CHILDREN ===",
                "The complete reasoning each of your children produced. Reconcile",
                "these into a synthesis that moves together. Resolve tensions",
                "between them. This is your task: unify your children's work.",
                "",
            ]
        )

        for commitment in child_commitments:
            label = _human_readable_label(
                _clean_text(commitment.get("node_label", ""))
                or _clean_text(commitment.get("node_key", ""))
                or "child"
            )
            lines.append(f"Child reasoning — {label}:")
            lines.append(_clean_text(commitment.get("text", "")))
            lines.append("")

        lines.append("=== END CHILDREN REASONING ===")

    if sibling_commitments:
        lines.extend(
            [
                "",
                "=== ESTABLISHED REASONING FROM RELATED WORK ===",
                "Reasoning established by parallel domains at your level. Stay",
                "consistent with the facts and decisions here. Do not contradict",
                "them. This is context for consistency, not material to reconcile.",
                "",
            ]
        )

        for commitment in sibling_commitments:
            label = _human_readable_label(
                _clean_text(commitment.get("node_label", ""))
                or _clean_text(commitment.get("node_key", ""))
                or "related"
            )
            lines.append(f"Related reasoning — {label}:")
            lines.append(_clean_text(commitment.get("text", "")))
            lines.append("")

        lines.append("=== END RELATED REASONING ===")

    return lines

def _v8_13_canon_candidate_packet_details(
    canon_fact_packet: Any,
) -> dict[str, Any]:
    """
    Validate and normalize one V8.13 synthesis-call
    candidate packet.

    Real commitment ids remain in private prompt-record
    metadata for audit and runtime resolution. Model-visible
    text receives aliases, child labels, and fact text only.
    """
    if canon_fact_packet is None:
        return {
            "declared": False,
            "candidates": [],
            "candidate_count": 0,
            "total_candidate_chars": 0,
            "parent_node_key": "",
            "parent_depth": 0,
            "alias_to_commitment_id": {},
            "scope_node_keys": [],
            "warning_flags": [],
            "blocking_flags": [],
        }

    if (
        hasattr(canon_fact_packet, "to_dict")
        and callable(canon_fact_packet.to_dict)
    ):
        packet = canon_fact_packet.to_dict()
    elif isinstance(canon_fact_packet, dict):
        packet = dict(canon_fact_packet)
    else:
        return {
            "declared": True,
            "candidates": [],
            "candidate_count": 0,
            "total_candidate_chars": 0,
            "parent_node_key": "",
            "parent_depth": 0,
            "alias_to_commitment_id": {},
            "scope_node_keys": [],
            "warning_flags": [],
            "blocking_flags": [
                "v8_13_invalid_canon_candidate_packet"
            ],
        }

    warning_flags = [
        _clean_text(flag)
        for flag in list(
            packet.get("warning_flags", [])
            or []
        )
        if _clean_text(flag)
    ]
    blocking_flags = [
        _clean_text(flag)
        for flag in list(
            packet.get("blocking_flags", [])
            or []
        )
        if _clean_text(flag)
    ]

    if packet.get("built", True) is not True:
        blocking_flags.append(
            "v8_13_canon_candidate_packet_not_built"
        )

    if (
        packet.get(
            "reads_direct_children_only",
            True,
        )
        is not True
    ):
        blocking_flags.append(
            "v8_13_canon_candidate_packet_not_direct_child_only"
        )

    if packet.get(
        "sibling_fact_channel_used",
        False,
    ):
        blocking_flags.append(
            "v8_13_sibling_fact_channel_forbidden"
        )

    if packet.get(
        "uses_similarity_search",
        False,
    ):
        blocking_flags.append(
            "v8_13_canon_similarity_search_forbidden"
        )

    if packet.get(
        "uses_embeddings",
        False,
    ):
        blocking_flags.append(
            "v8_13_canon_embeddings_forbidden"
        )

    candidates: list[dict[str, Any]] = []
    seen_aliases: set[str] = set()
    seen_commitment_ids: set[str] = set()

    for index, raw_candidate in enumerate(
        list(packet.get("candidates", []) or []),
        start=1,
    ):
        if not isinstance(raw_candidate, dict):
            blocking_flags.append(
                "v8_13_invalid_canon_candidate_record"
            )
            continue

        alias = _clean_text(
            raw_candidate.get("alias", "")
        ).upper()
        expected_alias = f"F{index}"
        commitment_id = _clean_text(
            raw_candidate.get(
                "commitment_id",
                "",
            )
        )
        child_node_key = _clean_text(
            raw_candidate.get(
                "child_node_key",
                "",
            )
        )
        child_label = _clean_text(
            raw_candidate.get(
                "child_label",
                "",
            )
        ) or child_node_key
        fact_text = _clean_text(
            raw_candidate.get(
                "fact_text",
                "",
            )
        )

        if alias != expected_alias:
            blocking_flags.append(
                "v8_13_nonsequential_canon_alias:"
                f"{alias or '[missing]'}:"
                f"expected_{expected_alias}"
            )

        if alias in seen_aliases:
            blocking_flags.append(
                "v8_13_duplicate_canon_alias:"
                f"{alias}"
            )

        if not commitment_id:
            blocking_flags.append(
                "v8_13_candidate_missing_commitment_id:"
                f"{expected_alias}"
            )

        if (
            commitment_id
            and commitment_id in seen_commitment_ids
        ):
            blocking_flags.append(
                "v8_13_duplicate_candidate_commitment_id:"
                f"{commitment_id}"
            )

        if not child_node_key:
            blocking_flags.append(
                "v8_13_candidate_missing_child_node_key:"
                f"{expected_alias}"
            )

        if not fact_text:
            blocking_flags.append(
                "v8_13_candidate_missing_fact_text:"
                f"{expected_alias}"
            )

        if alias:
            seen_aliases.add(alias)

        if commitment_id:
            seen_commitment_ids.add(commitment_id)

        candidates.append(
            {
                "alias": alias or expected_alias,
                "commitment_id": commitment_id,
                "child_node_key": child_node_key,
                "child_label": (
                    child_label
                    or child_node_key
                    or "Child"
                ),
                "fact_text": fact_text,
                "depth": _safe_int(
                    raw_candidate.get("depth", 0),
                    fallback=0,
                ),
                "cycle": _safe_int(
                    raw_candidate.get("cycle", 0),
                    fallback=0,
                ),
            }
        )

    declared_count = _safe_int(
        packet.get(
            "candidate_count",
            len(candidates),
        ),
        fallback=len(candidates),
    )
    actual_chars = sum(
        len(candidate["fact_text"])
        for candidate in candidates
    )
    declared_chars = _safe_int(
        packet.get(
            "total_candidate_chars",
            actual_chars,
        ),
        fallback=actual_chars,
    )

    if declared_count != len(candidates):
        blocking_flags.append(
            "v8_13_candidate_count_mismatch"
        )

    if declared_chars != actual_chars:
        blocking_flags.append(
            "v8_13_candidate_char_count_mismatch"
        )

    alias_to_commitment_id = {
        _clean_text(alias).upper(): _clean_text(
            commitment_id
        )
        for alias, commitment_id in dict(
            packet.get(
                "alias_to_commitment_id",
                {},
            )
            or {}
        ).items()
        if _clean_text(alias)
    }
    expected_alias_map = {
        candidate["alias"]: candidate[
            "commitment_id"
        ]
        for candidate in candidates
    }

    if alias_to_commitment_id != expected_alias_map:
        blocking_flags.append(
            "v8_13_alias_commitment_map_mismatch"
        )

    return {
        "declared": True,
        "candidates": candidates,
        "candidate_count": len(candidates),
        "total_candidate_chars": actual_chars,
        "parent_node_key": _clean_text(
            packet.get(
                "parent_node_key",
                "",
            )
        ),
        "parent_depth": _safe_int(
            packet.get("parent_depth", 0),
            fallback=0,
        ),
        "alias_to_commitment_id": (
            alias_to_commitment_id
        ),
        "scope_node_keys": [
            _clean_text(node_key)
            for node_key in list(
                packet.get(
                    "scope_node_keys",
                    [],
                )
                or []
            )
            if _clean_text(node_key)
        ],
        "warning_flags": warning_flags,
        "blocking_flags": blocking_flags,
    }


def _v8_13_canon_candidate_block_lines(
    candidates: list[dict[str, Any]],
) -> list[str]:
    if not candidates:
        return []

    lines = [
        "",
        "=== CANDIDATE FACTS FROM CHILDREN ===",
    ]

    for candidate in candidates:
        alias = _clean_text(
            candidate.get("alias", "")
        )
        child_label = _human_readable_label(
            candidate.get("child_label", "")
        ) or "Child"
        fact_text = _clean_text(
            candidate.get("fact_text", "")
        )

        lines.append(
            f"[{alias}] (child: {child_label}) "
            f"{fact_text}"
        )

    lines.extend(
        [
            "=== END CANDIDATE FACTS ===",
            "",
            "Reconcile these the way you reconcile their reasoning.",
            "Every candidate must be assigned to exactly one",
            "reconciliation record below. An alias may repeat inside",
            "that one record only where the required grammar names",
            "both the winning source and its supersession set.",
            "",
            "If a fact is correct as written and nothing conflicts",
            "with it, carry it without restating its text.",
            "",
            "If several facts conflict and one candidate is already",
            "correct as written, keep that candidate verbatim and",
            "name every candidate the resolution replaces.",
            "",
            "Only write new wording when genuine reconciliation",
            "requires it. A newly worded fact must cite at least one",
            "source alias, and every source alias must also appear",
            "in that record's SUPERSEDES list.",
            "",
            "Do not invent a fact without source aliases.",
            "Do not output commitment ids, node ids, database keys,",
            "or any identifier other than the F-number aliases shown",
            "above.",
            "Prefer CARRY and RESOLVE. Rewrite only when necessary.",
        ]
    )

    return lines


def _v8_13_reconciled_fact_output_lines(
    candidates: list[dict[str, Any]],
) -> list[str]:
    if not candidates:
        return []

    return [
        "",
        "After your SYNTHESIS, output this required section:",
        "RECONCILED_FACTS:",
        "",
        "For an unchanged fact:",
        "CARRY: F1",
        "",
        "For a conflict where one candidate is already correct:",
        "RESOLVE: F1",
        "SUPERSEDES: F1, F2",
        "",
        "Only when new wording is genuinely required:",
        "FACT: [reconciled concrete fact]",
        "SOURCE_IDS: F2, F3",
        "SUPERSEDES: F2, F3, F4",
        "",
        "Repeat complete records as needed until every candidate",
        "alias has been accounted for. Output no other line types",
        "inside RECONCILED_FACTS.",
    ]


def build_answer_synthesis_prompt(
    *,
    node: Any,
    objective_interpretation: str,
    child_results: list[Any],
    parent_node: Any = None,
    accumulated_output: str = "",
    is_middle_node: bool = False,
    is_root: bool = False,
    domain_label: str = "",
    parallel_coherence_review: str = "",
    child_nodes: Optional[list[Any]] = None,
    child_contribution_index: Optional[list[dict[str, Any]]] = None,
    synthesis_packet: Any = None,
    canon_fact_packet: Any = None,
    organic_growth_active: bool = False,
) -> CrankshaftPromptBuildResult:
    """
    Build the V5.45/V5.67/V5.70 answer synthesis prompt.

    V5.67 makes synthesis continuity-aware by showing accumulated task output
    before the newly received child/leaf results.

    V5.70 Part B asks middle nodes to state domain judgment before
    synthesizing uphill, without adding a new runtime step type.

    V5.71 can inject a consumed parallel coherence review judgment before
    parallel child results are synthesized uphill.

    V5.74 adds trusted child coverage to root synthesis completion semantics.
    """

    blockers = _common_blockers(node)
    warnings: list[str] = []

    cleaned_interpretation = _clean_text(objective_interpretation)
    cleaned_accumulated_output = _clean_text(accumulated_output)
    cleaned_parallel_coherence_review = _clean_text(parallel_coherence_review)
    child_nodes = list(child_nodes or [])
    child_contribution_index = list(child_contribution_index or [])
    prompt_visible_label = _node_prompt_label(node)
    parent_prompt_visible_label = _parent_node_prompt_label(parent_node)
    v7_8_child_commitments = _v7_8_synthesis_packet_commitments(
        synthesis_packet,
        "children_commitments",
    )
    v7_8_sibling_commitments = _v7_8_synthesis_packet_commitments(
        synthesis_packet,
        "sibling_commitments",
    )
    v7_8_synthesis_packet_lines = _v7_8_synthesis_packet_block_lines(
        child_commitments=v7_8_child_commitments,
        sibling_commitments=v7_8_sibling_commitments,
    )
    v8_13_canon_details = (
        _v8_13_canon_candidate_packet_details(
            canon_fact_packet
        )
    )
    v8_13_canon_candidates = list(
        v8_13_canon_details.get(
            "candidates",
            [],
        )
        or []
    )
    v8_13_canon_block_lines = (
        _v8_13_canon_candidate_block_lines(
            v8_13_canon_candidates
        )
    )
    blockers.extend(
        list(
            v8_13_canon_details.get(
                "blocking_flags",
                [],
            )
            or []
        )
    )
    warnings.extend(
        list(
            v8_13_canon_details.get(
                "warning_flags",
                [],
            )
            or []
        )
    )
    root_coverage_lines: list[str] = []

    if not cleaned_interpretation:
        blockers.append("missing_objective_interpretation")

    child_result_lines = _child_result_lines(child_results)

    if not child_result_lines:
        blockers.append("missing_child_results_for_synthesis")

    result_section_lines: list[str] = []

    if cleaned_accumulated_output:
        result_section_lines.extend(
            [
                "WHAT EXISTS IN THIS BRANCH:",
                cleaned_accumulated_output,
                "",
            ]
        )

    if is_root:
        root_coverage_lines = _coverage_map_lines(
            child_nodes=child_nodes,
            episodic_index=None,
            child_contribution_index=child_contribution_index,
        )

        if root_coverage_lines:
            result_section_lines.extend(
                [
                    "",
                    *root_coverage_lines,
                    "",
                ]
            )

    if v7_8_synthesis_packet_lines:
        result_section_lines.extend(
            [
                *v7_8_synthesis_packet_lines,
                "",
            ]
        )

    if v8_13_canon_block_lines:
        result_section_lines.extend(
            [
                *v8_13_canon_block_lines,
                "",
            ]
        )

    if cleaned_parallel_coherence_review:
        result_section_lines.extend(
            [
                "COHERENCE REVIEW JUDGMENT:",
                cleaned_parallel_coherence_review,
                "",
                "PARALLEL CHILD RESULTS:",
            ]
        )
    elif cleaned_accumulated_output:
        result_section_lines.append("WHAT JUST ARRIVED FROM BELOW:")
    else:
        result_section_lines.append("WHAT JUST ARRIVED FROM BELOW:")

    result_section_lines.append(
        "\n".join(child_result_lines) if child_result_lines else "[no child results provided]"
    )

    response_format_lines = [
        "",
        *V8_1_2_NO_SELF_HEADING_INSTRUCTION_LINES,
        "",
    ]

    if is_middle_node:
        response_format_lines.extend(
            [
                "Before synthesizing, state your local integration judgment.",
                "Before synthesizing, state your domain judgment:",
                "— What do these child results mean for your domain specifically?",
                "— Is there anything your children produced that conflicts, needs clarification, or is outside scope?",
                "— What does your domain authority add beyond what your children said?",
                "",
                "Respond in exactly this format:",
                "JUDGMENT: [your domain assessment — 1-3 sentences]",
                "SYNTHESIS: [your integrated answer using child results and your judgment]",
            ]
        )
    else:
        response_format_lines.extend(
            [
                "Respond in exactly this format:",
                "SYNTHESIS: [a coherent answer to your objective using the child and leaf results]",
            ]
        )

    response_format_lines.extend(
        _v8_13_reconciled_fact_output_lines(
            v8_13_canon_candidates
        )
    )

    # V6.9.1: Suppress completion evaluation during organic growth runs.
    # Organic trees never complete by coverage — they mature into production.
    # Completion redesign is deferred to V9 production system boundary.
    if is_root and not organic_growth_active:
        response_format_lines.extend(
            [
                "",
                "After writing your SYNTHESIS, evaluate whether the work so far",
                "represents a complete and satisfying deliverable for the root objective.",
                "",
                "COMPLETE: YES is only appropriate when ALL of the following are true:",
                "1. At least two distinct child domains have contributed to the",
                "   accumulated output.",
            "2. All child domains have contribution records — the CHILD COVERAGE block above shows no",
            "   domains marked NOT YET ADDRESSED. There is no optional-domain exception. If any child",
            "   is NOT YET ADDRESSED, the answer is COMPLETE: NO regardless of whether that domain",
            "   seems optional for this particular objective. Coverage must be complete.",
                "3. The accumulated output coherently addresses the root objective,",
                "   not just one partial aspect of it.",
                "",
                "If any of the above conditions is not met, respond COMPLETE: NO.",
                "Signaling COMPLETE: YES prematurely stops the run before all required",
                "child domains have contributed.",
                "",
                "Add after your SYNTHESIS:",
                "COMPLETE: YES or NO",
                "COMPLETION_REASON: [one sentence — which conditions are met or unmet,",
                "referencing specific child domains by name]",
            ]
        )

    prompt_text = "\n".join(
        [
            "You are a reasoning agent within an objective hierarchy. /no_think",
            "",
            f"Your objective: {prompt_visible_label}",
            f"Your parent objective: {parent_prompt_visible_label}",
            f"Your interpretation of your objective: {cleaned_interpretation}",
            "",
            *result_section_lines,
            *response_format_lines,
        ]
    )

    prompt_record = _record(
        prompt_type=CRANKSHAFT_PROMPT_TYPE_ANSWER_SYNTHESIS,
        node=node,
        parent_node=parent_node,
        objective_interpretation=cleaned_interpretation,
        child_nodes=child_nodes,
        child_results=list(child_results or []),
        expected_output_section=CRANKSHAFT_PROMPT_SECTION_SYNTHESIS,
        structured_output_required=True,
        thinking_mode_disabled=True,
        prompt_text=prompt_text,
        warning_flags=warnings,
        blocking_flags=blockers,
        prompt_visible_label=prompt_visible_label,
        metadata={
            "v5_67_continuity_aware_synthesis": True,
            "v5_67_accumulated_output_included": bool(cleaned_accumulated_output),
            "v5_70_post_child_judgment": bool(is_middle_node),
            "v5_70_domain_label": domain_label or _node_label(node),
            "v5_71_parallel_coherence_review_supported": True,
            "v5_71_parallel_coherence_review_included": bool(
                cleaned_parallel_coherence_review
            ),
            "v5_72_completion_evaluation": bool(is_root),
            "v5_72_1_completion_threshold_tightened": bool(is_root),
            "v5_74_completion_semantics_updated": bool(is_root),
            "v5_74_coverage_signal_used": bool(is_root and root_coverage_lines),
            "v5_74_child_contribution_count_at_synthesis": len(
                child_contribution_index
            ),
            "v6_9_1_organic_growth_active": bool(organic_growth_active),
            "v6_9_1_completion_suppressed": bool(
                is_root and organic_growth_active
            ),
            "v8_1_2_no_self_heading_instruction": True,
            "v7_8_synthesis_packet_supported": True,
            "v7_8_children_block_included": bool(v7_8_child_commitments),
            "v7_8_siblings_block_included": bool(v7_8_sibling_commitments),
            "v7_8_children_count": len(v7_8_child_commitments),
            "v7_8_siblings_count": len(v7_8_sibling_commitments),
            "v8_13_canon_candidate_packet_supported": True,
            "v8_13_canon_candidate_packet_declared": bool(
                v8_13_canon_details.get(
                    "declared",
                    False,
                )
            ),
            "v8_13_canon_candidate_block_included": bool(
                v8_13_canon_candidates
            ),
            "v8_13_canon_candidate_count": int(
                v8_13_canon_details.get(
                    "candidate_count",
                    0,
                )
                or 0
            ),
            "v8_13_canon_candidate_chars": int(
                v8_13_canon_details.get(
                    "total_candidate_chars",
                    0,
                )
                or 0
            ),
            "v8_13_canon_candidate_parent_node_key": (
                v8_13_canon_details.get(
                    "parent_node_key",
                    "",
                )
            ),
            "v8_13_canon_candidate_parent_depth": int(
                v8_13_canon_details.get(
                    "parent_depth",
                    0,
                )
                or 0
            ),
            "v8_13_canon_alias_to_commitment_id": dict(
                v8_13_canon_details.get(
                    "alias_to_commitment_id",
                    {},
                )
                or {}
            ),
            "v8_13_canon_scope_node_keys": list(
                v8_13_canon_details.get(
                    "scope_node_keys",
                    [],
                )
                or []
            ),
            "v8_13_canon_direct_children_only": True,
            "v8_13_canon_sibling_fact_channel_used": False,
            "v8_13_canon_uses_similarity_search": False,
            "v8_13_canon_uses_embeddings": False,
            "v8_13_real_commitment_ids_model_visible": False,
        },
    )

    return _result(
        prompt_text=prompt_text,
        prompt_record=prompt_record,
        warning_flags=warnings,
        blocking_flags=blockers,
    )

def build_compound_artifact_prompt(
    *,
    node: Any,
    parent_node: Any = None,
    prior_compound_artifact: str = "",
    new_child_result: str = "",
    child_label: str = "",
    distillation_cap: int = 800,
) -> CrankshaftPromptBuildResult:
    """
    Build a V5.68 compound artifact prompt.

    The compound artifact integrates a new child result into the current
    spread-cycle artifact. It must distill rather than concatenate, because
    this text becomes context for the next sequential child and may also be
    used for uphill synthesis.
    """

    blockers = _common_blockers(node)
    warnings: list[str] = []

    cleaned_prior = _clean_text(prior_compound_artifact)
    cleaned_child_result = _clean_text(new_child_result)
    cleaned_child_label = _clean_text(child_label)
    safe_cap = max(1, int(distillation_cap or 800))

    if not cleaned_child_result:
        blockers.append("missing_child_result_for_compound_artifact")

    prompt_lines = [
        "You are integrating child results for a parent agent. /no_think",
        "",
        f"Parent objective: {_node_label(node)}",
        f"Parent of this objective: {_parent_node_label(parent_node)}",
        "",
    ]

    if cleaned_prior:
        prompt_lines.extend(
            [
                "WHAT HAS BEEN BUILT SO FAR:",
                cleaned_prior,
                "",
            ]
        )

    prompt_lines.extend(
        [
            f"NEW RESULT FROM {cleaned_child_label.upper() or 'CHILD'}:",
            cleaned_child_result or "[no child result provided]",
            "",
            "Integrate these into a single artifact that faithfully preserves",
            "the specific content from both — concrete details, decisions, and",
            "named elements matter.",
            "Do not replace specific content with general themes.",
            "If the new result introduces something concrete and specific,",
            "carry it forward exactly — do not abstract it away.",
            f"Your output must be no longer than {safe_cap} characters.",
            "Compress length, not specificity. Keep what is concrete, trim what repeats.",
            "Write only the integrated artifact text. No headers, no labels, no preamble.",
        ]
    )

    prompt_text = "\n".join(prompt_lines)

    prompt_record = _record(
        prompt_type=CRANKSHAFT_PROMPT_TYPE_COMPOUND_ARTIFACT,
        node=node,
        parent_node=parent_node,
        child_results=[
            {
                "node_label": cleaned_child_label or "Child",
                "summary": cleaned_child_result,
            }
        ],
        expected_output_section=CRANKSHAFT_PROMPT_SECTION_FULL_TEXT,
        structured_output_required=False,
        thinking_mode_disabled=True,
        prompt_text=prompt_text,
        warning_flags=warnings,
        blocking_flags=blockers,
        metadata={
            "v5_68_compound_artifact_prompt": True,
            "v5_68_4_fidelity_instruction_added": True,
            "distillation_cap": safe_cap,
            "child_label": cleaned_child_label,
            "prior_compound_artifact_len": len(cleaned_prior),
            "new_child_result_len": len(cleaned_child_result),
        },
    )

    return _result(
        prompt_text=prompt_text,
        prompt_record=prompt_record,
        warning_flags=warnings,
        blocking_flags=blockers,
    )

def build_coherence_review_prompt(
    *,
    node: Any,
    parent_node: Any = None,
    parallel_results_by_child: dict[str, str],
    domain_label: str = "",
) -> CrankshaftPromptBuildResult:
    """
    Build a V5.71 coherence review prompt.

    The parent reviews all parallel child results for consistency before
    synthesis. Conflicts are flagged for later correction-loop work, but do
    not block synthesis in V5.71.
    """
    blockers = _common_blockers(node)
    warnings: list[str] = []

    cleaned_results = {
        _clean_text(child_id): _clean_text(result_text)
        for child_id, result_text in dict(parallel_results_by_child or {}).items()
        if _clean_text(child_id) and _clean_text(result_text)
    }

    if not cleaned_results:
        blockers.append("missing_parallel_results_for_coherence_review")

    label = _clean_text(domain_label) or _node_label(node)
    prompt_visible_label = _node_prompt_label(node)
    parent_prompt_visible_label = _parent_node_prompt_label(parent_node)

    results_section: list[str] = []

    for child_id, result_text in cleaned_results.items():
        results_section.append(f"CHILD {child_id}:")
        results_section.append(result_text[:400])
        results_section.append("")

    prompt_lines = [
        "Review parallel child results for local coherence. /no_think",
        f"Objective under review: {prompt_visible_label}",
        f"Parent objective: {parent_prompt_visible_label}",
        "",
        "The following children completed their tasks in parallel:",
        "",
        *results_section,
        "Review these results for coherence within your domain.",
        "Check: do these results contradict each other?",
        "Check: does any result fall outside the scope of your domain?",
        "Check: are there gaps that none of the children addressed?",
        "",
        "Respond in exactly this format:",
        "COHERENCE: CONSISTENT or CONFLICTS_DETECTED",
        "CONFLICTS: [list any conflicts found, or NONE]",
        "GAPS: [list any gaps found, or NONE]",
        "JUDGMENT: [1-3 sentences on what the combined results establish for your domain]",
    ]

    prompt_text = "\n".join(prompt_lines)

    child_results = [
        {
            "node_label": child_id,
            "summary": result_text,
        }
        for child_id, result_text in cleaned_results.items()
    ]

    prompt_record = _record(
        prompt_type=CRANKSHAFT_PROMPT_TYPE_COHERENCE_REVIEW,
        node=node,
        parent_node=parent_node,
        child_results=child_results,
        expected_output_section=CRANKSHAFT_PROMPT_SECTION_FULL_TEXT,
        structured_output_required=True,
        thinking_mode_disabled=True,
        prompt_text=prompt_text,
        warning_flags=warnings,
        blocking_flags=blockers,
        prompt_visible_label=prompt_visible_label,
        metadata={
            "v5_71_coherence_review_prompt": True,
            "parallel_child_count": len(cleaned_results),
            "domain_label": label,
            "conflicts_flagged_not_resolved": True,
            "correction_loop_deferred_to_v5_73": True,
        },
    )

    return _result(
        prompt_text=prompt_text,
        prompt_record=prompt_record,
        warning_flags=warnings,
        blocking_flags=blockers,
    )

def validate_crankshaft_prompt_record(
    record: Optional[CrankshaftPromptRecord],
) -> list[str]:
    blockers: list[str] = []

    if record is None:
        return ["missing_crankshaft_prompt_record"]

    if record.version != CRANKSHAFT_AGENT_PROMPT_BUILDER_VERSION:
        blockers.append("invalid_prompt_record_version")

    if record.record_kind != CRANKSHAFT_PROMPT_RECORD_KIND:
        blockers.append("invalid_prompt_record_kind")

    if not _clean_text(record.prompt_type):
        blockers.append("missing_prompt_type")

    if not _clean_text(record.node_id):
        blockers.append("missing_prompt_record_node_id")

    if not _clean_text(record.node_label):
        blockers.append("missing_prompt_record_node_label")

    if not _clean_text(record.objective_label):
        blockers.append("missing_prompt_record_objective_label")

    if not _clean_text(record.prompt_visible_label):
        blockers.append("missing_prompt_record_prompt_visible_label")

    if not _clean_text(record.prompt_text):
        blockers.append("missing_prompt_record_prompt_text")

    if record.prompt_visible_label not in record.prompt_text:
        blockers.append("prompt_text_missing_exact_objective_label")

    if not _clean_text(record.expected_output_section):
        blockers.append("missing_expected_output_section")

    if record.calls_provider_bridge:
        blockers.append("prompt_builder_may_not_call_provider_bridge")

    if record.calls_live_provider:
        blockers.append("prompt_builder_may_not_call_live_provider")

    if record.parses_provider_output:
        blockers.append("prompt_builder_may_not_parse_provider_output")

    forbidden_true_flags = {
        "mutates_trusted_state": record.mutates_trusted_state,
        "mutates_runtime_topology": record.mutates_runtime_topology,
        "mutates_objective_tree_structure": record.mutates_objective_tree_structure,
        "creates_runtime_tasks": record.creates_runtime_tasks,
        "routes_or_controls_judgment": record.routes_or_controls_judgment,
        "organic_growth_enabled": record.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blockers.append(f"prompt_builder_may_not_{flag_name}")

    blockers.extend(record.blocking_flags)

    return blockers


def validate_crankshaft_prompt_build_result(
    result: Optional[CrankshaftPromptBuildResult],
) -> list[str]:
    blockers: list[str] = []

    if result is None:
        return ["missing_crankshaft_prompt_build_result"]

    if result.version != CRANKSHAFT_AGENT_PROMPT_BUILDER_VERSION:
        blockers.append("invalid_prompt_build_result_version")

    if result.result_kind != "crankshaft_prompt_build_result":
        blockers.append("invalid_prompt_build_result_kind")

    if result.built != (not result.blocking_flags):
        blockers.append("prompt_build_result_built_flag_mismatch")

    if not _clean_text(result.prompt_text):
        blockers.append("missing_prompt_build_result_prompt_text")

    blockers.extend(validate_crankshaft_prompt_record(result.prompt_record))
    blockers.extend(result.blocking_flags)

    return blockers