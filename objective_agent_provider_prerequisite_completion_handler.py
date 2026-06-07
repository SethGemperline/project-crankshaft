from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_prerequisite_runtime import (
    OBJECTIVE_AGENT_PREREQUISITE_RUNTIME_VERSION,
    OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE,
    OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION,
    ObjectiveAgentBidirectionalGrowthWorkflowUnit,
    mark_bidirectional_workflow_prerequisite_complete,
    validate_bidirectional_growth_workflow_unit,
)
from objective_agent_provider_child_answer_consumption_handler import (
    DEFAULT_PROVIDER_CHILD_ANSWER_CONSUMPTION_RESULT_HOLDER_KEY,
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_STATUS_CONSUMED,
    ObjectiveAgentProviderChildAnswerConsumptionHandlerResult,
    validate_provider_child_answer_consumption_handler_result,
)
from objective_agent_provider_prerequisite_completion_binding import (
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_BINDING_STATUS_BOUND,
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_BINDING_VERSION,
    ObjectiveAgentProviderPrerequisiteCompletionBinding,
    validate_provider_prerequisite_completion_binding,
)
from objective_agent_runtime_executor import (
    ObjectiveAgentRuntimeStepHandler,
    make_runtime_step_handler_result,
)


# ============================================================
# PROJECT CRANKSHAFT V5.35.5
# EXACT PROVIDER PREREQUISITE COMPLETION HANDLER
# ============================================================
#
# What this module does:
# - Reads a V5.35.2 exact prerequisite completion binding.
# - Reads a V5.35.4 provider child-answer consumption result.
# - Completes exactly one bound child-question prerequisite ref.
# - Stores the updated workflow and completion result in safe holder keys.
#
# Boundary:
# - Completes one exact child-question prerequisite.
# - Requires prior provider-derived child-answer consumption.
# - Does not consume child answers.
# - Does not route child questions.
# - Does not build child-answer packets.
# - Does not build or consume uphill answers.
# - Does not mark workflow ready by shortcut.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.


OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_HANDLER_VERSION = (
    "v5_35_5_provider_prerequisite_completion_handler"
)

OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_HANDLER_ID = (
    "v5_35_5_provider_prerequisite_completion_handler"
)

OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_RESULT_KIND = (
    "objective_agent_provider_prerequisite_completion_result"
)

OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_STATUS_COMPLETE = (
    "provider_exact_prerequisite_complete"
)
OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_STATUS_BLOCKED = (
    "provider_exact_prerequisite_completion_blocked"
)

DEFAULT_PROVIDER_PREREQUISITE_COMPLETION_BINDING_HOLDER_KEY = (
    "provider_prerequisite_completion_binding"
)
DEFAULT_PROVIDER_PREREQUISITE_COMPLETION_RESULT_HOLDER_KEY = (
    "provider_prerequisite_completion_result"
)
DEFAULT_PROVIDER_UPDATED_WORKFLOW_HOLDER_KEY = "provider_updated_workflow"
DEFAULT_BIDIRECTIONAL_WORKFLOW_HOLDER_KEY = "bidirectional_workflow"


@dataclass(frozen=True)
class ObjectiveAgentProviderPrerequisiteCompletionRecord:
    prerequisite_id: str
    prerequisite_type: str

    completion_attempted: bool
    completed: bool

    status_before: str = ""
    status_after: str = ""

    packet_id: str = ""
    question_id: str = ""
    question_ref: str = ""
    prerequisite_ref: str = ""

    parent_node_id: str = ""
    child_node_id: str = ""

    result_ref: str = ""
    source_consumption_result_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentProviderPrerequisiteCompletionResult:
    version: str
    completed: bool

    result_id: str
    result_kind: str
    status: str

    handler_id: str = OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_HANDLER_ID

    workflow_id: str = ""
    workflow_version: str = ""
    workflow_status_before: str = ""
    workflow_status_after: str = ""

    source_node_id: str = ""
    source_node_label: str = ""

    binding_id: str = ""
    source_consumption_result_id: str = ""

    packet_id: str = ""
    question_id: str = ""
    question_ref: str = ""
    prerequisite_ref: str = ""
    prerequisite_completion_target_ref: str = ""

    complete_prerequisite_count_before: int = 0
    complete_prerequisite_count_after: int = 0
    pending_prerequisite_count_before: int = 0
    pending_prerequisite_count_after: int = 0

    completed_prerequisite_count: int = 0
    completed_prerequisite_ids: list[str] = field(default_factory=list)

    completion_record: Optional[ObjectiveAgentProviderPrerequisiteCompletionRecord] = None
    updated_workflow: Optional[ObjectiveAgentBidirectionalGrowthWorkflowUnit] = None

    # V5.35.5 intended mutation.
    completes_child_question_prerequisites: bool = True
    completes_exact_bound_prerequisite_only: bool = True
    requires_prior_provider_child_answer_consumption: bool = True
    uses_prerequisite_runtime_completion_helper: bool = True
    stores_updated_workflow_in_holder: bool = True

    # Still separate/deferred.
    consumes_child_answers: bool = False
    rolls_prerequisite_readiness: bool = False
    builds_uphill_answers: bool = False
    consumes_uphill_answers: bool = False
    marks_workflow_ready: bool = False

    # Protected boundaries.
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
        payload = asdict(self)

        if self.completion_record is not None:
            payload["completion_record"] = self.completion_record.to_dict()

        if self.updated_workflow is not None:
            payload["updated_workflow"] = self.updated_workflow.to_dict()

        return payload


@dataclass(frozen=True)
class ObjectiveAgentProviderPrerequisiteCompletionValidation:
    version: str
    is_valid: bool

    result_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _ref_by_id(
    workflow: ObjectiveAgentBidirectionalGrowthWorkflowUnit,
    prerequisite_id: str,
):
    cleaned_id = _clean_text(prerequisite_id)

    for ref in list(workflow.prerequisite_refs or []):
        if ref.prerequisite_id == cleaned_id:
            return ref

    return None


def _blocked_result(
    *,
    result_id: str,
    workflow: Optional[ObjectiveAgentBidirectionalGrowthWorkflowUnit] = None,
    binding: Optional[ObjectiveAgentProviderPrerequisiteCompletionBinding] = None,
    consumption_result: Optional[ObjectiveAgentProviderChildAnswerConsumptionHandlerResult] = None,
    message: str,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
) -> ObjectiveAgentProviderPrerequisiteCompletionResult:
    return ObjectiveAgentProviderPrerequisiteCompletionResult(
        version=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_HANDLER_VERSION,
        completed=False,
        result_id=_clean_text(result_id) or "provider_prerequisite_completion_result",
        result_kind=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_RESULT_KIND,
        status=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_STATUS_BLOCKED,
        workflow_id=_clean_text(getattr(workflow, "workflow_id", "")),
        workflow_version=_clean_text(getattr(workflow, "version", "")),
        workflow_status_before=_clean_text(getattr(workflow, "status", "")),
        workflow_status_after=_clean_text(getattr(workflow, "status", "")),
        source_node_id=_clean_text(getattr(workflow, "source_node_id", "")),
        source_node_label=_clean_text(getattr(workflow, "source_node_label", "")),
        binding_id=_clean_text(getattr(binding, "binding_id", "")),
        source_consumption_result_id=_clean_text(
            getattr(consumption_result, "result_id", "")
        ),
        packet_id=_clean_text(getattr(binding, "packet_id", "")),
        question_id=_clean_text(getattr(binding, "question_id", "")),
        question_ref=_clean_text(getattr(binding, "question_ref", "")),
        prerequisite_ref=_clean_text(getattr(binding, "prerequisite_ref", "")),
        prerequisite_completion_target_ref=_clean_text(
            getattr(binding, "prerequisite_completion_target_ref", "")
        ),
        complete_prerequisite_count_before=int(
            getattr(workflow, "complete_prerequisite_count", 0) or 0
        ),
        complete_prerequisite_count_after=int(
            getattr(workflow, "complete_prerequisite_count", 0) or 0
        ),
        pending_prerequisite_count_before=int(
            getattr(workflow, "pending_prerequisite_count", 0) or 0
        ),
        pending_prerequisite_count_after=int(
            getattr(workflow, "pending_prerequisite_count", 0) or 0
        ),
        completed_prerequisite_count=0,
        completes_child_question_prerequisites=False,
        completes_exact_bound_prerequisite_only=False,
        requires_prior_provider_child_answer_consumption=True,
        uses_prerequisite_runtime_completion_helper=False,
        stores_updated_workflow_in_holder=False,
        message=message,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags or []),
    )


