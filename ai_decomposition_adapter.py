from __future__ import annotations

import json
import re
import urllib.request
import urllib.error
from dataclasses import dataclass, asdict, field
from typing import Any, Callable, Dict, List, Optional

from objective_decomposer import (
    ObjectiveDecompositionProposal,
    ProposedChildObjective,
    DecompositionDependencyPlan,
    DecompositionDependencyRecord,
    DecompositionContextPolicy,
    DecompositionRevisionPolicy,
    DecompositionProposalValidationResult,
    build_objective_decomposition_proposal,
    make_decomposition_proposal_id,
    make_proposed_child_id,
    validate_decomposition_proposal_model,
)


# ============================================================
# PROJECT CRANKSHAFT V4.11.9
# AI DECOMPOSITION BACKEND ADAPTER
# ============================================================
#
# Purpose:
# - Ask an AI/backend to produce structured child proposal records from
#   arbitrary operator objective/details.
# - Parse the AI output into the existing V4.11 ObjectiveDecompositionProposal
#   model.
# - Validate the proposal before any parent assignment bridge can use it.
# - Fail visibly or use an explicitly labeled deterministic fallback.
#
# Boundary:
# - Does NOT create ParentOrchestrationUnit.
# - Does NOT create ChildWorkAssignment.
# - Does NOT create RuntimeTask.
# - Does NOT mutate ObjectiveTree.
# - Does NOT mutate RuntimeTopology.
# - Does NOT execute child work.
# - Does NOT approve proposals.
# - Does NOT bypass operator authority.


AI_DECOMPOSITION_ADAPTER_VERSION = "v4_11_9_ai_decomposition_backend_adapter"

FORBIDDEN_AI_DECOMPOSITION_STALE_DEMO_TERMS = [
    "project crankshaft one-page concept brief",
    "crankshaft concept brief draft",
    "crankshaft metaphor",
    "investor-facing overview of project crankshaft",
    "lost key",
    "memory key",
    "hidden histories",
    "rival houses",
    "archive-city",
    "grand archive",
    "house mourn",
    "mournshroud",
    "kaelen",
    "vareth",
    "veyra",
    "echo-memory",
]


@dataclass
class AIDecompositionRepairReport:
    filled_missing_fields: List[str] = field(default_factory=list)
    removed_unknown_dependency_refs: List[str] = field(default_factory=list)
    removed_self_dependency_refs: List[str] = field(default_factory=list)
    removed_duplicate_dependency_refs: List[str] = field(default_factory=list)
    removed_cycle_edges: List[str] = field(default_factory=list)
    stale_demo_leakage_terms: List[str] = field(default_factory=list)
    repair_notes: List[str] = field(default_factory=list)

    def has_blocking_safety_issue(self) -> bool:
        return bool(self.stale_demo_leakage_terms)

    def to_dict(self) -> dict:
        return asdict(self)

@dataclass
class AIObjectiveDecompositionInputBundle:
    objective_label: str
    objective_description: str = ""
    artifact_target: str = ""
    audience_notes: str = ""
    avoid_notes: str = ""
    constraints: str = ""
    operator_notes: str = ""
    triad_ref: str = "triad_001"

    def combined_constraints_context(self) -> str:
        sections: List[str] = []

        if self.constraints.strip():
            sections.extend(
                [
                    "Constraints / must-haves / scope limits:",
                    self.constraints.strip(),
                ]
            )

        if self.avoid_notes.strip():
            if sections:
                sections.append("")
            sections.extend(
                [
                    "Avoid / exclusions:",
                    self.avoid_notes.strip(),
                ]
            )

        if self.audience_notes.strip():
            if sections:
                sections.append("")
            sections.extend(
                [
                    "Audience / style / use case:",
                    self.audience_notes.strip(),
                ]
            )

        if self.operator_notes.strip():
            if sections:
                sections.append("")
            sections.extend(
                [
                    "Operator notes:",
                    self.operator_notes.strip(),
                ]
            )

        return "\n".join(sections).strip()

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class AIDecompositionRawResult:
    raw_text: str = ""
    parsed_payload: Optional[dict] = None
    error_message: str = ""
    source: str = "unknown"

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class AIDecompositionAdapterResult:
    proposal: Optional[ObjectiveDecompositionProposal]
    validation: Optional[DecompositionProposalValidationResult]
    raw_result: AIDecompositionRawResult

    used_fallback: bool = False
    fallback_reason: str = ""
    unresolved_dependency_refs: List[str] = field(default_factory=list)
    repair_report: Optional[AIDecompositionRepairReport] = None
    adapter_version: str = AI_DECOMPOSITION_ADAPTER_VERSION

    def is_usable(self) -> bool:
        return (
            self.proposal is not None
            and self.validation is not None
            and self.validation.is_valid
        )

    def to_dict(self) -> dict:
        data = asdict(self)

        if self.proposal is not None:
            data["proposal"] = self.proposal.to_dict()

        if self.validation is not None:
            data["validation"] = self.validation.to_dict()

        return data


class OllamaAIDecompositionClient:
    """
    Small decomposition-specific Ollama client.

    Tests do not call this client. It is present so V4.11.9 has a real backend
    adapter path ready without changing the existing AgentBackend runtime turn
    interface.
    """

    def __init__(
        self,
        *,
        model: str = "qwen3",
        base_url: str = "http://127.0.0.1:11434",
        timeout_seconds: int = 180,
    ) -> None:
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds

    def __call__(self, prompt: str, schema: dict) -> str:
        payload = {
            "model": self.model,
            "prompt": prompt,
            "format": schema,
            "stream": False,
        }

        request = urllib.request.Request(
            f"{self.base_url}/api/generate",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urllib.request.urlopen(
                request,
                timeout=self.timeout_seconds,
            ) as response:
                response_payload = json.loads(response.read().decode("utf-8"))
        except urllib.error.URLError as exc:
            raise RuntimeError(f"Ollama AI decomposition request failed: {exc}") from exc

        return str(response_payload.get("response", "")).strip()


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _single_line(value: Any) -> str:
    return " ".join(_clean_text(value).split())


def _normalize_key(value: Any) -> str:
    return " ".join(_clean_text(value).lower().split())


def _as_string_list(value: Any) -> List[str]:
    if value is None:
        return []

    if isinstance(value, list):
        return [
            _clean_text(item)
            for item in value
            if _clean_text(item)
        ]

    if isinstance(value, str):
        cleaned = _clean_text(value)

        if not cleaned:
            return []

        return [cleaned]

    return [_clean_text(value)]


def _safe_int(value: Any, *, fallback: int) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return fallback

def detect_stale_demo_leakage_terms(text: str) -> List[str]:
    lowered = _clean_text(text).lower()

    return [
        term
        for term in FORBIDDEN_AI_DECOMPOSITION_STALE_DEMO_TERMS
        if term in lowered
    ]


def _proposal_safety_text(proposal: ObjectiveDecompositionProposal) -> str:
    try:
        return json.dumps(proposal.to_dict(), sort_keys=True)
    except Exception:
        return str(proposal)


def _sync_ai_repaired_dependency_plan(
    proposal: ObjectiveDecompositionProposal,
    *,
    note: str,
) -> None:
    proposal.dependency_plan.records = [
        DecompositionDependencyRecord(
            dependent_child_ref=child.proposed_child_id,
            depends_on_child_refs=list(child.suggested_dependency_refs),
            dependency_notes=note,
            is_hard_dependency=bool(child.suggested_dependency_refs),
        )
        for child in proposal.proposed_children
    ]


def _find_first_dependency_cycle(
    dependency_graph: Dict[str, List[str]],
) -> List[str]:
    visited: set[str] = set()
    active: set[str] = set()
    path: List[str] = []

    def visit(node: str) -> List[str]:
        if node in active:
            try:
                start_index = path.index(node)
            except ValueError:
                start_index = 0

            return path[start_index:] + [node]

        if node in visited:
            return []

        visited.add(node)
        active.add(node)
        path.append(node)

        for dependency_ref in dependency_graph.get(node, []):
            cycle = visit(dependency_ref)

            if cycle:
                return cycle

        active.remove(node)
        path.pop()

        return []

    for node in dependency_graph:
        cycle = visit(node)

        if cycle:
            return cycle

    return []


def _dependency_graph_for_proposal(
    proposal: ObjectiveDecompositionProposal,
) -> Dict[str, List[str]]:
    known_child_refs = {
        child.proposed_child_id
        for child in proposal.proposed_children
    }

    return {
        child.proposed_child_id: [
            dependency_ref
            for dependency_ref in child.suggested_dependency_refs
            if dependency_ref in known_child_refs
        ]
        for child in proposal.proposed_children
    }


def repair_ai_decomposition_proposal_for_operator_review(
    proposal: ObjectiveDecompositionProposal,
) -> AIDecompositionRepairReport:
    """
    V4.11.12 AI proposal repair/safety pass.

    This is still proposal-state only. It does not mutate parent orchestration,
    RuntimeTasks, ObjectiveTree, or RuntimeTopology.
    """

    report = AIDecompositionRepairReport()

    known_child_refs = {
        child.proposed_child_id
        for child in proposal.proposed_children
    }

    for index, child in enumerate(proposal.proposed_children, start=1):

        parser_filled_missing_fields = getattr(
            child,
            "_v4_11_12_parser_filled_missing_fields",
            [],
        )

        for field_note in parser_filled_missing_fields:
            if field_note not in report.filled_missing_fields:
                report.filled_missing_fields.append(field_note)
    
        if not _clean_text(child.description):
            child.description = f"AI-proposed child work package for {child.label}."
            report.filled_missing_fields.append(
                f"{child.label}: description"
            )

        if not _clean_text(child.instructions):
            child.instructions = child.description or f"Produce child artifact for {child.label}."
            report.filled_missing_fields.append(
                f"{child.label}: instructions"
            )

        if not _clean_text(child.suggested_artifact_target):
            child.suggested_artifact_target = f"{child.label} artifact"
            report.filled_missing_fields.append(
                f"{child.label}: suggested_artifact_target"
            )

        if not _clean_text(child.scope_notes):
            child.scope_notes = (
                "AI-proposed child assignment. Do not execute until the operator "
                "approves the decomposition proposal."
            )
            report.filled_missing_fields.append(
                f"{child.label}: scope_notes"
            )

        repaired_dependency_refs: List[str] = []
        seen_dependency_refs: set[str] = set()

        for dependency_ref in list(child.suggested_dependency_refs):
            if dependency_ref == child.proposed_child_id:
                report.removed_self_dependency_refs.append(
                    f"{child.label} -> {dependency_ref}"
                )
                continue

            if dependency_ref not in known_child_refs:
                report.removed_unknown_dependency_refs.append(
                    f"{child.label} -> {dependency_ref}"
                )
                continue

            if dependency_ref in seen_dependency_refs:
                report.removed_duplicate_dependency_refs.append(
                    f"{child.label} -> {dependency_ref}"
                )
                continue

            seen_dependency_refs.add(dependency_ref)
            repaired_dependency_refs.append(dependency_ref)

        child.suggested_dependency_refs = repaired_dependency_refs

    # Remove hard dependency cycles by dropping one edge at a time.
    # This is conservative: revision loops should be follow-ups, not hard cycles.
    max_repairs = max(1, len(proposal.proposed_children) + 5)

    for _ in range(max_repairs):
        graph = _dependency_graph_for_proposal(proposal)
        cycle = _find_first_dependency_cycle(graph)

        if not cycle or len(cycle) < 2:
            break

        dependent_ref = cycle[0]
        dependency_ref = cycle[1]

        child = next(
            (
                candidate
                for candidate in proposal.proposed_children
                if candidate.proposed_child_id == dependent_ref
            ),
            None,
        )

        if child is None:
            break

        if dependency_ref in child.suggested_dependency_refs:
            child.suggested_dependency_refs.remove(dependency_ref)
            report.removed_cycle_edges.append(
                f"{child.label}: removed dependency edge {dependent_ref} -> {dependency_ref}"
            )
        else:
            break

    _sync_ai_repaired_dependency_plan(
        proposal,
        note=(
            "V4.11.12 repaired AI decomposition dependency plan. "
            "Unknown refs, self refs, duplicate refs, and hard cycles are removed."
        ),
    )

    stale_terms = detect_stale_demo_leakage_terms(
        _proposal_safety_text(proposal)
    )

    if stale_terms:
        report.stale_demo_leakage_terms = stale_terms
        report.repair_notes.append(
            "Blocking stale demo/story leakage detected. Proposal should not be applied."
        )

    if (
        report.filled_missing_fields
        or report.removed_unknown_dependency_refs
        or report.removed_self_dependency_refs
        or report.removed_duplicate_dependency_refs
        or report.removed_cycle_edges
        or report.stale_demo_leakage_terms
    ):
        proposal.notes = "\n".join(
            part
            for part in [
                proposal.notes,
                "V4.11.12 AI proposal validation/repair pass applied.",
            ]
            if part
        )

    return report


def apply_ai_repair_report_to_validation(
    *,
    validation: DecompositionProposalValidationResult,
    repair_report: AIDecompositionRepairReport,
) -> DecompositionProposalValidationResult:
    if repair_report.has_blocking_safety_issue():
        validation.is_valid = False

        if "stale_demo_leakage_detected" not in validation.warning_flags:
            validation.warning_flags.append("stale_demo_leakage_detected")

        validation.checks_failed += 1
        validation.explanation_summary = (
            validation.explanation_summary
            + " Blocking stale demo/story leakage was detected in AI proposal output."
        ).strip()

    if repair_report.removed_cycle_edges:
        if "dependency_cycles_repaired" not in validation.warning_flags:
            validation.warning_flags.append("dependency_cycles_repaired")

    if repair_report.removed_unknown_dependency_refs:
        if "unknown_dependency_refs_removed" not in validation.warning_flags:
            validation.warning_flags.append("unknown_dependency_refs_removed")

    return validation

def build_ai_decomposition_json_schema() -> dict:
    return {
        "type": "object",
        "properties": {
            "children": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "label": {"type": "string"},
                        "description": {"type": "string"},
                        "instructions": {"type": "string"},
                        "artifact_target": {"type": "string"},
                        "scope_notes": {"type": "string"},
                        "dependencies": {
                            "type": "array",
                            "items": {"type": "string"},
                        },
                        "rationale": {"type": "string"},
                        "suggested_order": {"type": "number"},
                    },
                    "required": [
                        "label",
                        "description",
                        "instructions",
                        "artifact_target",
                        "scope_notes",
                    ],
                },
            },
            "context_policy": {"type": "string"},
            "revision_policy": {"type": "string"},
            "assumptions": {
                "type": "array",
                "items": {"type": "string"},
            },
            "open_questions": {
                "type": "array",
                "items": {"type": "string"},
            },
            "recommended_scope_limits": {
                "type": "array",
                "items": {"type": "string"},
            },
        },
        "required": [
            "children",
        ],
    }


def build_ai_decomposition_prompt(
    input_bundle: AIObjectiveDecompositionInputBundle,
) -> str:
    schema_example = {
        "children": [
            {
                "label": "Child work package label",
                "description": "What this child is responsible for.",
                "instructions": "Concrete instructions for the child assignment.",
                "artifact_target": "Expected child output artifact.",
                "scope_notes": "What this child should and should not do.",
                "dependencies": ["Label of any child that should come first"],
                "rationale": "Why this child exists.",
                "suggested_order": 1,
            }
        ],
        "context_policy": "How child tasks should receive parent/dependency/sibling context.",
        "revision_policy": "How review/revision recommendations should be handled.",
        "assumptions": ["Assumption made while decomposing."],
        "open_questions": ["Question the operator may need to answer."],
        "recommended_scope_limits": ["Scope guardrail."],
    }

    return "\n".join(
        [
            "PROJECT CRANKSHAFT — AI OBJECTIVE DECOMPOSITION REQUEST",
            "======================================================",
            "",
            "You are proposing child work packages for an operator-controlled AI runtime.",
            "Return structured JSON only. Do not include markdown fences.",
            "",
            "Your job:",
            "- Break the operator objective into useful child work packages.",
            "- Use as many children as the objective reasonably needs.",
            "- Do not force the objective into a novel/waterslide/game template unless it actually fits.",
            "- Preserve explicit avoid notes and constraints.",
            "- Include dependencies by child label when one child should depend on another.",
            "- Do not create recursive trees yet; propose one level of child work packages.",
            "- Do not approve, execute, or mutate live system state.",
            "",
            "OPERATOR OBJECTIVE INPUT",
            "------------------------",
            f"Objective: {input_bundle.objective_label}",
            f"Description: {input_bundle.objective_description or 'none'}",
            f"Desired output / artifact target: {input_bundle.artifact_target or 'none'}",
            f"Audience / style / use case: {input_bundle.audience_notes or 'none'}",
            f"Avoid / exclusions: {input_bundle.avoid_notes or 'none'}",
            f"Constraints / must-haves / scope limits: {input_bundle.constraints or 'none'}",
            f"Operator notes: {input_bundle.operator_notes or 'none'}",
            f"Runtime target for future approved children: {input_bundle.triad_ref or 'triad_001'}",
            "",
            "EXPECTED JSON SHAPE",
            "-------------------",
            json.dumps(schema_example, indent=2),
            "",
            "Return only one JSON object matching the expected shape.",
        ]
    )


def extract_json_object_from_text(raw_text: str) -> dict:
    cleaned = _clean_text(raw_text)

    if not cleaned:
        raise ValueError("AI decomposition response is empty.")

    # Accept direct JSON first.
    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError:
        parsed = None

    if isinstance(parsed, dict):
        return parsed

    # Accept accidental markdown fenced JSON.
    fence_match = re.search(
        r"```(?:json)?\s*(\{.*?\})\s*```",
        cleaned,
        flags=re.IGNORECASE | re.DOTALL,
    )

    if fence_match:
        try:
            parsed = json.loads(fence_match.group(1))
        except json.JSONDecodeError as exc:
            raise ValueError(f"AI decomposition fenced JSON could not be parsed: {exc}") from exc

        if isinstance(parsed, dict):
            return parsed

    # Last-resort extraction: first { to last }.
    start = cleaned.find("{")
    end = cleaned.rfind("}")

    if start >= 0 and end > start:
        candidate = cleaned[start : end + 1]

        try:
            parsed = json.loads(candidate)
        except json.JSONDecodeError as exc:
            raise ValueError(f"AI decomposition response could not be parsed as JSON: {exc}") from exc

        if isinstance(parsed, dict):
            return parsed

    raise ValueError("AI decomposition response did not contain a JSON object.")


def parse_ai_decomposition_response(raw_text: str) -> dict:
    payload = extract_json_object_from_text(raw_text)

    children = payload.get("children")

    if not isinstance(children, list) or not children:
        raise ValueError("AI decomposition response must include a non-empty children list.")

    return payload


def _child_label_from_payload(child_payload: dict, *, index: int) -> str:
    label = _clean_text(child_payload.get("label"))

    if label:
        return label

    raise ValueError(f"AI child #{index} is missing a label.")


def _child_description_from_payload(child_payload: dict, *, label: str) -> str:
    return (
        _clean_text(child_payload.get("description"))
        or _clean_text(child_payload.get("summary"))
    )


def _child_instructions_from_payload(
    child_payload: dict,
    *,
    label: str,
    description: str,
) -> str:
    return (
        _clean_text(child_payload.get("instructions"))
        or _clean_text(child_payload.get("task"))
    )


def _child_artifact_target_from_payload(child_payload: dict, *, label: str) -> str:
    return (
        _clean_text(child_payload.get("artifact_target"))
        or _clean_text(child_payload.get("suggested_artifact_target"))
    )


def _child_scope_notes_from_payload(child_payload: dict) -> str:
    return (
        _clean_text(child_payload.get("scope_notes"))
        or _clean_text(child_payload.get("scope"))
    )


def _child_dependencies_from_payload(child_payload: dict) -> List[str]:
    return (
        _as_string_list(child_payload.get("dependencies"))
        or _as_string_list(child_payload.get("depends_on"))
        or _as_string_list(child_payload.get("dependency_refs"))
    )


def build_proposal_from_ai_decomposition_payload(
    *,
    input_bundle: AIObjectiveDecompositionInputBundle,
    payload: dict,
    notes: str = "",
) -> tuple[ObjectiveDecompositionProposal, List[str]]:
    children_payload = payload.get("children")

    if not isinstance(children_payload, list) or not children_payload:
        raise ValueError("AI decomposition payload must include a non-empty children list.")

    proposed_children: List[ProposedChildObjective] = []
    dependency_labels_by_child_label: Dict[str, List[str]] = {}

    for index, child_payload in enumerate(children_payload, start=1):
        if not isinstance(child_payload, dict):
            raise ValueError(f"AI child #{index} must be an object.")

        label = _child_label_from_payload(child_payload, index=index)
        description = _child_description_from_payload(child_payload, label=label)
        instructions = _child_instructions_from_payload(
            child_payload,
            label=label,
            description=description,
        )
        artifact_target = _child_artifact_target_from_payload(
            child_payload,
            label=label,
        )
        scope_notes = _child_scope_notes_from_payload(child_payload)
        suggested_order = _safe_int(
            child_payload.get("suggested_order", child_payload.get("priority", index)),
            fallback=index,
        )

        parser_filled_missing_fields: list[str] = []

        if not _clean_text(child_payload.get("description")) and description:
            parser_filled_missing_fields.append(f"{label}: description")

        if not _clean_text(child_payload.get("instructions")) and instructions:
            parser_filled_missing_fields.append(f"{label}: instructions")

        if not _clean_text(child_payload.get("artifact_target")) and artifact_target:
            parser_filled_missing_fields.append(f"{label}: suggested_artifact_target")

        if not _clean_text(child_payload.get("scope_notes")) and scope_notes:
            parser_filled_missing_fields.append(f"{label}: scope_notes")

        child = ProposedChildObjective(
            proposed_child_id=make_proposed_child_id(),
            label=label,
            description=description,
            suggested_artifact_target=artifact_target,
            suggested_constraints=_as_string_list(child_payload.get("constraints")),
            rationale=_clean_text(child_payload.get("rationale")),
            priority=suggested_order,
            instructions=instructions,
            scope_notes=scope_notes,
            suggested_dependency_refs=[],
            suggested_runtime_target_ref=input_bundle.triad_ref or "triad_001",
            context_policy_notes=(
                _clean_text(child_payload.get("context_policy_notes"))
                or "Use parent objective, relevant dependency summaries, selected sibling summaries, and scope constraints."
            ),
            priority_order=suggested_order,
        )

        if parser_filled_missing_fields:
            setattr(
                child,
                "_v4_11_12_parser_filled_missing_fields",
                parser_filled_missing_fields,
            )

        proposed_children.append(child)
        dependency_labels_by_child_label[label] = _child_dependencies_from_payload(
            child_payload
        )

    child_ref_by_normalized_label = {
        _normalize_key(child.label): child.proposed_child_id
        for child in proposed_children
    }

    unresolved_dependency_refs: List[str] = []
    dependency_records: List[DecompositionDependencyRecord] = []

    for child in proposed_children:
        dependency_labels = dependency_labels_by_child_label.get(child.label, [])
        dependency_refs: List[str] = []

        for dependency_label in dependency_labels:
            normalized_dependency_label = _normalize_key(dependency_label)
            dependency_ref = child_ref_by_normalized_label.get(
                normalized_dependency_label
            )

            if dependency_ref:
                dependency_refs.append(dependency_ref)
            else:
                unresolved_dependency_refs.append(
                    f"{child.label} -> {dependency_label}"
                )

        child.suggested_dependency_refs = dependency_refs

        dependency_note = "Parsed from AI decomposition response."

        if unresolved_dependency_refs:
            dependency_note += " Unresolved dependency labels were omitted from hard dependency refs."

        dependency_records.append(
            DecompositionDependencyRecord(
                dependent_child_ref=child.proposed_child_id,
                depends_on_child_refs=dependency_refs,
                dependency_notes=dependency_note,
                is_hard_dependency=bool(dependency_refs),
            )
        )

    context_policy_text = _clean_text(payload.get("context_policy"))
    revision_policy_text = _clean_text(payload.get("revision_policy"))

    context_policy = DecompositionContextPolicy(
        policy_notes=[
            context_policy_text or "Use parent objective and accepted dependency summaries when relevant.",
            "Do not include unrelated branch summaries.",
            "Do not load raw artifact bodies into child context.",
            "Do not treat this as global memory.",
        ],
    )

    revision_policy = DecompositionRevisionPolicy(
        policy_notes=[
            revision_policy_text or "Revision recommendations require operator approval.",
            "Do not create hard circular dependencies for revision loops.",
            "Do not overwrite accepted canon automatically.",
        ],
    )

    note_parts = [
        _clean_text(notes),
        f"Created by {AI_DECOMPOSITION_ADAPTER_VERSION}.",
    ]

    if unresolved_dependency_refs:
        note_parts.append(
            "Unresolved AI dependency labels were omitted: "
            + "; ".join(unresolved_dependency_refs)
        )

    proposal = ObjectiveDecompositionProposal(
        proposal_id=make_decomposition_proposal_id(),
        source_objective_label=_clean_text(input_bundle.objective_label),
        source_objective_description=_clean_text(input_bundle.objective_description),
        source_artifact_target=_clean_text(input_bundle.artifact_target),
        source_constraints=input_bundle.combined_constraints_context(),
        proposed_children=proposed_children,
        dependency_plan=DecompositionDependencyPlan(
            records=dependency_records,
            plan_notes=(
                "Dependency plan parsed from AI decomposition output. "
                "Dependency labels are resolved to proposed child IDs when possible."
            ),
            revision_loops_are_followups=True,
            allow_dependency_cycles=False,
        ),
        context_policy=context_policy,
        revision_policy=revision_policy,
        assumptions=_as_string_list(payload.get("assumptions")),
        open_questions=_as_string_list(payload.get("open_questions")),
        recommended_scope_limits=_as_string_list(
            payload.get("recommended_scope_limits")
        ),
        proposal_status="draft",
        created_by="ai_decomposition_adapter_v4_11_9",
        notes="\n".join(part for part in note_parts if part),
    )

    return proposal, unresolved_dependency_refs


def build_ai_decomposition_result_from_response(
    *,
    input_bundle: AIObjectiveDecompositionInputBundle,
    raw_response_text: str,
    allow_deterministic_fallback: bool = False,
    notes: str = "",
) -> AIDecompositionAdapterResult:
    try:
        payload = parse_ai_decomposition_response(raw_response_text)

        proposal, unresolved_dependency_refs = build_proposal_from_ai_decomposition_payload(
            input_bundle=input_bundle,
            payload=payload,
            notes=notes,
        )

        repair_report = repair_ai_decomposition_proposal_for_operator_review(
            proposal
        )

        validation = validate_decomposition_proposal_model(proposal)
        validation = apply_ai_repair_report_to_validation(
            validation=validation,
            repair_report=repair_report,
        )

        return AIDecompositionAdapterResult(
            proposal=proposal,
            validation=validation,
            raw_result=AIDecompositionRawResult(
                raw_text=raw_response_text,
                parsed_payload=payload,
                error_message="",
                source="ai_response",
            ),
            used_fallback=False,
            unresolved_dependency_refs=unresolved_dependency_refs,
            repair_report=repair_report,
        )

    except Exception as exc:
        error_message = str(exc)

        if not allow_deterministic_fallback:
            return AIDecompositionAdapterResult(
                proposal=None,
                validation=None,
                raw_result=AIDecompositionRawResult(
                    raw_text=raw_response_text,
                    parsed_payload=None,
                    error_message=error_message,
                    source="ai_response",
                ),
                used_fallback=False,
                fallback_reason="fallback_disabled",
            )

        fallback_proposal = build_objective_decomposition_proposal(
            objective_label=input_bundle.objective_label,
            objective_description=input_bundle.objective_description,
            artifact_target=input_bundle.artifact_target,
            constraints=input_bundle.combined_constraints_context(),
            notes=(
                f"Fallback proposal created by {AI_DECOMPOSITION_ADAPTER_VERSION} "
                f"after malformed AI output. Error: {error_message}"
            ),
        )

        fallback_proposal.created_by = "deterministic_fallback_after_ai_decomposition_error"

        fallback_validation = validate_decomposition_proposal_model(
            fallback_proposal
        )

        return AIDecompositionAdapterResult(
            proposal=fallback_proposal,
            validation=fallback_validation,
            raw_result=AIDecompositionRawResult(
                raw_text=raw_response_text,
                parsed_payload=None,
                error_message=error_message,
                source="ai_response",
            ),
            used_fallback=True,
            fallback_reason=error_message,
        )


AIResponseProvider = Callable[[str, dict], str]


def request_ai_decomposition_proposal(
    *,
    input_bundle: AIObjectiveDecompositionInputBundle,
    response_provider: AIResponseProvider,
    allow_deterministic_fallback: bool = False,
    notes: str = "",
) -> AIDecompositionAdapterResult:
    prompt = build_ai_decomposition_prompt(input_bundle)
    schema = build_ai_decomposition_json_schema()

    try:
        raw_response_text = response_provider(prompt, schema)
    except Exception as exc:
        raw_response_text = ""

        if not allow_deterministic_fallback:
            return AIDecompositionAdapterResult(
                proposal=None,
                validation=None,
                raw_result=AIDecompositionRawResult(
                    raw_text="",
                    parsed_payload=None,
                    error_message=str(exc),
                    source="response_provider",
                ),
                used_fallback=False,
                fallback_reason="provider_error_fallback_disabled",
            )

        return build_ai_decomposition_result_from_response(
            input_bundle=input_bundle,
            raw_response_text=raw_response_text,
            allow_deterministic_fallback=True,
            notes=f"{notes}\nResponse provider error: {exc}".strip(),
        )

    return build_ai_decomposition_result_from_response(
        input_bundle=input_bundle,
        raw_response_text=raw_response_text,
        allow_deterministic_fallback=allow_deterministic_fallback,
        notes=notes,
    )


def build_ai_decomposition_input_from_cycle(
    cycle: Any,
    *,
    audience_notes: str = "",
    avoid_notes: str = "",
    operator_notes: str = "",
) -> AIObjectiveDecompositionInputBundle:
    job = getattr(cycle, "job", None)

    if job is None:
        raise ValueError("Cannot build AI decomposition input: cycle has no job.")

    root_field = getattr(job, "root_objective_field", None)
    local_field = getattr(job, "local_objective_field", None)

    if root_field is None:
        raise ValueError(
            "Cannot build AI decomposition input: job has no root objective field."
        )

    root_label = _clean_text(getattr(root_field, "label", ""))
    root_description = _clean_text(getattr(root_field, "description", ""))
    root_success_notes = _clean_text(getattr(root_field, "success_notes", ""))

    local_label = ""
    local_description = ""
    local_success_notes = ""

    if local_field is not None:
        local_label = _clean_text(getattr(local_field, "label", ""))
        local_description = _clean_text(getattr(local_field, "description", ""))
        local_success_notes = _clean_text(getattr(local_field, "success_notes", ""))

    objective_description = "\n\n".join(
        part
        for part in [
            root_description,
            local_description,
        ]
        if part
    )

    constraints = "\n\n".join(
        part
        for part in [
            root_success_notes,
            local_success_notes,
            _clean_text(getattr(job, "shared_context", "")),
        ]
        if part
    )

    return AIObjectiveDecompositionInputBundle(
        objective_label=root_label or local_label,
        objective_description=objective_description,
        artifact_target=local_label or _clean_text(getattr(job, "triad_ref", "")),
        audience_notes=audience_notes,
        avoid_notes=avoid_notes,
        constraints=constraints,
        operator_notes=operator_notes,
        triad_ref=_clean_text(getattr(job, "triad_ref", "")) or "triad_001",
    )


def format_ai_decomposition_adapter_result(
    result: AIDecompositionAdapterResult,
) -> str:
    lines = [
        "AI DECOMPOSITION ADAPTER RESULT",
        "================================",
        f"Adapter Version: {result.adapter_version}",
        f"Usable: {result.is_usable()}",
        f"Used Fallback: {result.used_fallback}",
        f"Fallback Reason: {result.fallback_reason or 'none'}",
        f"Unresolved Dependency Refs: {result.unresolved_dependency_refs if result.unresolved_dependency_refs else 'none'}",
        f"Repair Report Present: {result.repair_report is not None}",
        "",
        "RAW RESULT",
        "----------",
        f"Source: {result.raw_result.source}",
        f"Error: {result.raw_result.error_message or 'none'}",
    ]

    if result.proposal is not None:
        lines.extend(
            [
                "",
                "PROPOSAL",
                "--------",
                f"Proposal ID: {result.proposal.proposal_id}",
                f"Created By: {result.proposal.created_by}",
                f"Status: {result.proposal.proposal_status}",
                f"Children: {len(result.proposal.proposed_children)}",
            ]
        )

    if result.validation is not None:
        lines.extend(
            [
                "",
                "VALIDATION",
                "----------",
                f"Valid: {result.validation.is_valid}",
                f"Warnings: {result.validation.warning_flags if result.validation.warning_flags else 'none'}",
            ]
        )

    if result.repair_report is not None:
        lines.extend(
            [
                "",
                "REPAIR REPORT",
                "-------------",
                f"Filled Missing Fields: {result.repair_report.filled_missing_fields if result.repair_report.filled_missing_fields else 'none'}",
                f"Removed Unknown Dependency Refs: {result.repair_report.removed_unknown_dependency_refs if result.repair_report.removed_unknown_dependency_refs else 'none'}",
                f"Removed Self Dependency Refs: {result.repair_report.removed_self_dependency_refs if result.repair_report.removed_self_dependency_refs else 'none'}",
                f"Removed Duplicate Dependency Refs: {result.repair_report.removed_duplicate_dependency_refs if result.repair_report.removed_duplicate_dependency_refs else 'none'}",
                f"Removed Cycle Edges: {result.repair_report.removed_cycle_edges if result.repair_report.removed_cycle_edges else 'none'}",
                f"Stale Demo Leakage Terms: {result.repair_report.stale_demo_leakage_terms if result.repair_report.stale_demo_leakage_terms else 'none'}",
            ]
        )

    return "\n".join(lines)