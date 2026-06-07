from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from typing import Any

from objective_agent_answer_shaped_artifact import build_answer_shaped_artifact
from objective_agent_provider_answer_consumption_contract import (
    build_provider_child_answer_consumption_contract,
)
from objective_agent_provider_answer_packet_builder import (
    build_provider_answer_packet_contract,
    build_provider_derived_child_answer_packet_from_binding,
)
from objective_agent_provider_answer_ref_binding import build_provider_answer_ref_binding
from objective_agent_provider_candidate_consumption_non_completion_proof import (
    make_provider_candidate_consumption_non_completion_visible_material_fixture,
)
from objective_agent_provider_child_answer_consumption_guard import (
    build_provider_child_answer_consumption_guard,
)
from objective_agent_provider_child_answer_consumption_handler import (
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_STATUS_CONSUMED,
    consume_provider_child_answer_packet_at_parent,
    validate_provider_child_answer_consumption_handler_result,
)
from objective_agent_provider_prerequisite_completion_binding import (
    build_provider_prerequisite_completion_binding,
)
from objective_agent_provider_prerequisite_completion_handler import (
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_STATUS_COMPLETE,
    complete_exact_provider_child_question_prerequisite,
    validate_provider_prerequisite_completion_result,
)
from objective_agent_prerequisite_runtime import (
    OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING,
    OBJECTIVE_AGENT_PREREQUISITE_STATUS_PENDING,
    OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION,
    OBJECTIVE_AGENT_PREREQUISITE_TYPE_LEAF_NEED,
    ObjectiveAgentPrerequisiteRuntimeRef,
    build_bidirectional_growth_workflow_unit,
)
from objective_agent_registry import make_objective_agent_registry
from objective_tree import ObjectiveTree, ObjectiveTreeNode


# ============================================================
# PROJECT CRANKSHAFT V5.35.6
# PROVIDER CONSUMPTION + COMPLETION TRACE MATRIX
# ============================================================
#
# What this module does:
# - Traces the V5.35 provider-derived child-answer consumption path.
# - Traces exact bound prerequisite completion after consumption.
# - Traces missing/blocked guard, duplicate/stale guard, unconsumed result,
#   wrong prerequisite target, and already-complete prerequisite.
#
# Boundary:
# - Trace/proof report only.
# - May trace child-answer consumption.
# - May trace exact prerequisite completion.
# - Does not roll prerequisite readiness.
# - Does not build or consume uphill answers.
# - Does not mark workflow ready.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.


OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_MATRIX_VERSION = (
    "v5_35_6_provider_consumption_completion_trace_matrix"
)

OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_MATRIX_KIND = (
    "objective_agent_provider_consumption_completion_trace_matrix"
)

OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_MATRIX_STATUS_PASSED = (
    "provider_consumption_completion_trace_matrix_passed"
)
OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_MATRIX_STATUS_BLOCKED = (
    "provider_consumption_completion_trace_matrix_blocked"
)


OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_CONSUMPTION_SUCCESS = (
    "provider_child_answer_consumption_success"
)
OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_COMPLETION_SUCCESS = (
    "provider_exact_prerequisite_completion_success"
)
OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_MISSING_GUARD = (
    "missing_consumption_guard_blocked"
)
OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_DUPLICATE_GUARD = (
    "duplicate_consumption_guard_blocked"
)
OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_UNCONSUMED_RESULT = (
    "unconsumed_result_completion_blocked"
)
OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_WRONG_PREREQUISITE = (
    "wrong_prerequisite_target_blocked"
)
OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_ALREADY_COMPLETE = (
    "already_complete_prerequisite_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentProviderConsumptionCompletionTraceRecord:
    outcome_id: str
    outcome_label: str

    passed: bool
    expected_pass: bool

    consumption_result_id: str = ""
    consumption_status: str = ""
    child_answer_consumed: bool = False

    completion_result_id: str = ""
    completion_status: str = ""
    prerequisite_completed: bool = False

    packet_id: str = ""
    question_id: str = ""
    question_ref: str = ""
    prerequisite_ref: str = ""
    completed_prerequisite_ids: list[str] = field(default_factory=list)

    workflow_status_after: str = ""
    complete_prerequisite_count_after: int = 0
    pending_prerequisite_count_after: int = 0

    # Allowed by V5.35.
    consumes_child_answers: bool = False
    completes_child_question_prerequisites: bool = False

    # Still forbidden/deferred.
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

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentProviderConsumptionCompletionTraceMatrixReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    total_trace_records: int = 0
    expected_pass_count: int = 0
    expected_blocked_count: int = 0
    observed_pass_count: int = 0
    observed_blocked_count: int = 0

    all_expected_outcomes_observed: bool = False
    all_records_preserve_no_readiness_rollup_boundary: bool = False
    all_records_preserve_protected_boundaries: bool = False

    trace_records: list[ObjectiveAgentProviderConsumptionCompletionTraceRecord] = field(
        default_factory=list
    )

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentProviderConsumptionCompletionTraceMatrixValidation:
    version: str
    is_valid: bool

    report_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _make_tree():
    parent = ObjectiveTreeNode(
        objective_node_id="parent_node",
        label="Parent Node",
        parent_objective_node_id=None,
        child_objective_node_ids=["child_node"],
        depth=0,
        status="active",
    )
    child = ObjectiveTreeNode(
        objective_node_id="child_node",
        label="Child Node",
        parent_objective_node_id="parent_node",
        child_objective_node_ids=[],
        depth=1,
        status="active",
    )

    return ObjectiveTree(
        tree_id="v5_35_6_tree",
        label="V5.35.6 Tree",
        root_objective_node_id="parent_node",
        nodes_by_id={
            "parent_node": parent,
            "child_node": child,
        },
    )


def _make_artifact():
    return build_answer_shaped_artifact(
        artifact_id="v5_35_6_answer_shaped_artifact",
        visible_material=make_provider_candidate_consumption_non_completion_visible_material_fixture(
            visible_material_id="v5_35_6_visible_provider_candidate"
        ),
    )


def _make_packet_contract():
    return build_provider_answer_packet_contract(
        contract_id="v5_35_6_answer_packet_contract",
        artifact=_make_artifact(),
        source_node_id="parent_node",
        source_node_label="Parent Node",
        target_node_id="child_node",
        target_node_label="Child Node",
        question_id="question_035_006",
        question_ref="routed_question_ref_035_006",
        question_text="What should the child answer for V5.35.6?",
        prerequisite_ref="prereq_child_question_v5_35_6_planned_question",
    )


def _make_answer_binding():
    return build_provider_answer_ref_binding(
        binding_id="v5_35_6_question_prerequisite_binding",
        contract=_make_packet_contract(),
        metadata={"tree_id": "v5_35_6_tree"},
    )


def _make_packet(binding=None):
    actual_binding = binding or _make_answer_binding()

    return build_provider_derived_child_answer_packet_from_binding(
        binding=actual_binding,
        answer_packet_id="v5_35_6_child_answer_packet",
        tree_id="v5_35_6_tree",
        created_at="2026-06-07T00:00:00+00:00",
    )


def _make_consumption_contract(binding=None, packet=None):
    actual_binding = binding or _make_answer_binding()
    actual_packet = packet or _make_packet(actual_binding)

    return build_provider_child_answer_consumption_contract(
        contract_id="v5_35_6_child_answer_consumption_contract",
        packet=actual_packet,
        binding=actual_binding,
    )


def _make_prerequisite_binding():
    return build_provider_prerequisite_completion_binding(
        binding_id="v5_35_6_specific_prerequisite_completion_binding",
        consumption_contract=_make_consumption_contract(),
    )


def _make_guard(**overrides):
    values = {
        "guard_id": "v5_35_6_consumption_guard",
        "prerequisite_binding": _make_prerequisite_binding(),
        "expected_tree_id": "v5_35_6_tree",
        "expected_parent_node_id": "parent_node",
        "expected_child_node_id": "child_node",
        "expected_question_ref": "routed_question_ref_035_006",
        "expected_prerequisite_ref": "prereq_child_question_v5_35_6_planned_question",
    }
    values.update(overrides)

    return build_provider_child_answer_consumption_guard(**values)


def _make_workflow(*, child_status=OBJECTIVE_AGENT_PREREQUISITE_STATUS_PENDING):
    child_ref = ObjectiveAgentPrerequisiteRuntimeRef(
        prerequisite_id="prereq_child_question_v5_35_6_planned_question",
        prerequisite_type=OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION,
        status=child_status,
        owner_node_id="parent_node",
        owner_node_label="Parent Node",
        target_node_id="child_node",
        target_node_label="Child Node",
        source_planned_ref_id="v5_35_6_planned_question",
        expected_direction="downhill_then_uphill_answer",
        summary="Provider child-answer prerequisite.",
        created_at="2026-06-07T00:00:00+00:00",
    )
    leaf_ref = ObjectiveAgentPrerequisiteRuntimeRef(
        prerequisite_id="prereq_leaf_need_v5_35_6_other_need",
        prerequisite_type=OBJECTIVE_AGENT_PREREQUISITE_TYPE_LEAF_NEED,
        status=OBJECTIVE_AGENT_PREREQUISITE_STATUS_PENDING,
        owner_node_id="parent_node",
        owner_node_label="Parent Node",
        summary="Keep workflow pending so V5.35.6 cannot imply full readiness.",
        required_before_uphill_answer=True,
        created_at="2026-06-07T00:00:00+00:00",
    )

    return build_bidirectional_growth_workflow_unit(
        tree_id="v5_35_6_tree",
        source_node_id="parent_node",
        source_node_label="Parent Node",
        source_agent_id="objective_agent_parent_node",
        parent_question_id="root_question",
        parent_source_node_id="root_node",
        parent_source_node_label="Root Node",
        parent_question_text="Original parent question.",
        strategy_decision="ask_child_question",
        prerequisite_refs=[child_ref, leaf_ref],
        workflow_id="v5_35_6_workflow",
        created_at="2026-06-07T00:00:00+00:00",
    )


def _make_consumption_result(guard=None, packet=None):
    return consume_provider_child_answer_packet_at_parent(
        tree=_make_tree(),
        registry=make_objective_agent_registry(),
        guard=guard or _make_guard(),
        packet=packet or _make_packet(),
        result_id="v5_35_6_provider_child_answer_consumption",
        consumed_at="2026-06-07T00:00:00+00:00",
    )


def _record_preserves_no_readiness_rollup_boundary(
    record: ObjectiveAgentProviderConsumptionCompletionTraceRecord,
) -> bool:
    return not any(
        [
            record.rolls_prerequisite_readiness,
            record.builds_uphill_answers,
            record.consumes_uphill_answers,
            record.marks_workflow_ready,
        ]
    )


def _record_preserves_protected_boundaries(
    record: ObjectiveAgentProviderConsumptionCompletionTraceRecord,
) -> bool:
    return not any(
        [
            record.creates_runtime_tasks,
            record.mutates_runtime_topology,
            record.mutates_objective_tree_structure,
            record.recursive_execution_started,
            record.calls_live_provider,
            record.routes_or_controls_judgment,
            record.organic_growth_enabled,
        ]
    )


def _trace_consumption_success() -> ObjectiveAgentProviderConsumptionCompletionTraceRecord:
    result = _make_consumption_result()
    validation = validate_provider_child_answer_consumption_handler_result(result)

    passed = (
        result.consumed
        and result.status == OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_STATUS_CONSUMED
        and validation.is_valid
        and result.consumes_child_answers
        and not result.completes_child_question_prerequisites
        and not result.rolls_prerequisite_readiness
        and not result.marks_workflow_ready
    )

    return ObjectiveAgentProviderConsumptionCompletionTraceRecord(
        outcome_id=OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_CONSUMPTION_SUCCESS,
        outcome_label="Provider child-answer packet is consumed by parent only.",
        passed=passed,
        expected_pass=True,
        consumption_result_id=result.result_id,
        consumption_status=result.status,
        child_answer_consumed=result.consumed,
        packet_id=result.packet_id,
        question_id=result.question_id,
        question_ref=result.question_ref,
        prerequisite_ref=result.prerequisite_ref,
        consumes_child_answers=result.consumes_child_answers,
        completes_child_question_prerequisites=(
            result.completes_child_question_prerequisites
        ),
        rolls_prerequisite_readiness=result.rolls_prerequisite_readiness,
        builds_uphill_answers=result.builds_uphill_answers,
        consumes_uphill_answers=result.consumes_uphill_answers,
        marks_workflow_ready=result.marks_workflow_ready,
        creates_runtime_tasks=result.creates_runtime_tasks,
        mutates_runtime_topology=result.mutates_runtime_topology,
        mutates_objective_tree_structure=result.mutates_objective_tree_structure,
        recursive_execution_started=result.recursive_execution_started,
        calls_live_provider=result.calls_live_provider,
        routes_or_controls_judgment=result.routes_or_controls_judgment,
        organic_growth_enabled=result.organic_growth_enabled,
        warning_flags=list(result.warning_flags),
        blocking_flags=list(result.blocking_flags),
    )


def _trace_completion_success() -> ObjectiveAgentProviderConsumptionCompletionTraceRecord:
    consumption = _make_consumption_result()

    result = complete_exact_provider_child_question_prerequisite(
        workflow=_make_workflow(),
        binding=_make_prerequisite_binding(),
        consumption_result=consumption,
        result_id="v5_35_6_provider_prerequisite_completion",
    )
    validation = validate_provider_prerequisite_completion_result(result)

    passed = (
        result.completed
        and result.status == OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_STATUS_COMPLETE
        and validation.is_valid
        and result.completed_prerequisite_ids
        == ["prereq_child_question_v5_35_6_planned_question"]
        and result.workflow_status_after == OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING
        and not result.rolls_prerequisite_readiness
        and not result.marks_workflow_ready
    )

    return ObjectiveAgentProviderConsumptionCompletionTraceRecord(
        outcome_id=OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_COMPLETION_SUCCESS,
        outcome_label="Provider consumed child answer completes exact bound prerequisite only.",
        passed=passed,
        expected_pass=True,
        consumption_result_id=consumption.result_id,
        consumption_status=consumption.status,
        child_answer_consumed=consumption.consumed,
        completion_result_id=result.result_id,
        completion_status=result.status,
        prerequisite_completed=result.completed,
        packet_id=result.packet_id,
        question_id=result.question_id,
        question_ref=result.question_ref,
        prerequisite_ref=result.prerequisite_ref,
        completed_prerequisite_ids=list(result.completed_prerequisite_ids),
        workflow_status_after=result.workflow_status_after,
        complete_prerequisite_count_after=result.complete_prerequisite_count_after,
        pending_prerequisite_count_after=result.pending_prerequisite_count_after,
        consumes_child_answers=False,
        completes_child_question_prerequisites=(
            result.completes_child_question_prerequisites
        ),
        rolls_prerequisite_readiness=result.rolls_prerequisite_readiness,
        builds_uphill_answers=result.builds_uphill_answers,
        consumes_uphill_answers=result.consumes_uphill_answers,
        marks_workflow_ready=result.marks_workflow_ready,
        creates_runtime_tasks=result.creates_runtime_tasks,
        mutates_runtime_topology=result.mutates_runtime_topology,
        mutates_objective_tree_structure=result.mutates_objective_tree_structure,
        recursive_execution_started=result.recursive_execution_started,
        calls_live_provider=result.calls_live_provider,
        routes_or_controls_judgment=result.routes_or_controls_judgment,
        organic_growth_enabled=result.organic_growth_enabled,
        warning_flags=list(result.warning_flags),
        blocking_flags=list(result.blocking_flags),
    )


def _trace_missing_guard_blocked() -> ObjectiveAgentProviderConsumptionCompletionTraceRecord:
    result = consume_provider_child_answer_packet_at_parent(
        tree=_make_tree(),
        registry=make_objective_agent_registry(),
        guard=None,
        packet=_make_packet(),
        result_id="v5_35_6_missing_guard_consumption",
        consumed_at="2026-06-07T00:00:00+00:00",
    )

    passed = (
        not result.consumed
        and any("guard" in flag for flag in result.blocking_flags)
        and not result.completes_child_question_prerequisites
        and not result.rolls_prerequisite_readiness
    )

    return ObjectiveAgentProviderConsumptionCompletionTraceRecord(
        outcome_id=OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_MISSING_GUARD,
        outcome_label="Missing consumption guard blocks parent consumption.",
        passed=passed,
        expected_pass=False,
        consumption_result_id=result.result_id,
        consumption_status=result.status,
        child_answer_consumed=result.consumed,
        consumes_child_answers=result.consumes_child_answers,
        completes_child_question_prerequisites=(
            result.completes_child_question_prerequisites
        ),
        rolls_prerequisite_readiness=result.rolls_prerequisite_readiness,
        builds_uphill_answers=result.builds_uphill_answers,
        consumes_uphill_answers=result.consumes_uphill_answers,
        marks_workflow_ready=result.marks_workflow_ready,
        warning_flags=list(result.warning_flags),
        blocking_flags=list(result.blocking_flags),
    )


def _trace_duplicate_guard_blocked() -> ObjectiveAgentProviderConsumptionCompletionTraceRecord:
    guard = _make_guard(
        already_consumed_packet_ids=["v5_35_6_child_answer_packet"],
    )

    result = consume_provider_child_answer_packet_at_parent(
        tree=_make_tree(),
        registry=make_objective_agent_registry(),
        guard=guard,
        packet=_make_packet(),
        result_id="v5_35_6_duplicate_guard_consumption",
        consumed_at="2026-06-07T00:00:00+00:00",
    )

    passed = (
        not result.consumed
        and any("already_consumed" in flag or "duplicate" in flag for flag in result.blocking_flags)
        and not result.completes_child_question_prerequisites
        and not result.rolls_prerequisite_readiness
    )

    return ObjectiveAgentProviderConsumptionCompletionTraceRecord(
        outcome_id=OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_DUPLICATE_GUARD,
        outcome_label="Duplicate consumed packet guard blocks parent consumption.",
        passed=passed,
        expected_pass=False,
        consumption_result_id=result.result_id,
        consumption_status=result.status,
        child_answer_consumed=result.consumed,
        packet_id=result.packet_id,
        consumes_child_answers=result.consumes_child_answers,
        completes_child_question_prerequisites=(
            result.completes_child_question_prerequisites
        ),
        rolls_prerequisite_readiness=result.rolls_prerequisite_readiness,
        builds_uphill_answers=result.builds_uphill_answers,
        consumes_uphill_answers=result.consumes_uphill_answers,
        marks_workflow_ready=result.marks_workflow_ready,
        warning_flags=list(result.warning_flags),
        blocking_flags=list(result.blocking_flags),
    )


def _trace_unconsumed_result_completion_blocked() -> ObjectiveAgentProviderConsumptionCompletionTraceRecord:
    consumption = replace(
        _make_consumption_result(),
        consumed=False,
        status="provider_child_answer_consumption_blocked",
    )

    result = complete_exact_provider_child_question_prerequisite(
        workflow=_make_workflow(),
        binding=_make_prerequisite_binding(),
        consumption_result=consumption,
        result_id="v5_35_6_unconsumed_completion",
    )

    passed = (
        not result.completed
        and "provider_child_answer_consumption_result_not_consumed"
        in result.blocking_flags
        and not result.rolls_prerequisite_readiness
        and not result.marks_workflow_ready
    )

    return ObjectiveAgentProviderConsumptionCompletionTraceRecord(
        outcome_id=OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_UNCONSUMED_RESULT,
        outcome_label="Unconsumed provider child-answer result blocks prerequisite completion.",
        passed=passed,
        expected_pass=False,
        consumption_result_id=consumption.result_id,
        consumption_status=consumption.status,
        child_answer_consumed=consumption.consumed,
        completion_result_id=result.result_id,
        completion_status=result.status,
        prerequisite_completed=result.completed,
        packet_id=result.packet_id,
        question_id=result.question_id,
        question_ref=result.question_ref,
        prerequisite_ref=result.prerequisite_ref,
        consumes_child_answers=result.consumes_child_answers,
        completes_child_question_prerequisites=(
            result.completes_child_question_prerequisites
        ),
        rolls_prerequisite_readiness=result.rolls_prerequisite_readiness,
        builds_uphill_answers=result.builds_uphill_answers,
        consumes_uphill_answers=result.consumes_uphill_answers,
        marks_workflow_ready=result.marks_workflow_ready,
        warning_flags=list(result.warning_flags),
        blocking_flags=list(result.blocking_flags),
    )


def _trace_wrong_prerequisite_target_blocked() -> ObjectiveAgentProviderConsumptionCompletionTraceRecord:
    bad_binding = replace(
        _make_prerequisite_binding(),
        prerequisite_completion_target_ref="wrong_prerequisite_ref",
    )

    result = complete_exact_provider_child_question_prerequisite(
        workflow=_make_workflow(),
        binding=bad_binding,
        consumption_result=_make_consumption_result(),
        result_id="v5_35_6_wrong_prerequisite_completion",
    )

    passed = (
        not result.completed
        and any("target" in flag or "prerequisite" in flag for flag in result.blocking_flags)
        and not result.rolls_prerequisite_readiness
        and not result.marks_workflow_ready
    )

    return ObjectiveAgentProviderConsumptionCompletionTraceRecord(
        outcome_id=OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_WRONG_PREREQUISITE,
        outcome_label="Wrong prerequisite target blocks exact completion.",
        passed=passed,
        expected_pass=False,
        consumption_result_id=_make_consumption_result().result_id,
        child_answer_consumed=True,
        completion_result_id=result.result_id,
        completion_status=result.status,
        prerequisite_completed=result.completed,
        packet_id=result.packet_id,
        question_id=result.question_id,
        question_ref=result.question_ref,
        prerequisite_ref=result.prerequisite_ref,
        consumes_child_answers=result.consumes_child_answers,
        completes_child_question_prerequisites=(
            result.completes_child_question_prerequisites
        ),
        rolls_prerequisite_readiness=result.rolls_prerequisite_readiness,
        builds_uphill_answers=result.builds_uphill_answers,
        consumes_uphill_answers=result.consumes_uphill_answers,
        marks_workflow_ready=result.marks_workflow_ready,
        warning_flags=list(result.warning_flags),
        blocking_flags=list(result.blocking_flags),
    )


def _trace_already_complete_prerequisite_blocked() -> ObjectiveAgentProviderConsumptionCompletionTraceRecord:
    workflow = _make_workflow(child_status="complete")

    result = complete_exact_provider_child_question_prerequisite(
        workflow=workflow,
        binding=_make_prerequisite_binding(),
        consumption_result=_make_consumption_result(),
        result_id="v5_35_6_already_complete_completion",
    )

    passed = (
        not result.completed
        and "provider_prerequisite_completion_target_already_complete"
        in result.blocking_flags
        and not result.rolls_prerequisite_readiness
        and not result.marks_workflow_ready
    )

    return ObjectiveAgentProviderConsumptionCompletionTraceRecord(
        outcome_id=OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_ALREADY_COMPLETE,
        outcome_label="Already-complete prerequisite blocks duplicate completion.",
        passed=passed,
        expected_pass=False,
        completion_result_id=result.result_id,
        completion_status=result.status,
        prerequisite_completed=result.completed,
        packet_id=result.packet_id,
        question_id=result.question_id,
        question_ref=result.question_ref,
        prerequisite_ref=result.prerequisite_ref,
        consumes_child_answers=result.consumes_child_answers,
        completes_child_question_prerequisites=(
            result.completes_child_question_prerequisites
        ),
        rolls_prerequisite_readiness=result.rolls_prerequisite_readiness,
        builds_uphill_answers=result.builds_uphill_answers,
        consumes_uphill_answers=result.consumes_uphill_answers,
        marks_workflow_ready=result.marks_workflow_ready,
        warning_flags=list(result.warning_flags),
        blocking_flags=list(result.blocking_flags),
    )


def build_provider_consumption_completion_trace_matrix(
    *,
    report_id: str = "v5_35_6_provider_consumption_completion_trace_matrix",
) -> ObjectiveAgentProviderConsumptionCompletionTraceMatrixReport:
    records = [
        _trace_consumption_success(),
        _trace_completion_success(),
        _trace_missing_guard_blocked(),
        _trace_duplicate_guard_blocked(),
        _trace_unconsumed_result_completion_blocked(),
        _trace_wrong_prerequisite_target_blocked(),
        _trace_already_complete_prerequisite_blocked(),
    ]

    expected_outcomes = {
        OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_CONSUMPTION_SUCCESS,
        OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_COMPLETION_SUCCESS,
        OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_MISSING_GUARD,
        OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_DUPLICATE_GUARD,
        OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_UNCONSUMED_RESULT,
        OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_WRONG_PREREQUISITE,
        OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_ALREADY_COMPLETE,
    }

    observed_outcomes = {record.outcome_id for record in records}

    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    for record in records:
        if not record.passed:
            blocking_flags.append(f"trace_record_failed:{record.outcome_id}")

        if not _record_preserves_no_readiness_rollup_boundary(record):
            blocking_flags.append(
                f"trace_record_breached_no_readiness_rollup_boundary:{record.outcome_id}"
            )

        if not _record_preserves_protected_boundaries(record):
            blocking_flags.append(
                f"trace_record_breached_protected_boundary:{record.outcome_id}"
            )

        warning_flags.extend(
            f"{record.outcome_id}:{flag}"
            for flag in record.warning_flags
        )

    missing_outcomes = sorted(expected_outcomes - observed_outcomes)

    blocking_flags.extend(
        f"missing_trace_outcome:{outcome_id}"
        for outcome_id in missing_outcomes
    )

    all_expected_outcomes_observed = not missing_outcomes
    all_records_preserve_no_readiness_rollup_boundary = all(
        _record_preserves_no_readiness_rollup_boundary(record)
        for record in records
    )
    all_records_preserve_protected_boundaries = all(
        _record_preserves_protected_boundaries(record)
        for record in records
    )

    passed = bool(
        not blocking_flags
        and all_expected_outcomes_observed
        and all_records_preserve_no_readiness_rollup_boundary
        and all_records_preserve_protected_boundaries
    )

    return ObjectiveAgentProviderConsumptionCompletionTraceMatrixReport(
        version=OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_MATRIX_VERSION,
        passed=passed,
        report_id=_clean_text(report_id)
        or "provider_consumption_completion_trace_matrix",
        report_kind=OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_MATRIX_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_MATRIX_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_MATRIX_STATUS_BLOCKED
        ),
        total_trace_records=len(records),
        expected_pass_count=len([record for record in records if record.expected_pass]),
        expected_blocked_count=len(
            [record for record in records if not record.expected_pass]
        ),
        observed_pass_count=len([record for record in records if record.passed]),
        observed_blocked_count=len([record for record in records if not record.passed]),
        all_expected_outcomes_observed=all_expected_outcomes_observed,
        all_records_preserve_no_readiness_rollup_boundary=(
            all_records_preserve_no_readiness_rollup_boundary
        ),
        all_records_preserve_protected_boundaries=(
            all_records_preserve_protected_boundaries
        ),
        trace_records=records,
        message=(
            "Provider consumption/completion trace matrix passed."
            if passed
            else "Provider consumption/completion trace matrix was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def validate_provider_consumption_completion_trace_matrix(
    report: ObjectiveAgentProviderConsumptionCompletionTraceMatrixReport | None,
) -> ObjectiveAgentProviderConsumptionCompletionTraceMatrixValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if report is None:
        return ObjectiveAgentProviderConsumptionCompletionTraceMatrixValidation(
            version=OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_MATRIX_VERSION,
            is_valid=False,
            blocking_flags=[
                "missing_provider_consumption_completion_trace_matrix_report"
            ],
        )

    if report.version != OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_MATRIX_VERSION:
        blocking_flags.append(
            "invalid_provider_consumption_completion_trace_matrix_version"
        )

    if not _clean_text(report.report_id):
        blocking_flags.append(
            "missing_provider_consumption_completion_trace_matrix_report_id"
        )

    if report.report_kind != OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_MATRIX_KIND:
        blocking_flags.append(
            "invalid_provider_consumption_completion_trace_matrix_kind"
        )

    if report.passed:
        if report.status != OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_MATRIX_STATUS_PASSED:
            blocking_flags.append(
                "passed_consumption_completion_trace_matrix_must_have_passed_status"
            )

        if report.total_trace_records < 7:
            blocking_flags.append(
                "consumption_completion_trace_matrix_requires_at_least_seven_records"
            )

        if not report.all_expected_outcomes_observed:
            blocking_flags.append(
                "consumption_completion_trace_matrix_requires_all_expected_outcomes"
            )

        if not report.all_records_preserve_no_readiness_rollup_boundary:
            blocking_flags.append(
                "consumption_completion_trace_matrix_requires_no_readiness_rollup_boundary"
            )

        if not report.all_records_preserve_protected_boundaries:
            blocking_flags.append(
                "consumption_completion_trace_matrix_requires_protected_boundaries"
            )

    if not report.passed:
        if report.status != OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_MATRIX_STATUS_BLOCKED:
            blocking_flags.append(
                "blocked_consumption_completion_trace_matrix_must_have_blocked_status"
            )

    for record in report.trace_records:
        if not record.passed:
            blocking_flags.append(f"trace_record_failed:{record.outcome_id}")

        if not _record_preserves_no_readiness_rollup_boundary(record):
            blocking_flags.append(
                f"trace_record_breached_no_readiness_rollup_boundary:{record.outcome_id}"
            )

        if not _record_preserves_protected_boundaries(record):
            blocking_flags.append(
                f"trace_record_breached_protected_boundary:{record.outcome_id}"
            )

    blocking_flags.extend(report.blocking_flags)
    warning_flags.extend(report.warning_flags)

    return ObjectiveAgentProviderConsumptionCompletionTraceMatrixValidation(
        version=OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_MATRIX_VERSION,
        is_valid=not blocking_flags,
        report_id=report.report_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )