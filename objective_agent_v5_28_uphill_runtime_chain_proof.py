from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from objective_agent_ready_uphill_answer_runtime_handler import (
    OBJECTIVE_AGENT_READY_UPHILL_ANSWER_RUNTIME_HANDLER_VERSION,
    make_ready_uphill_answer_runtime_handler,
)
from objective_agent_ready_uphill_answer_consumption_runtime_handler import (
    OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_RUNTIME_HANDLER_VERSION,
    make_ready_uphill_answer_consumption_runtime_handler,
)
from objective_agent_registry import ObjectiveAgentRegistry
from objective_agent_runtime_handler_registry import (
    OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_VERSION,
    export_executor_step_handler_map,
    make_runtime_handler_registry,
    register_runtime_step_handler_direct,
    validate_runtime_handler_registry,
)
from objective_agent_runtime_loop_contract import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_COMPLETED_TARGET_CHAIN,
    make_runtime_loop_budget,
    make_runtime_loop_config,
)
from objective_agent_runtime_loop_history import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_HISTORY_VERSION,
    ObjectiveAgentRuntimeLoopHistoryReport,
    build_runtime_loop_history_report,
)
from objective_agent_runtime_loop_runner import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_RUNNER_VERSION,
    ObjectiveAgentRuntimeLoopRunReport,
    run_objective_agent_runtime_bounded_loop,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
)
from v5_23_10_ready_workflow_uphill_answer_tests import (
    prepare_ready_character_system_workflow,
)


# ============================================================
# PROJECT CRANKSHAFT V5.28.3
# FIXED-TREE UPHILL RUNTIME CHAIN PROOF
# ============================================================
#
# What this module does:
# - Proves the V5.26 bounded loop can run the V5.28 uphill chain.
# - Starts from an already-ready Character System workflow.
# - Runs these runtime steps through the loop:
#     1. answer_uphill
#     2. consume_uphill_answer
# - Uses V5.27.1 handler registry.
# - Uses V5.28.1 ready uphill answer runtime handler adapter.
# - Uses V5.28.2 ready uphill answer consumption runtime handler adapter.
# - Builds V5.26.4 runtime history from the loop run.
#
# Boundary:
# - Fixed-tree uphill runtime chain proof only.
# - Does not route child questions.
# - Does not answer descendant child questions.
# - Does not create leaf tasks.
# - Does not execute leaf tasks.
# - Does not consume leaf results.
# - Does not build parent/higher packets.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.


OBJECTIVE_AGENT_V5_28_UPHILL_RUNTIME_CHAIN_PROOF_VERSION = (
    "v5_28_3_uphill_runtime_chain_proof"
)

OBJECTIVE_AGENT_V5_28_UPHILL_RUNTIME_CHAIN_PROOF_KIND = (
    "objective_agent_v5_28_uphill_runtime_chain_proof"
)

OBJECTIVE_AGENT_V5_28_UPHILL_RUNTIME_CHAIN_PROOF_STATUS_PASSED = (
    "v5_28_uphill_runtime_chain_proof_passed"
)
OBJECTIVE_AGENT_V5_28_UPHILL_RUNTIME_CHAIN_PROOF_STATUS_BLOCKED = (
    "v5_28_uphill_runtime_chain_proof_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentV528UphillRuntimeChainProofReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    parent_node_label: str
    source_node_label: str

    handler_registry_version: str = ""
    ready_answer_handler_version: str = ""
    ready_answer_consumption_handler_version: str = ""
    loop_runner_version: str = ""
    loop_history_version: str = ""

    loop_ran: bool = False
    loop_status: str = ""
    loop_stop_reason: str = ""
    attempted_step_count: int = 0
    completed_step_count: int = 0
    failed_step_count: int = 0
    pause_step_count: int = 0

    history_built: bool = False
    history_record_count: int = 0
    history_step_types: list[str] = field(default_factory=list)

    workflow_id: str = ""
    workflow_status: str = ""
    workflow_ready_to_answer_uphill: bool = False

    ready_answer_built: bool = False
    ready_answer_id: str = ""
    ready_answer_packet_id: str = ""
    ready_answer_source_node_label: str = ""
    ready_answer_parent_node_label: str = ""

    ready_answer_consumed: bool = False
    ready_answer_consumption_id: str = ""
    consumed_answer_count: int = 0
    consumed_parent_node_label: str = ""
    consumed_child_node_label: str = ""

    tree_structure_unchanged: bool = False
    registry_state_count_before: int = 0
    registry_state_count_after: int = 0

    # V5.28.3 intended behavior.
    runs_bounded_loop: bool = True
    uses_handler_registry: bool = True
    uses_ready_uphill_answer_handler: bool = True
    uses_ready_uphill_answer_consumption_handler: bool = True
    builds_runtime_history: bool = True
    deterministic_control_only: bool = True

    # Protected boundaries.
    routes_child_questions: bool = False
    answers_descendant_child_questions: bool = False
    creates_leaf_tasks: bool = False
    executes_leaf_tasks: bool = False
    consumes_leaf_results: bool = False
    builds_parent_or_higher_packets: bool = False

    creates_runtime_tasks: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    recursive_execution_started: bool = False
    calls_live_provider: bool = False
    judgment_control_enabled: bool = False
    organic_growth_enabled: bool = False

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _child_ids_snapshot(tree: Any) -> dict[str, list[str]]:
    return {
        node_id: list(node.child_objective_node_ids)
        for node_id, node in tree.nodes_by_id.items()
    }


def objective_agent_v5_28_uphill_runtime_chain_proof_boundary_summary() -> list[str]:
    return [
        "V5.28.3 proves the uphill runtime chain through the bounded runtime loop.",
        "It starts from an already-ready fixed-tree workflow.",
        "It uses the V5.27.1 handler registry.",
        "It uses the V5.28.1 ready uphill answer runtime handler adapter.",
        "It uses the V5.28.2 ready uphill answer consumption runtime handler adapter.",
        "It runs answer_uphill and consume_uphill_answer through the loop.",
        "It proves the source agent builds an uphill answer packet.",
        "It proves the parent/source node consumes that uphill answer packet.",
        "It builds V5.26.4 runtime history from the loop run.",
        "It does not route child questions.",
        "It does not answer descendant child questions.",
        "It does not create, execute, or consume leaf work.",
        "It does not build parent/higher packets.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not mutate ObjectiveTree structure.",
        "It does not start recursive execution.",
        "It does not call a live provider.",
        "It does not route or control Artificial Judgment.",
        "It does not enable organic growth.",
    ]


def run_objective_agent_v5_28_uphill_runtime_chain_proof(
    *,
    report_id: str = "v5_28_3_uphill_runtime_chain_proof",
) -> tuple[
    Any,
    ObjectiveAgentRegistry,
    ObjectiveAgentRuntimeLoopRunReport,
    ObjectiveAgentRuntimeLoopHistoryReport,
    ObjectiveAgentV528UphillRuntimeChainProofReport,
]:
    (
        tree,
        registry,
        leaf_registry,
        story_outline,
        character_system,
        workflow,
        readiness_result,
    ) = prepare_ready_character_system_workflow()

    structure_before = _child_ids_snapshot(tree)
    registry_state_count_before = len(registry.states_by_node_id)

    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    holder: dict[str, Any] = {
        "registry": registry,
        "workflow": workflow,
        "readiness_result": readiness_result,
    }

    handler_registry = make_runtime_handler_registry(
        registry_id="v5_28_3_uphill_chain_handler_registry",
        required_step_types=[
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
        ],
    )

    handler_registry = register_runtime_step_handler_direct(
        registry=handler_registry,
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
        handler_id="v5_28_3_ready_uphill_answer_handler",
        handler=make_ready_uphill_answer_runtime_handler(
            tree=tree,
            registry_holder=holder,
            answer_id="v5_28_3_ready_uphill_answer_result",
            answer_packet_id="v5_28_3_character_system_uphill_answer_packet",
            built_at="2026-06-06T17:30:00+00:00",
            answered_at="2026-06-06T17:31:00+00:00",
        ),
        description="Build ready uphill answer through existing backend.",
        expected_result_ref="ready_uphill_answer_result",
        may_mutate_agent_registry=True,
        may_mutate_node_metadata=True,
    )

    handler_registry = register_runtime_step_handler_direct(
        registry=handler_registry,
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
        handler_id="v5_28_3_ready_uphill_answer_consumption_handler",
        handler=make_ready_uphill_answer_consumption_runtime_handler(
            tree=tree,
            registry_holder=holder,
            consumption_id="v5_28_3_ready_uphill_answer_consumption_result",
            consumed_at="2026-06-06T17:32:00+00:00",
        ),
        description="Consume ready uphill answer at parent through existing backend.",
        expected_result_ref="ready_uphill_answer_consumption_result",
        may_mutate_agent_registry=True,
        may_mutate_node_metadata=True,
    )

    registry_blockers = validate_runtime_handler_registry(handler_registry)
    blocking_flags.extend(registry_blockers)

    step_handlers = export_executor_step_handler_map(registry=handler_registry)

    def step_input_provider(step_index: int, prior_records: list[Any]) -> dict[str, Any]:
        if step_index == 1:
            return {
                "workflow": holder.get("workflow"),
                "readiness_result": holder.get("readiness_result"),
                "ready_answer_result": None,
                "ready_answer_consumption_result": None,
            }

        return {
            "workflow": holder.get("workflow"),
            "readiness_result": holder.get("readiness_result"),
            "ready_answer_result": holder.get("ready_answer_result"),
            "ready_answer_consumption_result": None,
        }

    config = make_runtime_loop_config(
        loop_id="v5_28_3_uphill_runtime_chain_loop",
        budget=make_runtime_loop_budget(max_steps=2),
        target_summary="Run fixed-tree uphill runtime chain.",
        operator_goal="Prove ready uphill answer builds and parent consumes it.",
        created_at="2026-06-06T17:33:00+00:00",
    )

    loop_report = run_objective_agent_runtime_bounded_loop(
        config=config,
        run_id="v5_28_3_uphill_runtime_chain_loop_run",
        step_handlers=step_handlers,
        step_input_provider=step_input_provider,
    )

    history_report = build_runtime_loop_history_report(
        run_report=loop_report,
        report_id="v5_28_3_uphill_runtime_chain_history",
    )

    final_registry = holder["registry"]
    ready_answer_result = holder.get("ready_answer_result")
    ready_answer_consumption_result = holder.get("ready_answer_consumption_result")

    history_step_types = [
        record.selected_step_type
        for record in history_report.history_records
    ]

    warning_flags.extend(loop_report.warning_flags)
    warning_flags.extend(history_report.warning_flags)

    blocking_flags.extend(loop_report.blocking_flags)
    blocking_flags.extend(history_report.blocking_flags)

    tree_structure_unchanged = _child_ids_snapshot(tree) == structure_before

    passed = bool(
        not blocking_flags
        and loop_report.ran
        and loop_report.final_stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_COMPLETED_TARGET_CHAIN
        and loop_report.attempted_step_count == 2
        and loop_report.completed_step_count == 2
        and loop_report.failed_step_count == 0
        and history_report.built
        and history_report.total_history_records == 2
        and history_step_types == [
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
        ]
        and getattr(ready_answer_result, "built", False)
        and getattr(ready_answer_result, "answer_packet_id", "")
        == "v5_28_3_character_system_uphill_answer_packet"
        and getattr(ready_answer_consumption_result, "consumed", False)
        and getattr(ready_answer_consumption_result, "consumed_answer_count", 0) == 1
        and tree_structure_unchanged
        and not loop_report.creates_runtime_tasks
        and not loop_report.mutates_runtime_topology
        and not loop_report.mutates_objective_tree_structure
        and not loop_report.recursive_execution_started
        and not loop_report.calls_live_provider
        and not loop_report.judgment_control_enabled
        and not loop_report.organic_growth_enabled
    )

    report = ObjectiveAgentV528UphillRuntimeChainProofReport(
        version=OBJECTIVE_AGENT_V5_28_UPHILL_RUNTIME_CHAIN_PROOF_VERSION,
        passed=passed,
        report_id=report_id,
        report_kind=OBJECTIVE_AGENT_V5_28_UPHILL_RUNTIME_CHAIN_PROOF_KIND,
        status=(
            OBJECTIVE_AGENT_V5_28_UPHILL_RUNTIME_CHAIN_PROOF_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_V5_28_UPHILL_RUNTIME_CHAIN_PROOF_STATUS_BLOCKED
        ),
        parent_node_label=story_outline.label,
        source_node_label=character_system.label,
        handler_registry_version=OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_VERSION,
        ready_answer_handler_version=(
            OBJECTIVE_AGENT_READY_UPHILL_ANSWER_RUNTIME_HANDLER_VERSION
        ),
        ready_answer_consumption_handler_version=(
            OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_RUNTIME_HANDLER_VERSION
        ),
        loop_runner_version=OBJECTIVE_AGENT_RUNTIME_LOOP_RUNNER_VERSION,
        loop_history_version=OBJECTIVE_AGENT_RUNTIME_LOOP_HISTORY_VERSION,
        loop_ran=loop_report.ran,
        loop_status=loop_report.status,
        loop_stop_reason=loop_report.final_stop_reason,
        attempted_step_count=loop_report.attempted_step_count,
        completed_step_count=loop_report.completed_step_count,
        failed_step_count=loop_report.failed_step_count,
        pause_step_count=loop_report.pause_step_count,
        history_built=history_report.built,
        history_record_count=history_report.total_history_records,
        history_step_types=history_step_types,
        workflow_id=workflow.workflow_id,
        workflow_status=workflow.status,
        workflow_ready_to_answer_uphill=workflow.ready_to_answer_uphill,
        ready_answer_built=bool(getattr(ready_answer_result, "built", False)),
        ready_answer_id=str(getattr(ready_answer_result, "answer_id", "")),
        ready_answer_packet_id=str(getattr(ready_answer_result, "answer_packet_id", "")),
        ready_answer_source_node_label=str(
            getattr(ready_answer_result, "source_node_label", "")
        ),
        ready_answer_parent_node_label=str(
            getattr(ready_answer_result, "parent_source_node_label", "")
        ),
        ready_answer_consumed=bool(
            getattr(ready_answer_consumption_result, "consumed", False)
        ),
        ready_answer_consumption_id=str(
            getattr(ready_answer_consumption_result, "consumption_id", "")
        ),
        consumed_answer_count=int(
            getattr(ready_answer_consumption_result, "consumed_answer_count", 0) or 0
        ),
        consumed_parent_node_label=str(
            getattr(ready_answer_consumption_result, "parent_node_label", "")
        ),
        consumed_child_node_label=str(
            getattr(ready_answer_consumption_result, "child_node_label", "")
        ),
        tree_structure_unchanged=tree_structure_unchanged,
        registry_state_count_before=registry_state_count_before,
        registry_state_count_after=len(final_registry.states_by_node_id),
        runs_bounded_loop=True,
        uses_handler_registry=True,
        uses_ready_uphill_answer_handler=True,
        uses_ready_uphill_answer_consumption_handler=True,
        builds_runtime_history=True,
        deterministic_control_only=True,
        routes_child_questions=False,
        answers_descendant_child_questions=False,
        creates_leaf_tasks=False,
        executes_leaf_tasks=False,
        consumes_leaf_results=False,
        builds_parent_or_higher_packets=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        judgment_control_enabled=False,
        organic_growth_enabled=False,
        message=(
            "V5.28 uphill runtime chain proof passed: the source agent built an uphill answer and the parent consumed it."
            if passed
            else "V5.28 uphill runtime chain proof was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )

    return tree, final_registry, loop_report, history_report, report


def format_objective_agent_v5_28_uphill_runtime_chain_proof_report(
    report: ObjectiveAgentV528UphillRuntimeChainProofReport,
) -> str:
    lines = [
        "OBJECTIVE AGENT V5.28 UPHILL RUNTIME CHAIN PROOF",
        "================================================",
        f"Version: {report.version}",
        f"Passed: {report.passed}",
        f"Status: {report.status}",
        f"Parent node: {report.parent_node_label}",
        f"Source node: {report.source_node_label}",
        "",
        "Loop:",
        f"- Loop ran: {report.loop_ran}",
        f"- Loop status: {report.loop_status}",
        f"- Stop reason: {report.loop_stop_reason}",
        f"- Attempted steps: {report.attempted_step_count}",
        f"- Completed steps: {report.completed_step_count}",
        f"- Failed steps: {report.failed_step_count}",
        f"- Pause steps: {report.pause_step_count}",
        "",
        "Runtime history:",
        f"- Built: {report.history_built}",
        f"- Records: {report.history_record_count}",
        f"- Step types: {', '.join(report.history_step_types)}",
        "",
        "Workflow:",
        f"- Workflow id: {report.workflow_id}",
        f"- Workflow status: {report.workflow_status}",
        f"- Ready uphill: {report.workflow_ready_to_answer_uphill}",
        "",
        "Ready uphill answer:",
        f"- Built: {report.ready_answer_built}",
        f"- Answer id: {report.ready_answer_id}",
        f"- Packet id: {report.ready_answer_packet_id}",
        f"- Source: {report.ready_answer_source_node_label}",
        f"- Parent: {report.ready_answer_parent_node_label}",
        "",
        "Ready uphill answer consumption:",
        f"- Consumed: {report.ready_answer_consumed}",
        f"- Consumption id: {report.ready_answer_consumption_id}",
        f"- Consumed answer count: {report.consumed_answer_count}",
        f"- Parent: {report.consumed_parent_node_label}",
        f"- Child/source: {report.consumed_child_node_label}",
        "",
        "Runtime components:",
        f"- Handler registry version: {report.handler_registry_version}",
        f"- Ready answer handler version: {report.ready_answer_handler_version}",
        f"- Ready answer consumption handler version: {report.ready_answer_consumption_handler_version}",
        f"- Loop runner version: {report.loop_runner_version}",
        f"- Loop history version: {report.loop_history_version}",
        "",
        "Runtime boundary:",
        f"- Runs bounded loop: {report.runs_bounded_loop}",
        f"- Uses handler registry: {report.uses_handler_registry}",
        f"- Uses ready uphill answer handler: {report.uses_ready_uphill_answer_handler}",
        f"- Uses ready uphill answer consumption handler: {report.uses_ready_uphill_answer_consumption_handler}",
        f"- Builds runtime history: {report.builds_runtime_history}",
        f"- Deterministic control only: {report.deterministic_control_only}",
        f"- Routes child questions: {report.routes_child_questions}",
        f"- Answers descendant child questions: {report.answers_descendant_child_questions}",
        f"- Creates leaf tasks: {report.creates_leaf_tasks}",
        f"- Executes leaf tasks: {report.executes_leaf_tasks}",
        f"- Consumes leaf results: {report.consumes_leaf_results}",
        f"- Builds parent/higher packets: {report.builds_parent_or_higher_packets}",
        f"- Creates RuntimeTasks: {report.creates_runtime_tasks}",
        f"- Mutates RuntimeTopology: {report.mutates_runtime_topology}",
        f"- Mutates ObjectiveTree structure: {report.mutates_objective_tree_structure}",
        f"- Recursive execution started: {report.recursive_execution_started}",
        f"- Calls live provider: {report.calls_live_provider}",
        f"- Judgment control enabled: {report.judgment_control_enabled}",
        f"- Organic growth enabled: {report.organic_growth_enabled}",
        "",
        "Structure:",
        f"- Tree structure unchanged: {report.tree_structure_unchanged}",
        f"- Registry states: {report.registry_state_count_before} -> {report.registry_state_count_after}",
    ]

    if report.message:
        lines.extend(["", "Message:", report.message])

    if report.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in report.blocking_flags)

    if report.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in report.warning_flags)

    return "\n".join(lines).strip()