def complete_exact_provider_child_question_prerequisite(
    *,
    workflow: Optional[ObjectiveAgentBidirectionalGrowthWorkflowUnit],
    binding: Optional[ObjectiveAgentProviderPrerequisiteCompletionBinding],
    consumption_result: Optional[ObjectiveAgentProviderChildAnswerConsumptionHandlerResult],
    result_id: str = "v5_35_5_provider_prerequisite_completion_result",
) -> ObjectiveAgentProviderPrerequisiteCompletionResult:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if workflow is None:
        blocking_flags.append("missing_bidirectional_workflow")
    else:
        if workflow.version != OBJECTIVE_AGENT_PREREQUISITE_RUNTIME_VERSION:
            blocking_flags.append("invalid_bidirectional_workflow_version")

        workflow_validation = validate_bidirectional_growth_workflow_unit(workflow)
        warning_flags.extend(
            f"bidirectional_workflow:{flag}"
            for flag in workflow_validation.warning_flags
        )
        blocking_flags.extend(
            f"bidirectional_workflow:{flag}"
            for flag in workflow_validation.blocking_flags
        )

    binding_validation = validate_provider_prerequisite_completion_binding(binding)
    warning_flags.extend(
        f"provider_prerequisite_completion_binding:{flag}"
        for flag in binding_validation.warning_flags
    )
    blocking_flags.extend(
        f"provider_prerequisite_completion_binding:{flag}"
        for flag in binding_validation.blocking_flags
    )

    consumption_validation = validate_provider_child_answer_consumption_handler_result(
        consumption_result
    )
    warning_flags.extend(
        f"provider_child_answer_consumption:{flag}"
        for flag in consumption_validation.warning_flags
    )
    blocking_flags.extend(
        f"provider_child_answer_consumption:{flag}"
        for flag in consumption_validation.blocking_flags
    )

    if binding is None:
        blocking_flags.append("missing_provider_prerequisite_completion_binding")
    else:
        if binding.version != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_BINDING_VERSION:
            blocking_flags.append("provider_prerequisite_completion_requires_v5_35_2_binding")

        if binding.status != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_BINDING_STATUS_BOUND:
            blocking_flags.append("provider_prerequisite_completion_requires_bound_binding")

    if consumption_result is None:
        blocking_flags.append("missing_provider_child_answer_consumption_result")
    else:
        if not consumption_result.consumed:
            blocking_flags.append("provider_child_answer_consumption_result_not_consumed")

        if consumption_result.status != OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_STATUS_CONSUMED:
            blocking_flags.append("provider_child_answer_consumption_status_not_consumed")

    if workflow is not None and binding is not None:
        target_ref = _ref_by_id(
            workflow,
            binding.prerequisite_completion_target_ref,
        )

        if target_ref is None:
            blocking_flags.append(
                "provider_prerequisite_completion_target_not_in_workflow"
            )
        else:
            if target_ref.prerequisite_type != OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION:
                blocking_flags.append(
                    "provider_prerequisite_completion_target_not_child_question"
                )

            if target_ref.status == OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE:
                blocking_flags.append(
                    "provider_prerequisite_completion_target_already_complete"
                )

        if binding.prerequisite_completion_target_ref != binding.prerequisite_ref:
            blocking_flags.append(
                "provider_prerequisite_completion_target_must_match_bound_ref"
            )

    if binding is not None and consumption_result is not None:
        mismatch_checks = {
            "packet_id": (binding.packet_id, consumption_result.packet_id),
            "question_id": (binding.question_id, consumption_result.question_id),
            "question_ref": (binding.question_ref, consumption_result.question_ref),
            "prerequisite_ref": (
                binding.prerequisite_ref,
                consumption_result.prerequisite_ref,
            ),
            "parent_node_id": (
                binding.parent_node_id,
                consumption_result.parent_node_id,
            ),
            "child_node_id": (
                binding.child_node_id,
                consumption_result.child_node_id,
            ),
        }

        for field_name, values in mismatch_checks.items():
            binding_value, result_value = values

            if _clean_text(binding_value) != _clean_text(result_value):
                blocking_flags.append(
                    f"provider_prerequisite_completion_consumption_mismatch_{field_name}"
                )

    if blocking_flags:
        return _blocked_result(
            result_id=result_id,
            workflow=workflow,
            binding=binding,
            consumption_result=consumption_result,
            message="Provider prerequisite completion was blocked before workflow update.",
            warning_flags=warning_flags,
            blocking_flags=blocking_flags,
        )

    assert workflow is not None
    assert binding is not None
    assert consumption_result is not None

    ref_before = _ref_by_id(workflow, binding.prerequisite_completion_target_ref)
    status_before = _clean_text(getattr(ref_before, "status", ""))

    updated_workflow = mark_bidirectional_workflow_prerequisite_complete(
        workflow=workflow,
        prerequisite_id=binding.prerequisite_completion_target_ref,
        result_ref=consumption_result.packet_id,
    )

    ref_after = _ref_by_id(updated_workflow, binding.prerequisite_completion_target_ref)
    status_after = _clean_text(getattr(ref_after, "status", ""))

    completed = bool(
        status_after == OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE
        and status_before != OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE
    )

    completion_record = ObjectiveAgentProviderPrerequisiteCompletionRecord(
        prerequisite_id=binding.prerequisite_completion_target_ref,
        prerequisite_type=_clean_text(getattr(ref_after, "prerequisite_type", "")),
        completion_attempted=True,
        completed=completed,
        status_before=status_before,
        status_after=status_after,
        packet_id=consumption_result.packet_id,
        question_id=consumption_result.question_id,
        question_ref=consumption_result.question_ref,
        prerequisite_ref=binding.prerequisite_ref,
        parent_node_id=consumption_result.parent_node_id,
        child_node_id=consumption_result.child_node_id,
        result_ref=consumption_result.packet_id,
        source_consumption_result_id=consumption_result.result_id,
    )

    return ObjectiveAgentProviderPrerequisiteCompletionResult(
        version=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_HANDLER_VERSION,
        completed=completed,
        result_id=_clean_text(result_id) or "provider_prerequisite_completion_result",
        result_kind=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_RESULT_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_STATUS_COMPLETE
            if completed
            else OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_STATUS_BLOCKED
        ),
        workflow_id=updated_workflow.workflow_id,
        workflow_version=updated_workflow.version,
        workflow_status_before=workflow.status,
        workflow_status_after=updated_workflow.status,
        source_node_id=updated_workflow.source_node_id,
        source_node_label=updated_workflow.source_node_label,
        binding_id=binding.binding_id,
        source_consumption_result_id=consumption_result.result_id,
        packet_id=consumption_result.packet_id,
        question_id=consumption_result.question_id,
        question_ref=consumption_result.question_ref,
        prerequisite_ref=binding.prerequisite_ref,
        prerequisite_completion_target_ref=binding.prerequisite_completion_target_ref,
        complete_prerequisite_count_before=workflow.complete_prerequisite_count,
        complete_prerequisite_count_after=updated_workflow.complete_prerequisite_count,
        pending_prerequisite_count_before=workflow.pending_prerequisite_count,
        pending_prerequisite_count_after=updated_workflow.pending_prerequisite_count,
        completed_prerequisite_count=1 if completed else 0,
        completed_prerequisite_ids=(
            [binding.prerequisite_completion_target_ref]
            if completed
            else []
        ),
        completion_record=completion_record,
        updated_workflow=updated_workflow,
        completes_child_question_prerequisites=True,
        completes_exact_bound_prerequisite_only=True,
        requires_prior_provider_child_answer_consumption=True,
        uses_prerequisite_runtime_completion_helper=True,
        stores_updated_workflow_in_holder=True,
        consumes_child_answers=False,
        rolls_prerequisite_readiness=False,
        builds_uphill_answers=False,
        consumes_uphill_answers=False,
        marks_workflow_ready=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        routes_or_controls_judgment=False,
        organic_growth_enabled=False,
        message=(
            "Provider-derived child-answer consumption completed the exact bound prerequisite."
            if completed
            else "Provider prerequisite completion did not complete."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "completion_target_ref": binding.prerequisite_completion_target_ref,
            "packet_id": consumption_result.packet_id,
            "question_ref": consumption_result.question_ref,
            "completed_exact_bound_prerequisite_only": True,
            "consumes_child_answers": False,
            "rolls_prerequisite_readiness": False,
            "marks_workflow_ready": False,
            "next_milestone": "V5.35.6 consumption and completion trace matrix",
        },
    )


def validate_provider_prerequisite_completion_result(
    result: Optional[ObjectiveAgentProviderPrerequisiteCompletionResult],
) -> ObjectiveAgentProviderPrerequisiteCompletionValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if result is None:
        return ObjectiveAgentProviderPrerequisiteCompletionValidation(
            version=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_HANDLER_VERSION,
            is_valid=False,
            blocking_flags=["missing_provider_prerequisite_completion_result"],
        )

    if result.version != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_HANDLER_VERSION:
        blocking_flags.append("invalid_provider_prerequisite_completion_result_version")

    if not _clean_text(result.result_id):
        blocking_flags.append("missing_provider_prerequisite_completion_result_id")

    if result.result_kind != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_RESULT_KIND:
        blocking_flags.append("invalid_provider_prerequisite_completion_result_kind")

    if result.completed:
        if result.status != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_STATUS_COMPLETE:
            blocking_flags.append("completed_provider_prerequisite_must_have_complete_status")

        if result.completed_prerequisite_count != 1:
            blocking_flags.append("provider_prerequisite_completion_must_complete_exactly_one")

        if result.completed_prerequisite_ids != [result.prerequisite_completion_target_ref]:
            blocking_flags.append("provider_prerequisite_completion_ids_must_match_target_ref")

        if result.completion_record is None:
            blocking_flags.append("completed_provider_prerequisite_requires_record")

        if result.updated_workflow is None:
            blocking_flags.append("completed_provider_prerequisite_requires_updated_workflow")

        if result.complete_prerequisite_count_after <= result.complete_prerequisite_count_before:
            blocking_flags.append("provider_prerequisite_completion_count_did_not_increase")

    if not result.completed:
        if result.status != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_STATUS_BLOCKED:
            blocking_flags.append("blocked_provider_prerequisite_must_have_blocked_status")

    required_true_flags = {
        "completes_exact_bound_prerequisite_only": (
            result.completes_exact_bound_prerequisite_only
        ),
        "requires_prior_provider_child_answer_consumption": (
            result.requires_prior_provider_child_answer_consumption
        ),
    }

    if result.completed:
        required_true_flags["completes_child_question_prerequisites"] = (
            result.completes_child_question_prerequisites
        )
        required_true_flags["uses_prerequisite_runtime_completion_helper"] = (
            result.uses_prerequisite_runtime_completion_helper
        )
        required_true_flags["stores_updated_workflow_in_holder"] = (
            result.stores_updated_workflow_in_holder
        )

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(f"provider_prerequisite_completion_requires_{flag_name}")

    forbidden_true_flags = {
        "consumes_child_answers": result.consumes_child_answers,
        "rolls_prerequisite_readiness": result.rolls_prerequisite_readiness,
        "builds_uphill_answers": result.builds_uphill_answers,
        "consumes_uphill_answers": result.consumes_uphill_answers,
        "marks_workflow_ready": result.marks_workflow_ready,
        "creates_runtime_tasks": result.creates_runtime_tasks,
        "mutates_runtime_topology": result.mutates_runtime_topology,
        "mutates_objective_tree_structure": result.mutates_objective_tree_structure,
        "recursive_execution_started": result.recursive_execution_started,
        "calls_live_provider": result.calls_live_provider,
        "routes_or_controls_judgment": result.routes_or_controls_judgment,
        "organic_growth_enabled": result.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blocking_flags.append(f"provider_prerequisite_completion_may_not_{flag_name}")

    blocking_flags.extend(result.blocking_flags)
    warning_flags.extend(result.warning_flags)

    return ObjectiveAgentProviderPrerequisiteCompletionValidation(
        version=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_HANDLER_VERSION,
        is_valid=not blocking_flags,
        result_id=result.result_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def make_provider_prerequisite_completion_handler(
    *,
    holder: dict[str, Any],
    handler_id: str = OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_HANDLER_ID,
    workflow_holder_key: str = DEFAULT_BIDIRECTIONAL_WORKFLOW_HOLDER_KEY,
    binding_holder_key: str = DEFAULT_PROVIDER_PREREQUISITE_COMPLETION_BINDING_HOLDER_KEY,
    consumption_result_holder_key: str = DEFAULT_PROVIDER_CHILD_ANSWER_CONSUMPTION_RESULT_HOLDER_KEY,
    completion_result_holder_key: str = DEFAULT_PROVIDER_PREREQUISITE_COMPLETION_RESULT_HOLDER_KEY,
    updated_workflow_holder_key: str = DEFAULT_PROVIDER_UPDATED_WORKFLOW_HOLDER_KEY,
) -> ObjectiveAgentRuntimeStepHandler:
    def _handler(step):
        workflow = holder.get(workflow_holder_key)
        binding = holder.get(binding_holder_key)
        consumption_result = holder.get(consumption_result_holder_key)

        result = complete_exact_provider_child_question_prerequisite(
            workflow=workflow,
            binding=binding,
            consumption_result=consumption_result,
            result_id=f"provider_prerequisite_completion_{getattr(step, 'step_id', '')}",
        )

        holder[completion_result_holder_key] = result

        if result.updated_workflow is not None:
            holder[updated_workflow_holder_key] = result.updated_workflow
            holder[workflow_holder_key] = result.updated_workflow

        validation = validate_provider_prerequisite_completion_result(result)

        return make_runtime_step_handler_result(
            handler_id=handler_id,
            succeeded=validation.is_valid,
            result_ref=result.result_id,
            result_summary=result.message,
            mutated_agent_registry=False,
            mutated_workflow=result.completed,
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
                "handler_version": (
                    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_HANDLER_VERSION
                ),
                "completed_prerequisite_ids": list(result.completed_prerequisite_ids),
                "completed_exact_bound_prerequisite_only": (
                    result.completes_exact_bound_prerequisite_only
                ),
                "consumes_child_answers": result.consumes_child_answers,
                "completes_child_question_prerequisites": (
                    result.completes_child_question_prerequisites
                ),
                "rolls_prerequisite_readiness": result.rolls_prerequisite_readiness,
                "marks_workflow_ready": result.marks_workflow_ready,
            },
        )

    return _handler