from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_provider_prerequisite_completion_binding import (
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_BINDING_STATUS_BOUND,
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_BINDING_VERSION,
    ObjectiveAgentProviderPrerequisiteCompletionBinding,
    validate_provider_prerequisite_completion_binding,
)


# ============================================================
# PROJECT CRANKSHAFT V5.35.3
# PROVIDER CHILD-ANSWER CONSUMPTION GUARD
# ============================================================
#
# What this module does:
# - Defines the guard record that must pass before a provider-derived
#   child-answer packet can be consumed by the parent.
# - Detects stale packet/ref mismatch conditions.
# - Detects duplicate packet consumption attempts.
# - Preserves packet, question, prerequisite, parent/child, and provider refs.
#
# Boundary:
# - Guard/report only.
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


OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_GUARD_VERSION = (
    "v5_35_3_provider_child_answer_consumption_guard"
)

OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_GUARD_KIND = (
    "objective_agent_provider_child_answer_consumption_guard"
)

OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_GUARD_STATUS_ALLOWED = (
    "provider_child_answer_consumption_guard_allowed"
)
OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_GUARD_STATUS_BLOCKED = (
    "provider_child_answer_consumption_guard_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentProviderChildAnswerConsumptionGuard:
    version: str
    allowed: bool

    guard_id: str
    guard_kind: str
    status: str

    source_prerequisite_binding_id: str = ""
    source_prerequisite_binding_version: str = ""
    source_prerequisite_binding_status: str = ""

    source_consumption_contract_id: str = ""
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

    expected_tree_id: str = ""
    expected_parent_node_id: str = ""
    expected_child_node_id: str = ""
    expected_question_ref: str = ""
    expected_prerequisite_ref: str = ""

    packet_already_consumed: bool = False
    stale_packet_detected: bool = False
    duplicate_consumption_detected: bool = False

    # V5.35.3 intended behavior.
    guard_only: bool = True
    validates_specific_packet_id: bool = True
    validates_specific_question_ref: bool = True
    validates_specific_prerequisite_ref: bool = True
    validates_specific_parent_child_pair: bool = True
    detects_stale_packet: bool = True
    detects_duplicate_consumption: bool = True
    allows_later_parent_consumption_when_clear: bool = True
    later_parent_consumption_handler_required: bool = True
    later_prerequisite_completion_handler_required: bool = True
    later_readiness_rollup_handler_required: bool = True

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
class ObjectiveAgentProviderChildAnswerConsumptionGuardValidation:
    version: str
    is_valid: bool

    guard_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def build_provider_child_answer_consumption_guard(
    *,
    guard_id: str,
    prerequisite_binding: Optional[ObjectiveAgentProviderPrerequisiteCompletionBinding],
    expected_tree_id: str = "",
    expected_parent_node_id: str = "",
    expected_child_node_id: str = "",
    expected_question_ref: str = "",
    expected_prerequisite_ref: str = "",
    already_consumed_packet_ids: Optional[list[str]] = None,
    metadata: Optional[dict[str, Any]] = None,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
) -> ObjectiveAgentProviderChildAnswerConsumptionGuard:
    merged_warning_flags = list(warning_flags or [])
    merged_blocking_flags = list(blocking_flags or [])

    binding_validation = validate_provider_prerequisite_completion_binding(
        prerequisite_binding
    )

    merged_warning_flags.extend(
        f"provider_prerequisite_completion_binding:{flag}"
        for flag in binding_validation.warning_flags
    )
    merged_blocking_flags.extend(
        f"provider_prerequisite_completion_binding:{flag}"
        for flag in binding_validation.blocking_flags
    )

    cleaned_guard_id = _clean_text(guard_id)

    if not cleaned_guard_id:
        merged_blocking_flags.append("missing_provider_child_answer_consumption_guard_id")

    if prerequisite_binding is None:
        merged_blocking_flags.append("missing_provider_prerequisite_completion_binding")
    else:
        if (
            prerequisite_binding.version
            != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_BINDING_VERSION
        ):
            merged_blocking_flags.append(
                "consumption_guard_requires_v5_35_2_prerequisite_binding"
            )

        if (
            prerequisite_binding.status
            != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_BINDING_STATUS_BOUND
        ):
            merged_blocking_flags.append(
                "consumption_guard_requires_bound_prerequisite_binding"
            )

        if not prerequisite_binding.built:
            merged_blocking_flags.append(
                "consumption_guard_requires_built_prerequisite_binding"
            )

        required_binding_fields = {
            "source_consumption_contract_id": (
                prerequisite_binding.source_consumption_contract_id
            ),
            "packet_id": prerequisite_binding.packet_id,
            "tree_id": prerequisite_binding.tree_id,
            "parent_node_id": prerequisite_binding.parent_node_id,
            "child_node_id": prerequisite_binding.child_node_id,
            "question_id": prerequisite_binding.question_id,
            "question_ref": prerequisite_binding.question_ref,
            "prerequisite_ref": prerequisite_binding.prerequisite_ref,
            "prerequisite_completion_target_ref": (
                prerequisite_binding.prerequisite_completion_target_ref
            ),
            "answer_summary": prerequisite_binding.answer_summary,
        }

        for field_name, field_value in required_binding_fields.items():
            if not _clean_text(field_value):
                merged_blocking_flags.append(
                    f"consumption_guard_missing_{field_name}"
                )

        if prerequisite_binding.consumes_child_answers:
            merged_blocking_flags.append(
                "source_prerequisite_binding_may_not_already_consume_child_answers"
            )

        if prerequisite_binding.completes_child_question_prerequisites:
            merged_blocking_flags.append(
                "source_prerequisite_binding_may_not_already_complete_prerequisites"
            )

        if prerequisite_binding.rolls_prerequisite_readiness:
            merged_blocking_flags.append(
                "source_prerequisite_binding_may_not_roll_readiness"
            )

        if prerequisite_binding.marks_workflow_ready:
            merged_blocking_flags.append(
                "source_prerequisite_binding_may_not_mark_workflow_ready"
            )

    consumed_ids = {
        _clean_text(packet_id)
        for packet_id in list(already_consumed_packet_ids or [])
        if _clean_text(packet_id)
    }

    packet_id = (
        _clean_text(getattr(prerequisite_binding, "packet_id", ""))
        if prerequisite_binding is not None
        else ""
    )

    packet_already_consumed = bool(packet_id and packet_id in consumed_ids)

    if packet_already_consumed:
        merged_blocking_flags.append(
            "provider_child_answer_packet_already_consumed"
        )

    expected_checks = {
        "tree_id": (
            expected_tree_id,
            getattr(prerequisite_binding, "tree_id", ""),
        ),
        "parent_node_id": (
            expected_parent_node_id,
            getattr(prerequisite_binding, "parent_node_id", ""),
        ),
        "child_node_id": (
            expected_child_node_id,
            getattr(prerequisite_binding, "child_node_id", ""),
        ),
        "question_ref": (
            expected_question_ref,
            getattr(prerequisite_binding, "question_ref", ""),
        ),
        "prerequisite_ref": (
            expected_prerequisite_ref,
            getattr(prerequisite_binding, "prerequisite_ref", ""),
        ),
    }

    stale_packet_detected = False

    for field_name, values in expected_checks.items():
        expected_value, actual_value = values
        cleaned_expected = _clean_text(expected_value)
        cleaned_actual = _clean_text(actual_value)

        if cleaned_expected and cleaned_expected != cleaned_actual:
            stale_packet_detected = True
            merged_blocking_flags.append(
                f"provider_child_answer_consumption_guard_stale_{field_name}"
            )

    allowed = not merged_blocking_flags

    return ObjectiveAgentProviderChildAnswerConsumptionGuard(
        version=OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_GUARD_VERSION,
        allowed=allowed,
        guard_id=cleaned_guard_id or "provider_child_answer_consumption_guard",
        guard_kind=OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_GUARD_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_GUARD_STATUS_ALLOWED
            if allowed
            else OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_GUARD_STATUS_BLOCKED
        ),
        source_prerequisite_binding_id=(
            _clean_text(getattr(prerequisite_binding, "binding_id", ""))
            if prerequisite_binding is not None
            else ""
        ),
        source_prerequisite_binding_version=(
            _clean_text(getattr(prerequisite_binding, "version", ""))
            if prerequisite_binding is not None
            else ""
        ),
        source_prerequisite_binding_status=(
            _clean_text(getattr(prerequisite_binding, "status", ""))
            if prerequisite_binding is not None
            else ""
        ),
        source_consumption_contract_id=(
            _clean_text(
                getattr(prerequisite_binding, "source_consumption_contract_id", "")
            )
            if prerequisite_binding is not None
            else ""
        ),
        packet_id=packet_id,
        tree_id=(
            _clean_text(getattr(prerequisite_binding, "tree_id", ""))
            if prerequisite_binding is not None
            else ""
        ),
        parent_node_id=(
            _clean_text(getattr(prerequisite_binding, "parent_node_id", ""))
            if prerequisite_binding is not None
            else ""
        ),
        parent_node_label=(
            _clean_text(getattr(prerequisite_binding, "parent_node_label", ""))
            if prerequisite_binding is not None
            else ""
        ),
        child_node_id=(
            _clean_text(getattr(prerequisite_binding, "child_node_id", ""))
            if prerequisite_binding is not None
            else ""
        ),
        child_node_label=(
            _clean_text(getattr(prerequisite_binding, "child_node_label", ""))
            if prerequisite_binding is not None
            else ""
        ),
        question_id=(
            _clean_text(getattr(prerequisite_binding, "question_id", ""))
            if prerequisite_binding is not None
            else ""
        ),
        question_ref=(
            _clean_text(getattr(prerequisite_binding, "question_ref", ""))
            if prerequisite_binding is not None
            else ""
        ),
        question_text=(
            _clean_text(getattr(prerequisite_binding, "question_text", ""))
            if prerequisite_binding is not None
            else ""
        ),
        prerequisite_ref=(
            _clean_text(getattr(prerequisite_binding, "prerequisite_ref", ""))
            if prerequisite_binding is not None
            else ""
        ),
        prerequisite_completion_target_ref=(
            _clean_text(
                getattr(prerequisite_binding, "prerequisite_completion_target_ref", "")
            )
            if prerequisite_binding is not None
            else ""
        ),
        answer_summary=(
            _clean_text(getattr(prerequisite_binding, "answer_summary", ""))
            if prerequisite_binding is not None
            else ""
        ),
        source_artifact_id=(
            _clean_text(getattr(prerequisite_binding, "source_artifact_id", ""))
            if prerequisite_binding is not None
            else ""
        ),
        source_visible_material_id=(
            _clean_text(getattr(prerequisite_binding, "source_visible_material_id", ""))
            if prerequisite_binding is not None
            else ""
        ),
        source_candidate_material_id=(
            _clean_text(
                getattr(prerequisite_binding, "source_candidate_material_id", "")
            )
            if prerequisite_binding is not None
            else ""
        ),
        source_review_id=(
            _clean_text(getattr(prerequisite_binding, "source_review_id", ""))
            if prerequisite_binding is not None
            else ""
        ),
        intake_id=(
            _clean_text(getattr(prerequisite_binding, "intake_id", ""))
            if prerequisite_binding is not None
            else ""
        ),
        provider_result_id=(
            _clean_text(getattr(prerequisite_binding, "provider_result_id", ""))
            if prerequisite_binding is not None
            else ""
        ),
        provider_safety_reason=(
            _clean_text(getattr(prerequisite_binding, "provider_safety_reason", ""))
            if prerequisite_binding is not None
            else ""
        ),
        budget_trace_id=(
            _clean_text(getattr(prerequisite_binding, "budget_trace_id", ""))
            if prerequisite_binding is not None
            else ""
        ),
        provenance_chain=(
            list(getattr(prerequisite_binding, "provenance_chain", []) or [])
            if prerequisite_binding is not None
            else []
        ),
        expected_tree_id=_clean_text(expected_tree_id),
        expected_parent_node_id=_clean_text(expected_parent_node_id),
        expected_child_node_id=_clean_text(expected_child_node_id),
        expected_question_ref=_clean_text(expected_question_ref),
        expected_prerequisite_ref=_clean_text(expected_prerequisite_ref),
        packet_already_consumed=packet_already_consumed,
        stale_packet_detected=stale_packet_detected,
        duplicate_consumption_detected=packet_already_consumed,
        guard_only=True,
        validates_specific_packet_id=True,
        validates_specific_question_ref=True,
        validates_specific_prerequisite_ref=True,
        validates_specific_parent_child_pair=True,
        detects_stale_packet=True,
        detects_duplicate_consumption=True,
        allows_later_parent_consumption_when_clear=True,
        later_parent_consumption_handler_required=True,
        later_prerequisite_completion_handler_required=True,
        later_readiness_rollup_handler_required=True,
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
            "Provider-derived child-answer packet consumption guard allowed later parent consumption."
            if allowed
            else "Provider-derived child-answer packet consumption guard blocked later parent consumption."
        ),
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
        metadata=dict(metadata or {}),
    )


def validate_provider_child_answer_consumption_guard(
    guard: Optional[ObjectiveAgentProviderChildAnswerConsumptionGuard],
) -> ObjectiveAgentProviderChildAnswerConsumptionGuardValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if guard is None:
        return ObjectiveAgentProviderChildAnswerConsumptionGuardValidation(
            version=OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_GUARD_VERSION,
            is_valid=False,
            blocking_flags=[
                "missing_provider_child_answer_consumption_guard"
            ],
        )

    if guard.version != OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_GUARD_VERSION:
        blocking_flags.append(
            "invalid_provider_child_answer_consumption_guard_version"
        )

    if not _clean_text(guard.guard_id):
        blocking_flags.append("missing_provider_child_answer_consumption_guard_id")

    if guard.guard_kind != OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_GUARD_KIND:
        blocking_flags.append(
            "invalid_provider_child_answer_consumption_guard_kind"
        )

    if guard.allowed:
        if guard.status != OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_GUARD_STATUS_ALLOWED:
            blocking_flags.append(
                "allowed_consumption_guard_must_have_allowed_status"
            )

        required_fields = {
            "source_prerequisite_binding_id": guard.source_prerequisite_binding_id,
            "source_consumption_contract_id": guard.source_consumption_contract_id,
            "packet_id": guard.packet_id,
            "tree_id": guard.tree_id,
            "parent_node_id": guard.parent_node_id,
            "child_node_id": guard.child_node_id,
            "question_id": guard.question_id,
            "question_ref": guard.question_ref,
            "prerequisite_ref": guard.prerequisite_ref,
            "prerequisite_completion_target_ref": (
                guard.prerequisite_completion_target_ref
            ),
            "answer_summary": guard.answer_summary,
        }

        for field_name, field_value in required_fields.items():
            if not _clean_text(field_value):
                blocking_flags.append(
                    f"allowed_consumption_guard_missing_{field_name}"
                )

        if guard.packet_already_consumed:
            blocking_flags.append(
                "allowed_consumption_guard_may_not_have_consumed_packet"
            )

        if guard.stale_packet_detected:
            blocking_flags.append(
                "allowed_consumption_guard_may_not_have_stale_packet"
            )

        if guard.duplicate_consumption_detected:
            blocking_flags.append(
                "allowed_consumption_guard_may_not_have_duplicate_consumption"
            )

    if not guard.allowed:
        if guard.status != OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_GUARD_STATUS_BLOCKED:
            blocking_flags.append(
                "blocked_consumption_guard_must_have_blocked_status"
            )

    required_true_flags = {
        "guard_only": guard.guard_only,
        "validates_specific_packet_id": guard.validates_specific_packet_id,
        "validates_specific_question_ref": guard.validates_specific_question_ref,
        "validates_specific_prerequisite_ref": (
            guard.validates_specific_prerequisite_ref
        ),
        "validates_specific_parent_child_pair": (
            guard.validates_specific_parent_child_pair
        ),
        "detects_stale_packet": guard.detects_stale_packet,
        "detects_duplicate_consumption": guard.detects_duplicate_consumption,
        "allows_later_parent_consumption_when_clear": (
            guard.allows_later_parent_consumption_when_clear
        ),
        "later_parent_consumption_handler_required": (
            guard.later_parent_consumption_handler_required
        ),
        "later_prerequisite_completion_handler_required": (
            guard.later_prerequisite_completion_handler_required
        ),
        "later_readiness_rollup_handler_required": (
            guard.later_readiness_rollup_handler_required
        ),
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(
                f"child_answer_consumption_guard_requires_{flag_name}"
            )

    forbidden_true_flags = {
        "consumes_child_answers": guard.consumes_child_answers,
        "completes_child_question_prerequisites": (
            guard.completes_child_question_prerequisites
        ),
        "rolls_prerequisite_readiness": guard.rolls_prerequisite_readiness,
        "builds_uphill_answers": guard.builds_uphill_answers,
        "consumes_uphill_answers": guard.consumes_uphill_answers,
        "marks_workflow_ready": guard.marks_workflow_ready,
        "accepts_provider_output_as_trusted_state": (
            guard.accepts_provider_output_as_trusted_state
        ),
        "mutates_trusted_state": guard.mutates_trusted_state,
        "mutates_agent_registry": guard.mutates_agent_registry,
        "mutates_workflow": guard.mutates_workflow,
        "mutates_node_metadata": guard.mutates_node_metadata,
        "creates_runtime_tasks": guard.creates_runtime_tasks,
        "mutates_runtime_topology": guard.mutates_runtime_topology,
        "mutates_objective_tree_structure": (
            guard.mutates_objective_tree_structure
        ),
        "recursive_execution_started": guard.recursive_execution_started,
        "calls_live_provider": guard.calls_live_provider,
        "routes_or_controls_judgment": guard.routes_or_controls_judgment,
        "organic_growth_enabled": guard.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blocking_flags.append(
                f"child_answer_consumption_guard_may_not_{flag_name}"
            )

    blocking_flags.extend(guard.blocking_flags)
    warning_flags.extend(guard.warning_flags)

    return ObjectiveAgentProviderChildAnswerConsumptionGuardValidation(
        version=OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_GUARD_VERSION,
        is_valid=not blocking_flags,
        guard_id=guard.guard_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )