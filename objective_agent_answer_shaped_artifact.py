from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_provider_candidate_runtime_visibility_handler import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_STATUS_VISIBLE,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_VERSION,
    ObjectiveAgentProviderCandidateRuntimeVisibleMaterial,
    validate_provider_candidate_runtime_visible_material,
)


# ============================================================
# PROJECT CRANKSHAFT V5.33.2
# ANSWER-SHAPED ARTIFACT MODEL
# ============================================================
#
# What this module does:
# - Defines a normalized provider-derived answer-shaped runtime artifact.
# - Preserves source visible material refs, intake refs, review refs,
#   candidate refs, provider refs, safety refs, and budget refs.
# - Stores normalized answer text/summary, schema status, provenance,
#   warnings, and trust level.
#
# Boundary:
# - Artifact model only.
# - Does not consume child answers.
# - Does not create child-answer packets.
# - Does not complete child-question prerequisites.
# - Does not roll prerequisite readiness.
# - Does not build or consume uphill answers.
# - Does not mark workflow ready.
# - Does not mutate ObjectiveAgent registry/state.
# - Does not mutate workflow or node metadata.
# - Does not mutate ObjectiveTree structure.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.
# - Does not make provider output trusted state.


OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_VERSION = (
    "v5_33_2_answer_shaped_artifact_model"
)

OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_KIND = (
    "objective_agent_answer_shaped_artifact"
)

OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_STATUS_NORMALIZED = (
    "answer_shaped_artifact_normalized"
)
OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_STATUS_BLOCKED = (
    "answer_shaped_artifact_blocked"
)

OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_SCHEMA_STATUS_VALID = (
    "answer_shaped_artifact_schema_valid"
)
OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_SCHEMA_STATUS_INVALID = (
    "answer_shaped_artifact_schema_invalid"
)

OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_TRUST_LEVEL_NORMALIZED_UNCONSUMED = (
    "normalized_unconsumed_provider_derived_artifact"
)


@dataclass(frozen=True)
class ObjectiveAgentAnswerShapedArtifact:
    version: str
    built: bool

    artifact_id: str
    artifact_kind: str
    status: str

    source_visible_material_id: str = ""
    source_visible_material_version: str = ""
    source_visible_material_status: str = ""

    source_candidate_material_id: str = ""
    source_review_id: str = ""
    source_review_decision: str = ""

    intake_id: str = ""
    intake_version: str = ""
    runtime_target: str = ""
    intended_runtime_handler: str = ""

    provider_mode: str = ""
    provider_name: str = ""
    model_name: str = ""
    provider_result_id: str = ""
    provider_result_status: str = ""
    provider_safety_reason: str = ""
    budget_trace_id: str = ""
    provider_was_called: bool = False
    prompt_token_estimate: int = 0

    normalized_answer_text: str = ""
    normalized_answer_summary: str = ""
    schema_status: str = OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_SCHEMA_STATUS_INVALID
    trust_level: str = OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_TRUST_LEVEL_NORMALIZED_UNCONSUMED

    provenance_chain: list[str] = field(default_factory=list)
    structured_payload_keys: list[str] = field(default_factory=list)

    # V5.33.2 intended behavior.
    answer_shaped_artifact_only: bool = True
    provider_derived: bool = True
    normalized_from_runtime_visible_material: bool = True
    source_material_was_runtime_visible: bool = True
    preserves_visible_material_refs: bool = True
    preserves_intake_refs: bool = True
    preserves_review_refs: bool = True
    preserves_candidate_material_refs: bool = True
    preserves_provider_result_refs: bool = True
    preserves_provider_safety_refs: bool = True
    preserves_budget_trace_refs: bool = True
    requires_later_packet_builder_for_child_answer_packet: bool = True
    requires_later_consumption_for_child_answer_consumption: bool = True
    provider_output_remains_untrusted_until_later_consumption: bool = True

    # Explicit non-actions.
    accepted_as_trusted_state: bool = False
    creates_child_answer_packet: bool = False
    consumes_child_answers: bool = False
    completes_child_question_prerequisites: bool = False
    rolls_prerequisite_readiness: bool = False
    builds_uphill_answers: bool = False
    consumes_uphill_answers: bool = False
    marks_workflow_ready: bool = False

    # Protected boundaries.
    mutates_trusted_state: bool = False
    mutates_agent_registry: bool = False
    mutates_workflow: bool = False
    mutates_node_metadata: bool = False
    creates_runtime_tasks: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    recursive_execution_started: bool = False
    calls_live_provider: bool = False
    routes_or_controls_judgment: bool = False
    organic_growth_enabled: bool = False

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentAnswerShapedArtifactValidation:
    version: str
    is_valid: bool

    artifact_id: str = ""
    schema_status: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _summary_from_text(text: str, limit: int = 180) -> str:
    cleaned = _clean_text(text)

    if not cleaned:
        return ""

    if len(cleaned) <= limit:
        return cleaned

    return cleaned[:limit].rstrip() + "."


def build_answer_shaped_artifact(
    *,
    artifact_id: str,
    visible_material: Optional[ObjectiveAgentProviderCandidateRuntimeVisibleMaterial],
    normalized_answer_text: str = "",
    normalized_answer_summary: str = "",
    metadata: Optional[dict[str, Any]] = None,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
) -> ObjectiveAgentAnswerShapedArtifact:
    visible_validation = validate_provider_candidate_runtime_visible_material(
        visible_material
    )

    merged_warning_flags = [
        *list(warning_flags or []),
        *[
            f"runtime_visible_material:{flag}"
            for flag in visible_validation.warning_flags
        ],
    ]

    merged_blocking_flags = [
        *list(blocking_flags or []),
        *[
            f"runtime_visible_material:{flag}"
            for flag in visible_validation.blocking_flags
        ],
    ]

    cleaned_artifact_id = _clean_text(artifact_id)

    if not cleaned_artifact_id:
        merged_blocking_flags.append("missing_answer_shaped_artifact_id")

    source_text = (
        _clean_text(getattr(visible_material, "provider_text_preview", ""))
        if visible_material is not None
        else ""
    )

    cleaned_answer_text = _clean_text(normalized_answer_text) or source_text
    cleaned_answer_summary = (
        _clean_text(normalized_answer_summary)
        or _summary_from_text(cleaned_answer_text)
    )

    if visible_material is None:
        merged_blocking_flags.append("missing_runtime_visible_provider_candidate_material")
    else:
        if visible_material.version != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_VERSION:
            merged_blocking_flags.append(
                "answer_shaped_artifact_requires_v5_32_visible_material"
            )

        if visible_material.status != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_STATUS_VISIBLE:
            merged_blocking_flags.append(
                "answer_shaped_artifact_requires_visible_material_status"
            )

        if not visible_material.visible:
            merged_blocking_flags.append(
                "answer_shaped_artifact_requires_visible_material_flag"
            )

        if not visible_material.provider_output_remains_untrusted:
            merged_blocking_flags.append(
                "answer_shaped_artifact_requires_untrusted_provider_output"
            )

        if visible_material.accepted_as_trusted_state:
            merged_blocking_flags.append(
                "answer_shaped_artifact_source_may_not_be_trusted_state"
            )

        if visible_material.consumes_child_answers:
            merged_blocking_flags.append(
                "answer_shaped_artifact_source_may_not_consume_child_answers"
            )

        if visible_material.completes_child_question_prerequisites:
            merged_blocking_flags.append(
                "answer_shaped_artifact_source_may_not_complete_prerequisites"
            )

        if visible_material.rolls_prerequisite_readiness:
            merged_blocking_flags.append(
                "answer_shaped_artifact_source_may_not_roll_readiness"
            )

        if visible_material.builds_uphill_answers:
            merged_blocking_flags.append(
                "answer_shaped_artifact_source_may_not_build_uphill_answers"
            )

        if visible_material.marks_workflow_ready:
            merged_blocking_flags.append(
                "answer_shaped_artifact_source_may_not_mark_workflow_ready"
            )

    if not cleaned_answer_text:
        merged_blocking_flags.append("missing_normalized_answer_text")

    if not cleaned_answer_summary:
        merged_blocking_flags.append("missing_normalized_answer_summary")

    built = not merged_blocking_flags

    provenance_chain = []

    if visible_material is not None:
        provenance_chain = [
            _clean_text(getattr(visible_material, "intake_id", "")),
            _clean_text(getattr(visible_material, "review_id", "")),
            _clean_text(getattr(visible_material, "candidate_material_id", "")),
            _clean_text(getattr(visible_material, "provider_result_id", "")),
            _clean_text(getattr(visible_material, "budget_trace_id", "")),
        ]

    provenance_chain = [item for item in provenance_chain if item]

    return ObjectiveAgentAnswerShapedArtifact(
        version=OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_VERSION,
        built=built,
        artifact_id=cleaned_artifact_id or "answer_shaped_artifact",
        artifact_kind=OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_KIND,
        status=(
            OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_STATUS_NORMALIZED
            if built
            else OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_STATUS_BLOCKED
        ),
        source_visible_material_id=(
            _clean_text(getattr(visible_material, "visible_material_id", ""))
            if visible_material is not None
            else ""
        ),
        source_visible_material_version=(
            _clean_text(getattr(visible_material, "version", ""))
            if visible_material is not None
            else ""
        ),
        source_visible_material_status=(
            _clean_text(getattr(visible_material, "status", ""))
            if visible_material is not None
            else ""
        ),
        source_candidate_material_id=(
            _clean_text(getattr(visible_material, "candidate_material_id", ""))
            if visible_material is not None
            else ""
        ),
        source_review_id=(
            _clean_text(getattr(visible_material, "review_id", ""))
            if visible_material is not None
            else ""
        ),
        source_review_decision=(
            _clean_text(getattr(visible_material, "review_decision", ""))
            if visible_material is not None
            else ""
        ),
        intake_id=(
            _clean_text(getattr(visible_material, "intake_id", ""))
            if visible_material is not None
            else ""
        ),
        intake_version=(
            _clean_text(getattr(visible_material, "intake_version", ""))
            if visible_material is not None
            else ""
        ),
        runtime_target=(
            _clean_text(getattr(visible_material, "runtime_target", ""))
            if visible_material is not None
            else ""
        ),
        intended_runtime_handler=(
            _clean_text(getattr(visible_material, "intended_runtime_handler", ""))
            if visible_material is not None
            else ""
        ),
        provider_mode=(
            _clean_text(getattr(visible_material, "provider_mode", ""))
            if visible_material is not None
            else ""
        ),
        provider_name=(
            _clean_text(getattr(visible_material, "provider_name", ""))
            if visible_material is not None
            else ""
        ),
        model_name=(
            _clean_text(getattr(visible_material, "model_name", ""))
            if visible_material is not None
            else ""
        ),
        provider_result_id=(
            _clean_text(getattr(visible_material, "provider_result_id", ""))
            if visible_material is not None
            else ""
        ),
        provider_result_status=(
            _clean_text(getattr(visible_material, "provider_result_status", ""))
            if visible_material is not None
            else ""
        ),
        provider_safety_reason=(
            _clean_text(getattr(visible_material, "provider_safety_reason", ""))
            if visible_material is not None
            else ""
        ),
        budget_trace_id=(
            _clean_text(getattr(visible_material, "budget_trace_id", ""))
            if visible_material is not None
            else ""
        ),
        provider_was_called=(
            bool(getattr(visible_material, "provider_was_called", False))
            if visible_material is not None
            else False
        ),
        prompt_token_estimate=(
            int(getattr(visible_material, "prompt_token_estimate", 0) or 0)
            if visible_material is not None
            else 0
        ),
        normalized_answer_text=cleaned_answer_text,
        normalized_answer_summary=cleaned_answer_summary,
        schema_status=(
            OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_SCHEMA_STATUS_VALID
            if built
            else OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_SCHEMA_STATUS_INVALID
        ),
        trust_level=OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_TRUST_LEVEL_NORMALIZED_UNCONSUMED,
        provenance_chain=provenance_chain,
        structured_payload_keys=(
            list(getattr(visible_material, "structured_payload_keys", []) or [])
            if visible_material is not None
            else []
        ),
        message=(
            "Provider-derived answer-shaped artifact was normalized but remains unconsumed."
            if built
            else "Provider-derived answer-shaped artifact was blocked."
        ),
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
        metadata=dict(metadata or {}),
    )


def validate_answer_shaped_artifact(
    artifact: Optional[ObjectiveAgentAnswerShapedArtifact],
) -> ObjectiveAgentAnswerShapedArtifactValidation:
    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    if artifact is None:
        return ObjectiveAgentAnswerShapedArtifactValidation(
            version=OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_VERSION,
            is_valid=False,
            blocking_flags=["missing_answer_shaped_artifact"],
        )

    if artifact.version != OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_VERSION:
        blocking_flags.append("invalid_answer_shaped_artifact_version")

    if not _clean_text(artifact.artifact_id):
        blocking_flags.append("missing_answer_shaped_artifact_id")

    if artifact.artifact_kind != OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_KIND:
        blocking_flags.append("invalid_answer_shaped_artifact_kind")

    if artifact.built:
        if artifact.status != OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_STATUS_NORMALIZED:
            blocking_flags.append("built_answer_shaped_artifact_must_be_normalized")

        if artifact.schema_status != OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_SCHEMA_STATUS_VALID:
            blocking_flags.append("built_answer_shaped_artifact_must_have_valid_schema_status")

        if not _clean_text(artifact.source_visible_material_id):
            blocking_flags.append("built_answer_shaped_artifact_missing_source_visible_material_id")

        if artifact.source_visible_material_version != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_VERSION:
            blocking_flags.append("built_answer_shaped_artifact_requires_v5_32_visible_material")

    if not artifact.built:
        if artifact.status != OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_STATUS_BLOCKED:
            blocking_flags.append("blocked_answer_shaped_artifact_must_have_blocked_status")

        if not artifact.blocking_flags:
            warning_flags.append("blocked_answer_shaped_artifact_without_blocking_flags")

    if not _clean_text(artifact.normalized_answer_text):
        blocking_flags.append("missing_normalized_answer_text")

    if not _clean_text(artifact.normalized_answer_summary):
        blocking_flags.append("missing_normalized_answer_summary")

    if artifact.trust_level != OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_TRUST_LEVEL_NORMALIZED_UNCONSUMED:
        blocking_flags.append("invalid_answer_shaped_artifact_trust_level")

    required_true_flags = {
        "answer_shaped_artifact_only": artifact.answer_shaped_artifact_only,
        "provider_derived": artifact.provider_derived,
        "normalized_from_runtime_visible_material": artifact.normalized_from_runtime_visible_material,
        "source_material_was_runtime_visible": artifact.source_material_was_runtime_visible,
        "preserves_visible_material_refs": artifact.preserves_visible_material_refs,
        "preserves_intake_refs": artifact.preserves_intake_refs,
        "preserves_review_refs": artifact.preserves_review_refs,
        "preserves_candidate_material_refs": artifact.preserves_candidate_material_refs,
        "preserves_provider_result_refs": artifact.preserves_provider_result_refs,
        "preserves_provider_safety_refs": artifact.preserves_provider_safety_refs,
        "preserves_budget_trace_refs": artifact.preserves_budget_trace_refs,
        "requires_later_packet_builder_for_child_answer_packet": artifact.requires_later_packet_builder_for_child_answer_packet,
        "requires_later_consumption_for_child_answer_consumption": artifact.requires_later_consumption_for_child_answer_consumption,
        "provider_output_remains_untrusted_until_later_consumption": artifact.provider_output_remains_untrusted_until_later_consumption,
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(f"answer_shaped_artifact_requires_{flag_name}")

    forbidden_true_flags = {
        "accepted_as_trusted_state": artifact.accepted_as_trusted_state,
        "creates_child_answer_packet": artifact.creates_child_answer_packet,
        "consumes_child_answers": artifact.consumes_child_answers,
        "completes_child_question_prerequisites": artifact.completes_child_question_prerequisites,
        "rolls_prerequisite_readiness": artifact.rolls_prerequisite_readiness,
        "builds_uphill_answers": artifact.builds_uphill_answers,
        "consumes_uphill_answers": artifact.consumes_uphill_answers,
        "marks_workflow_ready": artifact.marks_workflow_ready,
        "mutates_trusted_state": artifact.mutates_trusted_state,
        "mutates_agent_registry": artifact.mutates_agent_registry,
        "mutates_workflow": artifact.mutates_workflow,
        "mutates_node_metadata": artifact.mutates_node_metadata,
        "creates_runtime_tasks": artifact.creates_runtime_tasks,
        "mutates_runtime_topology": artifact.mutates_runtime_topology,
        "mutates_objective_tree_structure": artifact.mutates_objective_tree_structure,
        "recursive_execution_started": artifact.recursive_execution_started,
        "calls_live_provider": artifact.calls_live_provider,
        "routes_or_controls_judgment": artifact.routes_or_controls_judgment,
        "organic_growth_enabled": artifact.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blocking_flags.append(f"answer_shaped_artifact_may_not_{flag_name}")

    blocking_flags.extend(artifact.blocking_flags)
    warning_flags.extend(artifact.warning_flags)

    return ObjectiveAgentAnswerShapedArtifactValidation(
        version=OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_VERSION,
        is_valid=not blocking_flags,
        artifact_id=artifact.artifact_id,
        schema_status=artifact.schema_status,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )