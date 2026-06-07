from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_provider_candidate_runtime_intake import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_STATUS_BUILT,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_VERSION,
    ObjectiveAgentProviderCandidateRuntimeIntakePacket,
    validate_provider_candidate_runtime_intake_packet,
)
from objective_agent_runtime_executor import (
    ObjectiveAgentRuntimeStepHandler,
    make_runtime_step_handler_result,
)
from objective_agent_runtime_step import (
    ObjectiveAgentRuntimeStep,
)


# ============================================================
# PROJECT CRANKSHAFT V5.32.1
# PROVIDER CANDIDATE RUNTIME VISIBILITY HANDLER CONTRACT
# ============================================================
#
# What this module does:
# - Defines the first explicit runtime handler adapter for provider candidate
#   runtime intake packets.
# - Reads a V5.31.3 provider candidate runtime intake packet from a holder.
# - Converts it into runtime-visible provider candidate material.
# - Stores the visible material back into the holder.
# - Returns an executor-compatible handler result.
#
# Boundary:
# - Visibility handler only.
# - Does not consume child answers.
# - Does not complete child-question prerequisites.
# - Does not roll prerequisite readiness.
# - Does not build or consume uphill answers.
# - Does not mark workflow ready.
# - Does not mutate ObjectiveAgent registry.
# - Does not mutate workflow or node metadata.
# - Does not mutate ObjectiveTree structure.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.
# - Does not make provider output trusted state.


OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBILITY_HANDLER_VERSION = (
    "v5_32_1_provider_candidate_runtime_visibility_handler"
)

OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBILITY_HANDLER_KIND = (
    "objective_agent_provider_candidate_runtime_visibility_handler"
)

OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBILITY_HANDLER_STATUS_READY = (
    "provider_candidate_runtime_visibility_handler_ready"
)
OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBILITY_HANDLER_STATUS_BLOCKED = (
    "provider_candidate_runtime_visibility_handler_blocked"
)


OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_VERSION = (
    "v5_32_1_provider_candidate_runtime_visible_material"
)

OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_KIND = (
    "objective_agent_provider_candidate_runtime_visible_material"
)

OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_STATUS_VISIBLE = (
    "provider_candidate_runtime_visible"
)
OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_STATUS_BLOCKED = (
    "provider_candidate_runtime_visibility_blocked"
)


DEFAULT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_HOLDER_KEY = (
    "provider_candidate_runtime_intake"
)
DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY = (
    "provider_candidate_runtime_visible_material"
)


@dataclass(frozen=True)
class ObjectiveAgentProviderCandidateRuntimeVisibleMaterial:
    version: str
    visible: bool

    visible_material_id: str
    visible_material_kind: str
    status: str

    intake_id: str = ""
    intake_version: str = ""
    runtime_target: str = ""
    intended_runtime_handler: str = ""

    candidate_material_id: str = ""
    review_id: str = ""
    review_decision: str = ""

    probe_report_id: str = ""
    provider_mode: str = ""
    provider_name: str = ""
    model_name: str = ""

    provider_result_id: str = ""
    provider_result_status: str = ""
    provider_safety_reason: str = ""
    budget_trace_id: str = ""

    provider_text_preview: str = ""
    structured_payload_keys: list[str] = field(default_factory=list)
    prompt_token_estimate: int = 0
    provider_was_called: bool = False

    eligible_for_later_runtime_handler: bool = False
    runtime_handler_required_for_state_change: bool = True
    provider_output_remains_untrusted: bool = True

    # V5.32.1 intended behavior.
    runtime_visible_material_only: bool = True
    visibility_created_by_explicit_handler: bool = True
    preserves_intake_refs: bool = True
    preserves_review_refs: bool = True
    preserves_candidate_material_refs: bool = True
    preserves_provider_result_refs: bool = True
    preserves_provider_safety_refs: bool = True
    preserves_budget_trace_refs: bool = True
    requires_later_runtime_handler_for_consumption: bool = True

    # Explicit non-actions.
    accepted_as_trusted_state: bool = False
    consumes_child_answers: bool = False
    completes_child_question_prerequisites: bool = False
    rolls_prerequisite_readiness: bool = False
    builds_uphill_answers: bool = False
    consumes_uphill_answers: bool = False
    marks_workflow_ready: bool = False

    # Protected boundaries.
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
class ObjectiveAgentProviderCandidateRuntimeVisibilityValidation:
    version: str
    is_valid: bool

    object_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentProviderCandidateRuntimeVisibilityHandlerReport:
    version: str
    built: bool

    report_id: str
    report_kind: str
    status: str

    handler_id: str = ""
    intake_holder_key: str = ""
    visible_material_holder_key: str = ""

    expected_input_version: str = ""
    visible_material_version: str = ""

    exports_executor_handler: bool = True
    reads_intake_from_holder: bool = True
    stores_visible_material_in_holder: bool = True
    returns_executor_handler_result: bool = True

    # Protected boundaries.
    consumes_child_answers: bool = False
    completes_child_question_prerequisites: bool = False
    rolls_prerequisite_readiness: bool = False
    builds_uphill_answers: bool = False
    consumes_uphill_answers: bool = False
    marks_workflow_ready: bool = False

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

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def build_provider_candidate_runtime_visible_material(
    *,
    visible_material_id: str,
    intake_packet: ObjectiveAgentProviderCandidateRuntimeIntakePacket,
    metadata: Optional[dict[str, Any]] = None,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
) -> ObjectiveAgentProviderCandidateRuntimeVisibleMaterial:
    intake_validation = validate_provider_candidate_runtime_intake_packet(
        intake_packet
    )

    merged_warning_flags = [
        *list(warning_flags or []),
        *[
            f"runtime_intake:{flag}"
            for flag in intake_validation.warning_flags
        ],
    ]

    merged_blocking_flags = [
        *list(blocking_flags or []),
        *[
            f"runtime_intake:{flag}"
            for flag in intake_validation.blocking_flags
        ],
    ]

    if not _clean_text(visible_material_id):
        merged_blocking_flags.append("missing_provider_candidate_visible_material_id")

    if intake_packet.status != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_STATUS_BUILT:
        merged_blocking_flags.append("provider_candidate_visibility_requires_built_intake")

    if not intake_packet.eligible_for_later_runtime_handler:
        merged_blocking_flags.append(
            "provider_candidate_visibility_requires_later_handler_eligible_intake"
        )

    if not intake_packet.provider_output_remains_untrusted:
        merged_blocking_flags.append(
            "provider_candidate_visibility_requires_untrusted_provider_output"
        )

    if intake_packet.accepted_as_trusted_state:
        merged_blocking_flags.append(
            "provider_candidate_visibility_intake_may_not_be_trusted_state"
        )

    if intake_packet.mutates_trusted_state:
        merged_blocking_flags.append(
            "provider_candidate_visibility_intake_may_not_mutate_trusted_state"
        )

    visible = not merged_blocking_flags

    return ObjectiveAgentProviderCandidateRuntimeVisibleMaterial(
        version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_VERSION,
        visible=visible,
        visible_material_id=(
            _clean_text(visible_material_id)
            or "provider_candidate_runtime_visible_material"
        ),
        visible_material_kind=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_STATUS_VISIBLE
            if visible
            else OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_STATUS_BLOCKED
        ),
        intake_id=intake_packet.intake_id,
        intake_version=intake_packet.version,
        runtime_target=intake_packet.runtime_target,
        intended_runtime_handler=intake_packet.intended_runtime_handler,
        candidate_material_id=intake_packet.candidate_material_id,
        review_id=intake_packet.review_id,
        review_decision=intake_packet.review_decision,
        probe_report_id=intake_packet.probe_report_id,
        provider_mode=intake_packet.provider_mode,
        provider_name=intake_packet.provider_name,
        model_name=intake_packet.model_name,
        provider_result_id=intake_packet.provider_result_id,
        provider_result_status=intake_packet.provider_result_status,
        provider_safety_reason=intake_packet.provider_safety_reason,
        budget_trace_id=intake_packet.budget_trace_id,
        provider_text_preview=intake_packet.provider_text_preview,
        structured_payload_keys=list(intake_packet.structured_payload_keys),
        prompt_token_estimate=intake_packet.prompt_token_estimate,
        provider_was_called=intake_packet.provider_was_called,
        eligible_for_later_runtime_handler=intake_packet.eligible_for_later_runtime_handler,
        runtime_handler_required_for_state_change=True,
        provider_output_remains_untrusted=True,
        runtime_visible_material_only=True,
        visibility_created_by_explicit_handler=True,
        preserves_intake_refs=True,
        preserves_review_refs=True,
        preserves_candidate_material_refs=True,
        preserves_provider_result_refs=True,
        preserves_provider_safety_refs=True,
        preserves_budget_trace_refs=True,
        requires_later_runtime_handler_for_consumption=True,
        accepted_as_trusted_state=False,
        consumes_child_answers=False,
        completes_child_question_prerequisites=False,
        rolls_prerequisite_readiness=False,
        builds_uphill_answers=False,
        consumes_uphill_answers=False,
        marks_workflow_ready=False,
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
            "Provider candidate material is runtime-visible but remains untrusted and non-consuming."
            if visible
            else "Provider candidate runtime visibility was blocked."
        ),
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
        metadata=dict(metadata or {}),
    )


def validate_provider_candidate_runtime_visible_material(
    visible_material: Optional[ObjectiveAgentProviderCandidateRuntimeVisibleMaterial],
) -> ObjectiveAgentProviderCandidateRuntimeVisibilityValidation:
    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    if visible_material is None:
        return ObjectiveAgentProviderCandidateRuntimeVisibilityValidation(
            version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBILITY_HANDLER_VERSION,
            is_valid=False,
            blocking_flags=["missing_provider_candidate_runtime_visible_material"],
        )

    if (
        visible_material.version
        != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_VERSION
    ):
        blocking_flags.append("invalid_provider_candidate_visible_material_version")

    if not _clean_text(visible_material.visible_material_id):
        blocking_flags.append("missing_provider_candidate_visible_material_id")

    if (
        visible_material.visible_material_kind
        != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_KIND
    ):
        blocking_flags.append("invalid_provider_candidate_visible_material_kind")

    if not _clean_text(visible_material.intake_id):
        blocking_flags.append("missing_provider_candidate_visible_material_intake_id")

    if visible_material.intake_version != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_VERSION:
        blocking_flags.append("invalid_provider_candidate_visible_material_intake_version")

    if not visible_material.eligible_for_later_runtime_handler:
        blocking_flags.append("provider_candidate_visible_material_must_be_later_handler_eligible")

    if not visible_material.runtime_visible_material_only:
        blocking_flags.append("provider_candidate_visible_material_must_remain_visibility_only")

    if not visible_material.visibility_created_by_explicit_handler:
        blocking_flags.append("provider_candidate_visible_material_requires_explicit_handler")

    if not visible_material.provider_output_remains_untrusted:
        blocking_flags.append("provider_candidate_visible_material_output_must_remain_untrusted")

    if not visible_material.requires_later_runtime_handler_for_consumption:
        blocking_flags.append("provider_candidate_visible_material_must_require_later_consumption_handler")

    if visible_material.accepted_as_trusted_state:
        blocking_flags.append("v5_32_1_visible_material_may_not_accept_trusted_state")

    if visible_material.consumes_child_answers:
        blocking_flags.append("v5_32_1_visible_material_may_not_consume_child_answers")

    if visible_material.completes_child_question_prerequisites:
        blocking_flags.append(
            "v5_32_1_visible_material_may_not_complete_child_question_prerequisites"
        )

    if visible_material.rolls_prerequisite_readiness:
        blocking_flags.append("v5_32_1_visible_material_may_not_roll_prerequisite_readiness")

    if visible_material.builds_uphill_answers:
        blocking_flags.append("v5_32_1_visible_material_may_not_build_uphill_answers")

    if visible_material.consumes_uphill_answers:
        blocking_flags.append("v5_32_1_visible_material_may_not_consume_uphill_answers")

    if visible_material.marks_workflow_ready:
        blocking_flags.append("v5_32_1_visible_material_may_not_mark_workflow_ready")

    if visible_material.mutates_agent_registry:
        blocking_flags.append("v5_32_1_visible_material_may_not_mutate_agent_registry")

    if visible_material.mutates_workflow:
        blocking_flags.append("v5_32_1_visible_material_may_not_mutate_workflow")

    if visible_material.mutates_node_metadata:
        blocking_flags.append("v5_32_1_visible_material_may_not_mutate_node_metadata")

    if visible_material.creates_runtime_tasks:
        blocking_flags.append("v5_32_1_visible_material_may_not_create_runtime_tasks")

    if visible_material.mutates_runtime_topology:
        blocking_flags.append("v5_32_1_visible_material_may_not_mutate_runtime_topology")

    if visible_material.mutates_objective_tree_structure:
        blocking_flags.append(
            "v5_32_1_visible_material_may_not_mutate_objective_tree_structure"
        )

    if visible_material.recursive_execution_started:
        blocking_flags.append("v5_32_1_visible_material_may_not_start_recursive_execution")

    if visible_material.calls_live_provider:
        blocking_flags.append("v5_32_1_visible_material_may_not_call_live_provider")

    if visible_material.routes_or_controls_judgment:
        blocking_flags.append("v5_32_1_visible_material_may_not_route_or_control_judgment")

    if visible_material.organic_growth_enabled:
        blocking_flags.append("v5_32_1_visible_material_may_not_enable_organic_growth")

    merged_warning_flags = [
        *warning_flags,
        *list(visible_material.warning_flags),
    ]

    merged_blocking_flags = [
        *blocking_flags,
        *list(visible_material.blocking_flags),
    ]

    return ObjectiveAgentProviderCandidateRuntimeVisibilityValidation(
        version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBILITY_HANDLER_VERSION,
        is_valid=not merged_blocking_flags,
        object_id=visible_material.visible_material_id,
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
    )


def build_provider_candidate_runtime_visibility_handler_report(
    *,
    report_id: str = "v5_32_1_provider_candidate_runtime_visibility_handler_report",
    handler_id: str = "v5_32_1_provider_candidate_runtime_visibility_handler",
    intake_holder_key: str = DEFAULT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_HOLDER_KEY,
    visible_material_holder_key: str = DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY,
) -> ObjectiveAgentProviderCandidateRuntimeVisibilityHandlerReport:
    blocking_flags: list[str] = []

    if not _clean_text(report_id):
        blocking_flags.append("missing_provider_candidate_visibility_handler_report_id")

    if not _clean_text(handler_id):
        blocking_flags.append("missing_provider_candidate_visibility_handler_id")

    if not _clean_text(intake_holder_key):
        blocking_flags.append("missing_provider_candidate_visibility_intake_holder_key")

    if not _clean_text(visible_material_holder_key):
        blocking_flags.append("missing_provider_candidate_visibility_output_holder_key")

    built = not blocking_flags

    return ObjectiveAgentProviderCandidateRuntimeVisibilityHandlerReport(
        version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBILITY_HANDLER_VERSION,
        built=built,
        report_id=_clean_text(report_id) or "provider_candidate_visibility_handler_report",
        report_kind=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBILITY_HANDLER_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBILITY_HANDLER_STATUS_READY
            if built
            else OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBILITY_HANDLER_STATUS_BLOCKED
        ),
        handler_id=_clean_text(handler_id) or "provider_candidate_runtime_visibility_handler",
        intake_holder_key=_clean_text(intake_holder_key),
        visible_material_holder_key=_clean_text(visible_material_holder_key),
        expected_input_version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_VERSION,
        visible_material_version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_VERSION,
        exports_executor_handler=True,
        reads_intake_from_holder=True,
        stores_visible_material_in_holder=True,
        returns_executor_handler_result=True,
        consumes_child_answers=False,
        completes_child_question_prerequisites=False,
        rolls_prerequisite_readiness=False,
        builds_uphill_answers=False,
        consumes_uphill_answers=False,
        marks_workflow_ready=False,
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
            "Provider candidate runtime visibility handler contract is ready."
            if built
            else "Provider candidate runtime visibility handler contract was blocked."
        ),
        blocking_flags=blocking_flags,
    )


def make_provider_candidate_runtime_visibility_handler(
    *,
    holder: dict[str, Any],
    handler_id: str = "v5_32_1_provider_candidate_runtime_visibility_handler",
    intake_holder_key: str = DEFAULT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_HOLDER_KEY,
    visible_material_holder_key: str = DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY,
) -> ObjectiveAgentRuntimeStepHandler:
    def _handler(step: ObjectiveAgentRuntimeStep):
        intake_packet = holder.get(intake_holder_key)

        if intake_packet is None:
            return make_runtime_step_handler_result(
                handler_id=handler_id,
                succeeded=False,
                result_ref="",
                result_summary="Provider candidate runtime intake packet missing from holder.",
                mutated_agent_registry=False,
                mutated_workflow=False,
                mutated_node_metadata=False,
                created_runtime_tasks=False,
                mutated_runtime_topology=False,
                mutated_objective_tree_structure=False,
                started_recursive_execution=False,
                called_live_provider=False,
                routed_or_controlled_judgment=False,
                blocking_flags=["missing_provider_candidate_runtime_intake_packet"],
            )

        visible_material = build_provider_candidate_runtime_visible_material(
            visible_material_id=(
                f"visible_provider_candidate_{getattr(intake_packet, 'intake_id', 'unknown')}"
            ),
            intake_packet=intake_packet,
            metadata={
                "runtime_step_id": getattr(step, "step_id", ""),
                "runtime_step_type": getattr(step, "step_type", ""),
                "handler_id": handler_id,
            },
        )

        holder[visible_material_holder_key] = visible_material

        validation = validate_provider_candidate_runtime_visible_material(
            visible_material
        )

        return make_runtime_step_handler_result(
            handler_id=handler_id,
            succeeded=validation.is_valid,
            result_ref=visible_material.visible_material_id,
            result_summary=visible_material.message,
            mutated_agent_registry=False,
            mutated_workflow=False,
            mutated_node_metadata=False,
            created_runtime_tasks=False,
            mutated_runtime_topology=False,
            mutated_objective_tree_structure=False,
            started_recursive_execution=False,
            called_live_provider=False,
            routed_or_controlled_judgment=False,
            warning_flags=validation.warning_flags,
            blocking_flags=validation.blocking_flags,
            metadata={
                "visible_material_holder_key": visible_material_holder_key,
                "intake_holder_key": intake_holder_key,
                "visible_material_status": visible_material.status,
                "provider_output_remains_untrusted": visible_material.provider_output_remains_untrusted,
                "requires_later_runtime_handler_for_consumption": (
                    visible_material.requires_later_runtime_handler_for_consumption
                ),
            },
        )

    return _handler


def validate_provider_candidate_runtime_visibility_handler_report(
    report: Optional[ObjectiveAgentProviderCandidateRuntimeVisibilityHandlerReport],
) -> ObjectiveAgentProviderCandidateRuntimeVisibilityValidation:
    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    if report is None:
        return ObjectiveAgentProviderCandidateRuntimeVisibilityValidation(
            version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBILITY_HANDLER_VERSION,
            is_valid=False,
            blocking_flags=["missing_provider_candidate_visibility_handler_report"],
        )

    if report.version != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBILITY_HANDLER_VERSION:
        blocking_flags.append("invalid_provider_candidate_visibility_handler_version")

    if not report.built:
        blocking_flags.append("provider_candidate_visibility_handler_report_not_built")

    if not _clean_text(report.handler_id):
        blocking_flags.append("missing_provider_candidate_visibility_handler_id")

    if not report.exports_executor_handler:
        blocking_flags.append("provider_candidate_visibility_handler_must_export_executor_handler")

    if not report.reads_intake_from_holder:
        blocking_flags.append("provider_candidate_visibility_handler_must_read_intake")

    if not report.stores_visible_material_in_holder:
        blocking_flags.append("provider_candidate_visibility_handler_must_store_visible_material")

    if not report.returns_executor_handler_result:
        blocking_flags.append("provider_candidate_visibility_handler_must_return_executor_result")

    if report.consumes_child_answers:
        blocking_flags.append("v5_32_1_visibility_handler_may_not_consume_child_answers")

    if report.completes_child_question_prerequisites:
        blocking_flags.append(
            "v5_32_1_visibility_handler_may_not_complete_child_question_prerequisites"
        )

    if report.rolls_prerequisite_readiness:
        blocking_flags.append("v5_32_1_visibility_handler_may_not_roll_prerequisite_readiness")

    if report.mutates_workflow:
        blocking_flags.append("v5_32_1_visibility_handler_may_not_mutate_workflow")

    if report.mutates_node_metadata:
        blocking_flags.append("v5_32_1_visibility_handler_may_not_mutate_node_metadata")

    if report.creates_runtime_tasks:
        blocking_flags.append("v5_32_1_visibility_handler_may_not_create_runtime_tasks")

    if report.mutates_runtime_topology:
        blocking_flags.append("v5_32_1_visibility_handler_may_not_mutate_runtime_topology")

    if report.mutates_objective_tree_structure:
        blocking_flags.append(
            "v5_32_1_visibility_handler_may_not_mutate_objective_tree_structure"
        )

    if report.calls_live_provider:
        blocking_flags.append("v5_32_1_visibility_handler_may_not_call_live_provider")

    if report.routes_or_controls_judgment:
        blocking_flags.append("v5_32_1_visibility_handler_may_not_route_or_control_judgment")

    if report.organic_growth_enabled:
        blocking_flags.append("v5_32_1_visibility_handler_may_not_enable_organic_growth")

    merged_warning_flags = [
        *warning_flags,
        *list(report.warning_flags),
    ]

    merged_blocking_flags = [
        *blocking_flags,
        *list(report.blocking_flags),
    ]

    return ObjectiveAgentProviderCandidateRuntimeVisibilityValidation(
        version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBILITY_HANDLER_VERSION,
        is_valid=not merged_blocking_flags,
        object_id=report.report_id,
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
    )


def objective_agent_provider_candidate_runtime_visibility_boundary_summary() -> list[str]:
    return [
        "V5.32.1 defines a provider candidate runtime visibility handler.",
        "It reads a V5.31.3 runtime intake packet from a runtime holder.",
        "It creates runtime-visible provider candidate material through an explicit handler.",
        "It stores visible material back into the holder.",
        "It returns an executor-compatible handler result.",
        "It keeps provider output untrusted.",
        "It requires a later runtime handler before child-answer consumption or state mutation.",
        "It does not consume child answers.",
        "It does not complete child-question prerequisites.",
        "It does not roll prerequisite readiness.",
        "It does not build or consume uphill answers.",
        "It does not mark workflow ready.",
        "It does not mutate ObjectiveAgent registry.",
        "It does not mutate workflow or node metadata.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not mutate ObjectiveTree structure.",
        "It does not recursively execute.",
        "It does not call live Ollama/provider.",
        "It does not route or control Artificial Judgment.",
        "It does not enable organic growth.",
        "It does not make provider output trusted state.",
    ]