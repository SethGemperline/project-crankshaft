from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from typing import Any, Optional

from objective_agent_provider_answer_consumption_contract import (
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_CONTRACT_STATUS_READY,
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_CONTRACT_VERSION,
    ObjectiveAgentProviderChildAnswerConsumptionContract,
    validate_provider_child_answer_consumption_contract,
)


# ============================================================
# PROJECT CRANKSHAFT V5.35.2
# SPECIFIC PREREQUISITE COMPLETION BINDING
# ============================================================
#
# What this module does:
# - Defines a binding record that ties a provider-derived child-answer
#   consumption contract to one exact child-question prerequisite ref.
# - Preserves the packet id, question ref, prerequisite ref, parent/child
#   node refs, provider provenance refs, and answer summary.
# - Declares that later prerequisite completion may only target the exact
#   bound prerequisite ref.
#
# Boundary:
# - Binding record only.
# - Does not consume child answers.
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


OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_BINDING_VERSION = (
    "v5_35_2_specific_prerequisite_completion_binding"
)

OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_BINDING_KIND = (
    "objective_agent_provider_prerequisite_completion_binding"
)

OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_BINDING_STATUS_BOUND = (
    "provider_prerequisite_completion_binding_bound"
)
OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_BINDING_STATUS_BLOCKED = (
    "provider_prerequisite_completion_binding_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentProviderPrerequisiteCompletionBinding:
    version: str
    built: bool

    binding_id: str
    binding_kind: str
    status: str

    source_consumption_contract_id: str = ""
    source_consumption_contract_version: str = ""
    source_consumption_contract_status: str = ""

    packet_id: str = ""
    tree_id: str = ""

    parent_node_id: str = ""
    parent_node_label: str = ""
    child_node_id: str = ""
    child_node_label: str = ""

    question_id: str = ""
    question_ref: str = ""
    question_text: str = ""
    prerequisite_ref: str = ""
    prerequisite_completion_target_ref: str = ""

    answer_text: str = ""
    answer_summary: str = ""

    source_artifact_id: str = ""
    source_visible_material_id: str = ""
    source_candidate_material_id: str = ""
    source_review_id: str = ""
    intake_id: str = ""

    provider_result_id: str = ""
    provider_safety_reason: str = ""
    budget_trace_id: str = ""

    provenance_chain: list[str] = field(default_factory=list)

    # V5.35.2 intended behavior.
    prerequisite_completion_binding_only: bool = True
    binds_specific_prerequisite_ref: bool = True
    binds_specific_question_ref: bool = True
    binds_specific_packet_id: bool = True
    binds_specific_parent_child_pair: bool = True
    completion_target_must_match_bound_prerequisite_ref: bool = True
    later_completion_handler_required: bool = True
    later_consumption_handler_required: bool = True
    later_stale_packet_detection_required: bool = True
    later_duplicate_consumption_guard_required: bool = True
    readiness_rollup_requires_later_handler: bool = True
    workflow_ready_marking_requires_later_handler: bool = True

    # Explicit non-actions.
    consumes_child_answers: bool = False
    completes_child_question_prerequisites: bool = False
    rolls_prerequisite_readiness: bool = False
    builds_uphill_answers: bool = False
    consumes_uphill_answers: bool = False
    marks_workflow_ready: bool = False

    # Protected boundaries.
    accepts_provider_output_as_trusted_state: bool = False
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
class ObjectiveAgentProviderPrerequisiteCompletionBindingValidation:
    version: str
    is_valid: bool

    binding_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def build_provider_prerequisite_completion_binding(
    *,
    binding_id: str,
    consumption_contract: Optional[ObjectiveAgentProviderChildAnswerConsumptionContract],
    prerequisite_completion_target_ref: str = "",
    metadata: Optional[dict[str, Any]] = None,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
) -> ObjectiveAgentProviderPrerequisiteCompletionBinding:
    merged_warning_flags = list(warning_flags or [])
    merged_blocking_flags = list(blocking_flags or [])

    contract_validation = validate_provider_child_answer_consumption_contract(
        consumption_contract
    )

    merged_warning_flags.extend(
        f"provider_child_answer_consumption_contract:{flag}"
        for flag in contract_validation.warning_flags
    )
    merged_blocking_flags.extend(
        f"provider_child_answer_consumption_contract:{flag}"
        for flag in contract_validation.blocking_flags
    )

    cleaned_binding_id = _clean_text(binding_id)

    if not cleaned_binding_id:
        merged_blocking_flags.append(
            "missing_provider_prerequisite_completion_binding_id"
        )

    if consumption_contract is None:
        merged_blocking_flags.append(
            "missing_provider_child_answer_consumption_contract"
        )
    else:
        if (
            consumption_contract.version
            != OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_CONTRACT_VERSION
        ):
            merged_blocking_flags.append(
                "prerequisite_completion_binding_requires_v5_35_1_contract"
            )

        if (
            consumption_contract.status
            != OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_CONTRACT_STATUS_READY
        ):
            merged_blocking_flags.append(
                "prerequisite_completion_binding_requires_ready_consumption_contract"
            )

        if not consumption_contract.built:
            merged_blocking_flags.append(
                "prerequisite_completion_binding_requires_built_consumption_contract"
            )

        required_contract_fields = {
            "packet_id": consumption_contract.packet_id,
            "tree_id": consumption_contract.tree_id,
            "parent_node_id": consumption_contract.parent_node_id,
            "child_node_id": consumption_contract.child_node_id,
            "question_id": consumption_contract.question_id,
            "question_ref": consumption_contract.question_ref,
            "prerequisite_ref": consumption_contract.prerequisite_ref,
            "answer_text": consumption_contract.answer_text,
            "answer_summary": consumption_contract.answer_summary,
        }

        for field_name, field_value in required_contract_fields.items():
            if not _clean_text(field_value):
                merged_blocking_flags.append(
                    f"prerequisite_completion_binding_missing_{field_name}"
                )

        if consumption_contract.consumes_child_answers:
            merged_blocking_flags.append(
                "source_consumption_contract_may_not_already_consume_child_answers"
            )

        if consumption_contract.completes_child_question_prerequisites:
            merged_blocking_flags.append(
                "source_consumption_contract_may_not_already_complete_prerequisites"
            )

        if consumption_contract.rolls_prerequisite_readiness:
            merged_blocking_flags.append(
                "source_consumption_contract_may_not_roll_readiness"
            )

        if consumption_contract.marks_workflow_ready:
            merged_blocking_flags.append(
                "source_consumption_contract_may_not_mark_workflow_ready"
            )

    bound_prerequisite_ref = (
        _clean_text(getattr(consumption_contract, "prerequisite_ref", ""))
        if consumption_contract is not None
        else ""
    )

    cleaned_target_ref = _clean_text(prerequisite_completion_target_ref) or (
        bound_prerequisite_ref
    )

    if not cleaned_target_ref:
        merged_blocking_flags.append(
            "missing_prerequisite_completion_target_ref"
        )

    if bound_prerequisite_ref and cleaned_target_ref != bound_prerequisite_ref:
        merged_blocking_flags.append(
            "prerequisite_completion_target_ref_must_match_bound_prerequisite_ref"
        )

    built = not merged_blocking_flags

    return ObjectiveAgentProviderPrerequisiteCompletionBinding(
        version=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_BINDING_VERSION,
        built=built,
        binding_id=cleaned_binding_id
        or "provider_prerequisite_completion_binding",
        binding_kind=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_BINDING_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_BINDING_STATUS_BOUND
            if built
            else OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_BINDING_STATUS_BLOCKED
        ),
        source_consumption_contract_id=(
            _clean_text(getattr(consumption_contract, "contract_id", ""))
            if consumption_contract is not None
            else ""
        ),
        source_consumption_contract_version=(
            _clean_text(getattr(consumption_contract, "version", ""))
            if consumption_contract is not None
            else ""
        ),
        source_consumption_contract_status=(
            _clean_text(getattr(consumption_contract, "status", ""))
            if consumption_contract is not None
            else ""
        ),
        packet_id=(
            _clean_text(getattr(consumption_contract, "packet_id", ""))
            if consumption_contract is not None
            else ""
        ),
        tree_id=(
            _clean_text(getattr(consumption_contract, "tree_id", ""))
            if consumption_contract is not None
            else ""
        ),
        parent_node_id=(
            _clean_text(getattr(consumption_contract, "parent_node_id", ""))
            if consumption_contract is not None
            else ""
        ),
        parent_node_label=(
            _clean_text(getattr(consumption_contract, "parent_node_label", ""))
            if consumption_contract is not None
            else ""
        ),
        child_node_id=(
            _clean_text(getattr(consumption_contract, "child_node_id", ""))
            if consumption_contract is not None
            else ""
        ),
        child_node_label=(
            _clean_text(getattr(consumption_contract, "child_node_label", ""))
            if consumption_contract is not None
            else ""
        ),
        question_id=(
            _clean_text(getattr(consumption_contract, "question_id", ""))
            if consumption_contract is not None
            else ""
        ),
        question_ref=(
            _clean_text(getattr(consumption_contract, "question_ref", ""))
            if consumption_contract is not None
            else ""
        ),
        question_text=(
            _clean_text(getattr(consumption_contract, "question_text", ""))
            if consumption_contract is not None
            else ""
        ),
        prerequisite_ref=bound_prerequisite_ref,
        prerequisite_completion_target_ref=cleaned_target_ref,
        answer_text=(
            _clean_text(getattr(consumption_contract, "answer_text", ""))
            if consumption_contract is not None
            else ""
        ),
        answer_summary=(
            _clean_text(getattr(consumption_contract, "answer_summary", ""))
            if consumption_contract is not None
            else ""
        ),
        source_artifact_id=(
            _clean_text(getattr(consumption_contract, "source_artifact_id", ""))
            if consumption_contract is not None
            else ""
        ),
        source_visible_material_id=(
            _clean_text(getattr(consumption_contract, "source_visible_material_id", ""))
            if consumption_contract is not None
            else ""
        ),
        source_candidate_material_id=(
            _clean_text(getattr(consumption_contract, "source_candidate_material_id", ""))
            if consumption_contract is not None
            else ""
        ),
        source_review_id=(
            _clean_text(getattr(consumption_contract, "source_review_id", ""))
            if consumption_contract is not None
            else ""
        ),
        intake_id=(
            _clean_text(getattr(consumption_contract, "intake_id", ""))
            if consumption_contract is not None
            else ""
        ),
        provider_result_id=(
            _clean_text(getattr(consumption_contract, "provider_result_id", ""))
            if consumption_contract is not None
            else ""
        ),
        provider_safety_reason=(
            _clean_text(getattr(consumption_contract, "provider_safety_reason", ""))
            if consumption_contract is not None
            else ""
        ),
        budget_trace_id=(
            _clean_text(getattr(consumption_contract, "budget_trace_id", ""))
            if consumption_contract is not None
            else ""
        ),
        provenance_chain=(
            list(getattr(consumption_contract, "provenance_chain", []) or [])
            if consumption_contract is not None
            else []
        ),
        prerequisite_completion_binding_only=True,
        binds_specific_prerequisite_ref=True,
        binds_specific_question_ref=True,
        binds_specific_packet_id=True,
        binds_specific_parent_child_pair=True,
        completion_target_must_match_bound_prerequisite_ref=True,
        later_completion_handler_required=True,
        later_consumption_handler_required=True,
        later_stale_packet_detection_required=True,
        later_duplicate_consumption_guard_required=True,
        readiness_rollup_requires_later_handler=True,
        workflow_ready_marking_requires_later_handler=True,
        consumes_child_answers=False,
        completes_child_question_prerequisites=False,
        rolls_prerequisite_readiness=False,
        builds_uphill_answers=False,
        consumes_uphill_answers=False,
        marks_workflow_ready=False,
        accepts_provider_output_as_trusted_state=False,
        mutates_trusted_state=False,
        mutates_agent_registry=False,
        mutates_workflow=False,
        mutates_node_metadata=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        routes_or_controls_judgment=False,
        organic_growth_enabled=False,
        message=(
            "Provider-derived child-answer consumption is bound to one prerequisite ref."
            if built
            else "Provider-derived prerequisite completion binding was blocked."
        ),
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
        metadata=dict(metadata or {}),
    )


def validate_provider_prerequisite_completion_binding(
    binding: Optional[ObjectiveAgentProviderPrerequisiteCompletionBinding],
) -> ObjectiveAgentProviderPrerequisiteCompletionBindingValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if binding is None:
        return ObjectiveAgentProviderPrerequisiteCompletionBindingValidation(
            version=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_BINDING_VERSION,
            is_valid=False,
            blocking_flags=[
                "missing_provider_prerequisite_completion_binding"
            ],
        )

    if binding.version != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_BINDING_VERSION:
        blocking_flags.append(
            "invalid_provider_prerequisite_completion_binding_version"
        )

    if not _clean_text(binding.binding_id):
        blocking_flags.append(
            "missing_provider_prerequisite_completion_binding_id"
        )

    if binding.binding_kind != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_BINDING_KIND:
        blocking_flags.append(
            "invalid_provider_prerequisite_completion_binding_kind"
        )

    if binding.built:
        if binding.status != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_BINDING_STATUS_BOUND:
            blocking_flags.append(
                "built_prerequisite_completion_binding_must_have_bound_status"
            )

        required_fields = {
            "source_consumption_contract_id": binding.source_consumption_contract_id,
            "packet_id": binding.packet_id,
            "tree_id": binding.tree_id,
            "parent_node_id": binding.parent_node_id,
            "child_node_id": binding.child_node_id,
            "question_id": binding.question_id,
            "question_ref": binding.question_ref,
            "prerequisite_ref": binding.prerequisite_ref,
            "prerequisite_completion_target_ref": (
                binding.prerequisite_completion_target_ref
            ),
            "answer_text": binding.answer_text,
            "answer_summary": binding.answer_summary,
        }

        for field_name, field_value in required_fields.items():
            if not _clean_text(field_value):
                blocking_flags.append(
                    f"built_prerequisite_completion_binding_missing_{field_name}"
                )

        if (
            binding.prerequisite_completion_target_ref
            != binding.prerequisite_ref
        ):
            blocking_flags.append(
                "built_prerequisite_completion_binding_target_must_match_bound_ref"
            )

    if not binding.built:
        if binding.status != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_BINDING_STATUS_BLOCKED:
            blocking_flags.append(
                "blocked_prerequisite_completion_binding_must_have_blocked_status"
            )

    required_true_flags = {
        "prerequisite_completion_binding_only": (
            binding.prerequisite_completion_binding_only
        ),
        "binds_specific_prerequisite_ref": binding.binds_specific_prerequisite_ref,
        "binds_specific_question_ref": binding.binds_specific_question_ref,
        "binds_specific_packet_id": binding.binds_specific_packet_id,
        "binds_specific_parent_child_pair": binding.binds_specific_parent_child_pair,
        "completion_target_must_match_bound_prerequisite_ref": (
            binding.completion_target_must_match_bound_prerequisite_ref
        ),
        "later_completion_handler_required": binding.later_completion_handler_required,
        "later_consumption_handler_required": binding.later_consumption_handler_required,
        "later_stale_packet_detection_required": (
            binding.later_stale_packet_detection_required
        ),
        "later_duplicate_consumption_guard_required": (
            binding.later_duplicate_consumption_guard_required
        ),
        "readiness_rollup_requires_later_handler": (
            binding.readiness_rollup_requires_later_handler
        ),
        "workflow_ready_marking_requires_later_handler": (
            binding.workflow_ready_marking_requires_later_handler
        ),
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(
                f"prerequisite_completion_binding_requires_{flag_name}"
            )

    forbidden_true_flags = {
        "consumes_child_answers": binding.consumes_child_answers,
        "completes_child_question_prerequisites": (
            binding.completes_child_question_prerequisites
        ),
        "rolls_prerequisite_readiness": binding.rolls_prerequisite_readiness,
        "builds_uphill_answers": binding.builds_uphill_answers,
        "consumes_uphill_answers": binding.consumes_uphill_answers,
        "marks_workflow_ready": binding.marks_workflow_ready,
        "accepts_provider_output_as_trusted_state": (
            binding.accepts_provider_output_as_trusted_state
        ),
        "mutates_trusted_state": binding.mutates_trusted_state,
        "mutates_agent_registry": binding.mutates_agent_registry,
        "mutates_workflow": binding.mutates_workflow,
        "mutates_node_metadata": binding.mutates_node_metadata,
        "creates_runtime_tasks": binding.creates_runtime_tasks,
        "mutates_runtime_topology": binding.mutates_runtime_topology,
        "mutates_objective_tree_structure": (
            binding.mutates_objective_tree_structure
        ),
        "recursive_execution_started": binding.recursive_execution_started,
        "calls_live_provider": binding.calls_live_provider,
        "routes_or_controls_judgment": binding.routes_or_controls_judgment,
        "organic_growth_enabled": binding.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blocking_flags.append(
                f"prerequisite_completion_binding_may_not_{flag_name}"
            )

    blocking_flags.extend(binding.blocking_flags)
    warning_flags.extend(binding.warning_flags)

    return ObjectiveAgentProviderPrerequisiteCompletionBindingValidation(
        version=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_BINDING_VERSION,
        is_valid=not blocking_flags,
        binding_id=binding.binding_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )