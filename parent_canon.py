from __future__ import annotations

from dataclasses import dataclass, asdict, field
from datetime import datetime
from typing import Any, Dict, List, Optional
import uuid

from parent_orchestration import (
    ParentOrchestrationUnit,
)


# ============================================================
# PROJECT CRANKSHAFT V4.10.7
# PARENT CANON STATE
# ============================================================
#
# Purpose:
# - Maintain normalized parent-level facts.
# - Prevent sibling child tasks from drifting across incompatible names,
#   places, artifacts, factions, and core claims.
# - Provide compact canon context to later child assignments and parent synthesis.
#
# Boundary:
# - This does NOT automatically extract canon from artifacts yet.
# - This does NOT load raw artifact bodies.
# - This does NOT share canon globally.
# - This does NOT mutate ObjectiveTree.
# - This does NOT mutate RuntimeTopology.
# - This does NOT run Microcycle.
# - This does NOT redraw the center map.
#
# Design principle:
# Context movement through the objective tree is the core of the system.
# Parent canon is family-scoped stable context, not global backend memory.


PARENT_CANON_VERSION = "v4_10_7_parent_canon_state"

PARENT_CANON_FACT_STATUS_ACCEPTED = "accepted"
PARENT_CANON_FACT_STATUS_PROPOSED = "proposed"
PARENT_CANON_FACT_STATUS_SUPERSEDED = "superseded"

_ALLOWED_PARENT_CANON_FACT_STATUSES = {
    PARENT_CANON_FACT_STATUS_ACCEPTED,
    PARENT_CANON_FACT_STATUS_PROPOSED,
    PARENT_CANON_FACT_STATUS_SUPERSEDED,
}


@dataclass
class ParentCanonFact:
    """
    One normalized parent-level fact.

    Example:
    - key: protagonist_name
    - value: Kaelen Vale
    - category: character
    """

    fact_id: str
    parent_unit_ref: str

    key: str
    value: str
    category: str = "general"
    status: str = PARENT_CANON_FACT_STATUS_ACCEPTED

    aliases: List[str] = field(default_factory=list)
    source_assignment_refs: List[str] = field(default_factory=list)
    source_result_summary_refs: List[str] = field(default_factory=list)
    source_artifact_paths: List[str] = field(default_factory=list)

    notes: str = ""

    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ParentCanonState:
    """
    Family-scoped canon state for one parent orchestration unit.

    This should be compact enough to pass downward when useful.
    """

    canon_state_id: str
    parent_unit_ref: str
    parent_label: str

    facts: List[ParentCanonFact] = field(default_factory=list)
    open_questions: List[str] = field(default_factory=list)
    synthesis_notes: str = ""

    canon_version: str = PARENT_CANON_VERSION

    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


def make_parent_canon_fact_id() -> str:
    return f"parent_canon_fact_{uuid.uuid4().hex[:8]}"


def make_parent_canon_state_id() -> str:
    return f"parent_canon_state_{uuid.uuid4().hex[:8]}"


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _single_line(value: Any) -> str:
    return " ".join(_clean_text(value).split())


def _preview(value: Any, limit: int = 500) -> str:
    text = _single_line(value)

    if len(text) <= limit:
        return text

    return text[: max(0, limit - 3)].rstrip() + "..."


def _unique_strings(values: List[str]) -> List[str]:
    result: List[str] = []
    seen = set()

    for value in values:
        value = _clean_text(value)

        if not value or value in seen:
            continue

        seen.add(value)
        result.append(value)

    return result


def _ensure_allowed_fact_status(status: str) -> str:
    status = _clean_text(status)

    if status not in _ALLOWED_PARENT_CANON_FACT_STATUSES:
        raise ValueError(
            f"Unsupported parent canon fact status: {status}. "
            f"Allowed: {sorted(_ALLOWED_PARENT_CANON_FACT_STATUSES)}"
        )

    return status


def parent_canon_fact_from_dict(data: Dict[str, Any]) -> ParentCanonFact:
    return ParentCanonFact(
        fact_id=data.get("fact_id") or make_parent_canon_fact_id(),
        parent_unit_ref=data.get("parent_unit_ref", ""),
        key=data.get("key", ""),
        value=data.get("value", ""),
        category=data.get("category", "general"),
        status=data.get("status", PARENT_CANON_FACT_STATUS_ACCEPTED),
        aliases=list(data.get("aliases", [])),
        source_assignment_refs=list(data.get("source_assignment_refs", [])),
        source_result_summary_refs=list(data.get("source_result_summary_refs", [])),
        source_artifact_paths=list(data.get("source_artifact_paths", [])),
        notes=data.get("notes", ""),
        created_at=data.get("created_at") or datetime.utcnow().isoformat(),
        updated_at=data.get("updated_at") or datetime.utcnow().isoformat(),
        metadata=dict(data.get("metadata", {})),
    )


def parent_canon_state_from_dict(data: Dict[str, Any]) -> ParentCanonState:
    return ParentCanonState(
        canon_state_id=data.get("canon_state_id") or make_parent_canon_state_id(),
        parent_unit_ref=data.get("parent_unit_ref", ""),
        parent_label=data.get("parent_label", ""),
        facts=[
            parent_canon_fact_from_dict(item)
            for item in data.get("facts", [])
        ],
        open_questions=list(data.get("open_questions", [])),
        synthesis_notes=data.get("synthesis_notes", ""),
        canon_version=data.get("canon_version", PARENT_CANON_VERSION),
        created_at=data.get("created_at") or datetime.utcnow().isoformat(),
        updated_at=data.get("updated_at") or datetime.utcnow().isoformat(),
        metadata=dict(data.get("metadata", {})),
    )


def attach_parent_canon_state_to_parent(
    *,
    parent_unit: ParentOrchestrationUnit,
    canon_state: ParentCanonState,
) -> ParentCanonState:
    if canon_state.parent_unit_ref != parent_unit.parent_unit_id:
        raise ValueError(
            "Cannot attach ParentCanonState to different parent unit. "
            f"canon_state.parent_unit_ref={canon_state.parent_unit_ref}, "
            f"parent.parent_unit_id={parent_unit.parent_unit_id}"
        )

    canon_state.updated_at = datetime.utcnow().isoformat()

    parent_unit.metadata["parent_canon_state"] = canon_state.to_dict()
    parent_unit.metadata["latest_parent_canon_state_ref"] = canon_state.canon_state_id
    parent_unit.metadata["latest_parent_canon_fact_count"] = len(canon_state.facts)

    return canon_state


def get_parent_canon_state(
    parent_unit: ParentOrchestrationUnit,
) -> Optional[ParentCanonState]:
    data = parent_unit.metadata.get("parent_canon_state")

    if data is None:
        return None

    if isinstance(data, ParentCanonState):
        return data

    if isinstance(data, dict):
        return parent_canon_state_from_dict(data)

    raise TypeError(
        "parent_unit.metadata['parent_canon_state'] must be a dict or ParentCanonState."
    )


def create_parent_canon_state(
    *,
    parent_unit: ParentOrchestrationUnit,
    synthesis_notes: str = "",
    open_questions: Optional[List[str]] = None,
    metadata: Optional[Dict[str, Any]] = None,
    attach: bool = True,
) -> ParentCanonState:
    state = ParentCanonState(
        canon_state_id=make_parent_canon_state_id(),
        parent_unit_ref=parent_unit.parent_unit_id,
        parent_label=parent_unit.label,
        synthesis_notes=_clean_text(synthesis_notes),
        open_questions=_unique_strings(open_questions or []),
        metadata={
            "source": PARENT_CANON_VERSION,
            **(metadata or {}),
        },
    )

    if attach:
        attach_parent_canon_state_to_parent(
            parent_unit=parent_unit,
            canon_state=state,
        )

    return state


def add_or_update_parent_canon_fact(
    *,
    parent_unit: ParentOrchestrationUnit,
    key: str,
    value: str,
    category: str = "general",
    status: str = PARENT_CANON_FACT_STATUS_ACCEPTED,
    aliases: Optional[List[str]] = None,
    source_assignment_refs: Optional[List[str]] = None,
    source_result_summary_refs: Optional[List[str]] = None,
    source_artifact_paths: Optional[List[str]] = None,
    notes: str = "",
    metadata: Optional[Dict[str, Any]] = None,
) -> ParentCanonFact:
    """
    Add or update one canon fact for this parent.

    If an accepted fact with the same key already exists, this updates that fact
    instead of creating a duplicate. The old value becomes an alias if changed.
    """

    key = _clean_text(key)
    value = _clean_text(value)
    category = _clean_text(category) or "general"
    status = _ensure_allowed_fact_status(status)

    if not key:
        raise ValueError("Parent canon fact key cannot be empty.")

    if not value:
        raise ValueError("Parent canon fact value cannot be empty.")

    state = get_parent_canon_state(parent_unit)

    if state is None:
        state = create_parent_canon_state(parent_unit=parent_unit)

    existing: Optional[ParentCanonFact] = None

    for fact in state.facts:
        if fact.key == key and fact.status != PARENT_CANON_FACT_STATUS_SUPERSEDED:
            existing = fact
            break

    if existing is None:
        fact = ParentCanonFact(
            fact_id=make_parent_canon_fact_id(),
            parent_unit_ref=parent_unit.parent_unit_id,
            key=key,
            value=value,
            category=category,
            status=status,
            aliases=_unique_strings(aliases or []),
            source_assignment_refs=_unique_strings(source_assignment_refs or []),
            source_result_summary_refs=_unique_strings(source_result_summary_refs or []),
            source_artifact_paths=_unique_strings(source_artifact_paths or []),
            notes=_clean_text(notes),
            metadata={
                "source": PARENT_CANON_VERSION,
                "raw_artifact_body_loaded": False,
                **(metadata or {}),
            },
        )
        state.facts.append(fact)
    else:
        previous_value = existing.value

        if previous_value and previous_value != value:
            existing.aliases = _unique_strings(
                existing.aliases + [previous_value] + (aliases or [])
            )
        else:
            existing.aliases = _unique_strings(existing.aliases + (aliases or []))

        existing.value = value
        existing.category = category
        existing.status = status
        existing.source_assignment_refs = _unique_strings(
            existing.source_assignment_refs + (source_assignment_refs or [])
        )
        existing.source_result_summary_refs = _unique_strings(
            existing.source_result_summary_refs + (source_result_summary_refs or [])
        )
        existing.source_artifact_paths = _unique_strings(
            existing.source_artifact_paths + (source_artifact_paths or [])
        )

        if notes:
            existing.notes = _clean_text(notes)

        existing.metadata = {
            **existing.metadata,
            "source": PARENT_CANON_VERSION,
            "raw_artifact_body_loaded": False,
            **(metadata or {}),
        }
        existing.updated_at = datetime.utcnow().isoformat()
        fact = existing

    state.updated_at = datetime.utcnow().isoformat()

    attach_parent_canon_state_to_parent(
        parent_unit=parent_unit,
        canon_state=state,
    )

    return fact


def add_parent_canon_open_question(
    *,
    parent_unit: ParentOrchestrationUnit,
    question: str,
) -> ParentCanonState:
    question = _clean_text(question)

    if not question:
        raise ValueError("Parent canon open question cannot be empty.")

    state = get_parent_canon_state(parent_unit)

    if state is None:
        state = create_parent_canon_state(parent_unit=parent_unit)

    state.open_questions = _unique_strings(state.open_questions + [question])
    state.updated_at = datetime.utcnow().isoformat()

    attach_parent_canon_state_to_parent(
        parent_unit=parent_unit,
        canon_state=state,
    )

    return state


def get_parent_canon_facts_by_category(
    *,
    canon_state: ParentCanonState,
    category: str,
    include_proposed: bool = False,
) -> List[ParentCanonFact]:
    category = _clean_text(category)

    allowed_statuses = {PARENT_CANON_FACT_STATUS_ACCEPTED}

    if include_proposed:
        allowed_statuses.add(PARENT_CANON_FACT_STATUS_PROPOSED)

    return [
        fact
        for fact in canon_state.facts
        if fact.category == category and fact.status in allowed_statuses
    ]


def build_parent_canon_context_block(
    *,
    parent_unit: ParentOrchestrationUnit,
    canon_state: Optional[ParentCanonState] = None,
    max_facts: int = 32,
    max_value_chars: int = 500,
) -> str:
    """
    Build compact parent canon context for child RuntimeTasks / parent synthesis.

    This is family-scoped to the parent unit and should not be treated as global memory.
    """

    state = canon_state or get_parent_canon_state(parent_unit)

    lines = [
        "PARENT CANON STATE",
        "==================",
        "",
        "Scope Rule:",
        "This canon belongs only to this parent orchestration family. "
        "Use it to keep child outputs aligned, but do not treat it as global memory.",
        "",
    ]

    if state is None or not state.facts:
        lines.append("No accepted parent canon facts are recorded yet.")
        return "\n".join(lines)

    accepted_facts = [
        fact
        for fact in state.facts
        if fact.status == PARENT_CANON_FACT_STATUS_ACCEPTED
    ]

    if max_facts > 0:
        accepted_facts = accepted_facts[:max_facts]

    if not accepted_facts:
        lines.append("No accepted parent canon facts are recorded yet.")
    else:
        current_category = None

        for fact in sorted(accepted_facts, key=lambda item: (item.category, item.key)):
            if fact.category != current_category:
                current_category = fact.category
                lines.extend(
                    [
                        "",
                        current_category.upper(),
                        "-" * len(current_category),
                    ]
                )

            alias_text = ""
            if fact.aliases:
                alias_text = f" | aliases: {', '.join(fact.aliases)}"

            lines.append(
                f"- {fact.key}: {_preview(fact.value, limit=max_value_chars)}{alias_text}"
            )

            if fact.notes:
                lines.append(f"  notes: {_preview(fact.notes, limit=max_value_chars)}")

    if state.open_questions:
        lines.extend(
            [
                "",
                "OPEN QUESTIONS",
                "--------------",
            ]
        )

        for question in state.open_questions:
            lines.append(f"- {question}")

    if state.synthesis_notes:
        lines.extend(
            [
                "",
                "SYNTHESIS NOTES",
                "---------------",
                _preview(state.synthesis_notes, limit=max_value_chars),
            ]
        )

    return "\n".join(lines)


def format_parent_canon_state(
    canon_state: ParentCanonState,
) -> str:
    lines = [
        "PARENT CANON STATE",
        "==================",
        f"Canon State ID: {canon_state.canon_state_id}",
        f"Parent Unit Ref: {canon_state.parent_unit_ref}",
        f"Parent Label: {canon_state.parent_label}",
        f"Canon Version: {canon_state.canon_version}",
        f"Created At: {canon_state.created_at}",
        f"Updated At: {canon_state.updated_at}",
        "",
        "FACTS",
        "-----",
    ]

    if not canon_state.facts:
        lines.append("none")
    else:
        for fact in canon_state.facts:
            lines.extend(
                [
                    f"- {fact.key} [{fact.category} / {fact.status}]",
                    f"  value={fact.value}",
                    f"  aliases={', '.join(fact.aliases) if fact.aliases else 'none'}",
                    (
                        "  source_assignment_refs="
                        f"{', '.join(fact.source_assignment_refs) if fact.source_assignment_refs else 'none'}"
                    ),
                    (
                        "  source_result_summary_refs="
                        f"{', '.join(fact.source_result_summary_refs) if fact.source_result_summary_refs else 'none'}"
                    ),
                    (
                        "  source_artifact_paths="
                        f"{', '.join(fact.source_artifact_paths) if fact.source_artifact_paths else 'none'}"
                    ),
                    f"  notes={fact.notes or 'none'}",
                ]
            )

    lines.extend(
        [
            "",
            "OPEN QUESTIONS",
            "--------------",
        ]
    )

    if not canon_state.open_questions:
        lines.append("none")
    else:
        for question in canon_state.open_questions:
            lines.append(f"- {question}")

    lines.extend(
        [
            "",
            "SYNTHESIS NOTES",
            "---------------",
            canon_state.synthesis_notes or "none",
        ]
    )

    return "\n".join(lines)


def validate_parent_canon_state(
    *,
    parent_unit: ParentOrchestrationUnit,
    canon_state: ParentCanonState,
) -> List[str]:
    warnings: List[str] = []

    if canon_state.parent_unit_ref != parent_unit.parent_unit_id:
        warnings.append("canon_state_parent_ref_mismatch")

    allowed_assignment_refs = {
        assignment.assignment_id
        for assignment in parent_unit.child_assignments
    }

    accepted_keys: List[str] = []

    for fact in canon_state.facts:
        if fact.parent_unit_ref != parent_unit.parent_unit_id:
            warnings.append("canon_fact_parent_ref_mismatch")

        if fact.status not in _ALLOWED_PARENT_CANON_FACT_STATUSES:
            warnings.append("unsupported_canon_fact_status")

        if fact.status == PARENT_CANON_FACT_STATUS_ACCEPTED:
            accepted_keys.append(fact.key)

        for assignment_ref in fact.source_assignment_refs:
            if assignment_ref and assignment_ref not in allowed_assignment_refs:
                warnings.append("canon_fact_source_assignment_not_in_parent")

        if fact.metadata.get("raw_artifact_body_loaded"):
            warnings.append("canon_fact_loaded_raw_artifact_body")

    duplicate_accepted_keys = {
        key
        for key in accepted_keys
        if accepted_keys.count(key) > 1
    }

    if duplicate_accepted_keys:
        warnings.append("duplicate_accepted_canon_fact_keys")

    return sorted(set(warnings))