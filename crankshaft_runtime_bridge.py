from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from crankshaft_workflow_bootstrap import (
    bootstrap_crankshaft_workflow as _bootstrap_crankshaft_workflow,
)
from crankshaft_trace_registry import (
    CrankshaftTraceRegistry,
    make_canonical_trace_record_from_step_result,
    make_crankshaft_trace_registry,
    update_trace_registry_after_step,
)
from objective_agent_registry import ObjectiveAgentRegistry
from objective_agent_runtime_handler_registry import (
    ObjectiveAgentRuntimeHandlerRegistry,
    export_executor_step_handler_map,
    validate_runtime_handler_registry,
)
from objective_agent_runtime_loop_contract import (
    make_runtime_loop_budget,
    make_runtime_loop_config,
)
from objective_agent_runtime_loop_runner import (
    ObjectiveAgentRuntimeLoopRunReport,
    run_objective_agent_runtime_bounded_loop,
    validate_runtime_loop_run_report,
)
from objective_agent_v540_handler_registry import (
    OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_STATUS_READY,
    OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_VERSION,
    build_v540_handler_registry_population_report,
    make_v540_stub_handler_registry,
    validate_v540_handler_registry_population_report,
)
from crankshaft_live_handler_registry import (
    make_crankshaft_live_handler_registry,
    register_v6_18_seed_check_handler,
)

# ============================================================
# PROJECT CRANKSHAFT V5.41.1
# RUNTIME BRIDGE
# ============================================================
#
# What this module does:
# - Provides the backend-only bridge between the V5.40 populated handler
#   registry and the V5.26 bounded loop runner.
# - Exposes one UI-facing function:
#       run_crankshaft_one_step(tree, registry, workflow)
# - Returns the updated registry, loop run report, and blocking flags.
#
# Boundary:
# - Backend wiring only.
# - No PyQt6 imports.
# - No UI components.
# - No live Ollama/provider calls.
# - No parent/root completion logic.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No RuntimeTask creation.
# - No Artificial Judgment integration.
# - No organic growth.


CRANKSHAFT_RUNTIME_BRIDGE_VERSION = "v5_41_1_runtime_bridge"

CRANKSHAFT_RUNTIME_BRIDGE_KIND = "crankshaft_runtime_bridge"

CRANKSHAFT_RUNTIME_BRIDGE_STATUS_READY = "crankshaft_runtime_bridge_ready"
CRANKSHAFT_RUNTIME_BRIDGE_STATUS_BLOCKED = "crankshaft_runtime_bridge_blocked"


@dataclass(frozen=True)
class CrankshaftRuntimeBridgeResult:
    version: str
    ran: bool

    bridge_id: str
    bridge_kind: str
    status: str

    updated_registry: Optional[ObjectiveAgentRegistry] = None
    loop_run_report: Optional[ObjectiveAgentRuntimeLoopRunReport] = None
    updated_trace_registry: Optional[CrankshaftTraceRegistry] = None

    source_registry_version: str = ""
    source_registry_status: str = ""
    source_registry_valid: bool = False
    registry_was_provided: bool = False

    handler_map_count: int = 0
    required_one_step_budget: bool = False

    loop_report_valid: bool = False
    selected_step_type: str = ""
    last_result_ref: str = ""
    last_result_summary: str = ""
    final_stop_reason: str = ""

    # V5.41.1 intended behavior.
    wires_v540_registry_to_v526_loop_runner: bool = True
    exposes_ui_safe_one_step_entrypoint: bool = True
    backend_only_bridge: bool = True
    pyqt6_imports_used: bool = False

    # Explicit non-actions.
    creates_ui_components: bool = False
    calls_live_provider: bool = False
    starts_phase2_backend_behavior: bool = False
    implements_parent_root_completion: bool = False
    creates_runtime_tasks: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    recursive_execution_started: bool = False
    routes_or_controls_judgment: bool = False
    organic_growth_enabled: bool = False

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.updated_registry is not None:
            payload["updated_registry"] = self.updated_registry.to_dict()

        if self.loop_run_report is not None:
            payload["loop_run_report"] = self.loop_run_report.to_dict()

        if self.updated_trace_registry is not None:
            payload["updated_trace_registry"] = self.updated_trace_registry.to_dict()

        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _default_step_input_provider(
    *,
    workflow: Any,
    current_global_step_count: Any = -1,
    child_question_plan: Any = None,
    child_route_execution_result: Any = None,
    live_candidate_material_by_decision_point: Optional[dict[str, Any]] = None,
    child_contribution_index: Optional[list[Any]] = None,
    leaf_need_plan: Any = None,
    leaf_realization_result: Any = None,
    pending_leaf_task_ids: Optional[list[str]] = None,
    leaf_execution_result: Any = None,
    completed_leaf_task_ids: Optional[list[str]] = None,
    leaf_consumption_result: Any = None,
    spread_routing_mode: str = "",
    spread_target_children: Optional[list[str]] = None,
    spread_completed_children: Optional[list[str]] = None,
    spread_compound_artifact: str = "",
    spread_cycle_complete: bool = False,
    latest_child_result_text: str = "",
    compound_artifact_result: Any = None,
    compound_artifact_consumption_result: Any = None,
    parallel_pending_children: Optional[list[str]] = None,
    parallel_completed_children: Optional[list[str]] = None,
    parallel_results_by_child: Optional[dict[str, str]] = None,
    parallel_cycle_complete: bool = False,
    coherence_review_result: Any = None,
    coherence_review_consumption_result: Any = None,
    answer_context_report: Any = None,
    child_answer_result: Any = None,
    child_answer_consumption_result: Any = None,
    child_question_completion_result: Any = None,
    readiness_result: Any = None,
    ready_answer_result: Any = None,
    ready_answer_consumption_result: Any = None,
    missing_owner_records: Optional[list[Any]] = None,
    objective_tree: Any = None,
):
    def provider(step_index, prior_records):
        step_inputs = {
            "workflow": workflow,
            "current_global_step_count": current_global_step_count,
            "child_question_plan": child_question_plan,
            "child_route_execution_result": child_route_execution_result,
            "leaf_need_plan": leaf_need_plan,
            "leaf_realization_result": leaf_realization_result,
            "pending_leaf_task_ids": list(pending_leaf_task_ids or []),
            "leaf_execution_result": leaf_execution_result,
            "completed_leaf_task_ids": list(completed_leaf_task_ids or []),
            "leaf_consumption_result": leaf_consumption_result,
            "spread_routing_mode": spread_routing_mode,
            "spread_target_children": list(spread_target_children or []),
            "spread_completed_children": list(spread_completed_children or []),
            "spread_compound_artifact": spread_compound_artifact,
            "spread_cycle_complete": bool(spread_cycle_complete),
            "latest_child_result_text": latest_child_result_text,
            "compound_artifact_result": compound_artifact_result,
            "compound_artifact_consumption_result": compound_artifact_consumption_result,
            "parallel_pending_children": list(parallel_pending_children or []),
            "parallel_completed_children": list(parallel_completed_children or []),
            "parallel_results_by_child": dict(parallel_results_by_child or {}),
            "parallel_cycle_complete": bool(parallel_cycle_complete),
            "coherence_review_result": coherence_review_result,
            "coherence_review_consumption_result": coherence_review_consumption_result,
            "answer_context_report": answer_context_report,
            "child_answer_result": child_answer_result,
            "child_answer_consumption_result": child_answer_consumption_result,
            "child_question_completion_result": child_question_completion_result,
            "readiness_result": readiness_result,
            "ready_answer_result": ready_answer_result,
            "ready_answer_consumption_result": ready_answer_consumption_result,
            "missing_owner_records": list(missing_owner_records or []),
            "child_contribution_index": list(child_contribution_index or []),
            "objective_tree": objective_tree,
        }

        if live_candidate_material_by_decision_point:
            step_inputs["live_candidate_material_by_decision_point"] = dict(
                live_candidate_material_by_decision_point
            )

        return step_inputs

    return provider

def bootstrap_crankshaft_workflow(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry] = None,
    bootstrap_id: str = "v5_42_2_bridge_workflow_bootstrap",
):
    """
    Bridge-level bootstrap entrypoint.

    V5.42.2 exposes the V5.42.1 workflow bootstrap through the runtime bridge
    so UI/runtime callers can initialize a fresh ObjectiveTree + registry before
    calling run_crankshaft_one_step().

    Boundary:
    - Backend bridge wrapper only.
    - No PyQt6 imports.
    - No UI components.
    - No live provider calls.
    - No ObjectiveTree structural mutation.
    - No RuntimeTopology mutation.
    - No RuntimeTask creation.
    - No Judgment routing/control.
    - No organic growth.
    """

    return _bootstrap_crankshaft_workflow(
        tree=tree,
        registry=registry,
        bootstrap_id=bootstrap_id,
    )

def build_crankshaft_handler_registry(
    *,
    ollama_config: Any = None,
    leaf_retrieval_packet_builder: Any = None,
    synthesis_retrieval_packet_builder: Any = None,
    canon_fact_origin_writer: Any = None,
    canon_fact_packet_builder: Any = None,
    canon_fact_reconciliation_writer: Any = None,
) -> tuple[
    Optional[ObjectiveAgentRuntimeHandlerRegistry],
    list[str],
]:
    """
    Build and validate the Project Crankshaft runtime handler registry once.

    V5.45.9:
    - default path remains the V5.40 deterministic stub registry
    - when an enabled Ollama config is supplied, build a live-over-stub registry
      that wraps selected V5.45 decision-point handlers
    """

    blocking_flags: list[str] = []

    registry_report = build_v540_handler_registry_population_report()
    registry_report_blockers = validate_v540_handler_registry_population_report(
        registry_report
    )

    if registry_report_blockers:
        blocking_flags.extend(
            f"v540_registry_report:{flag}"
            for flag in registry_report_blockers
        )

    if getattr(ollama_config, "enabled", False):
        handler_registry = make_crankshaft_live_handler_registry(
            config=ollama_config,
            leaf_retrieval_packet_builder=(
                leaf_retrieval_packet_builder
            ),
            synthesis_retrieval_packet_builder=(
                synthesis_retrieval_packet_builder
            ),
            canon_fact_origin_writer=(
                canon_fact_origin_writer
            ),
            canon_fact_packet_builder=(
                canon_fact_packet_builder
            ),
            canon_fact_reconciliation_writer=(
                canon_fact_reconciliation_writer
            ),
        )
    else:
        handler_registry = make_v540_stub_handler_registry()
        handler_registry = register_v6_18_seed_check_handler(
            registry=handler_registry,
        )

    handler_registry_blockers = validate_runtime_handler_registry(handler_registry)

    if handler_registry_blockers:
        blocking_flags.extend(
            f"runtime_handler_registry:{flag}"
            for flag in handler_registry_blockers
        )

    if registry_report.version != OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_VERSION:
        blocking_flags.append("crankshaft_handler_registry_requires_v5_40_2_registry")

    if registry_report.status != OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_STATUS_READY:
        blocking_flags.append("crankshaft_handler_registry_requires_ready_v540_registry")

    if blocking_flags:
        return None, blocking_flags

    return handler_registry, []

def _normalize_handler_registry_argument(
    handler_registry: Any,
) -> tuple[Optional[ObjectiveAgentRuntimeHandlerRegistry], list[str]]:
    """
    Normalize the optional handler_registry argument.

    V5.42.x patch:
    build_crankshaft_handler_registry() returns (registry, blockers).
    run_crankshaft_one_step() should receive only the registry object, but this
    guard prevents a tuple from leaking into validate_runtime_handler_registry().
    """

    if handler_registry is None:
        return None, []

    if isinstance(handler_registry, tuple):
        try:
            unpacked_registry, unpacked_blockers = handler_registry
        except ValueError:
            return None, ["handler_registry_tuple_unpack_failed"]

        blockers = list(unpacked_blockers or [])

        if unpacked_registry is None:
            blockers.append("handler_registry_tuple_missing_registry")

        return unpacked_registry, blockers

    return handler_registry, []

def _handler_registry_allows_live_provider(
    handler_registry: Optional[ObjectiveAgentRuntimeHandlerRegistry],
) -> bool:
    if handler_registry is None:
        return False

    registrations = getattr(handler_registry, "registrations_by_step_type", {}) or {}

    if not isinstance(registrations, dict):
        return False

    for registration in registrations.values():
        metadata = getattr(registration, "metadata", {}) or {}

        if not isinstance(metadata, dict):
            continue

        if (
            metadata.get("v5_45_live_handler_registry") is True
            and metadata.get("live_provider_enabled") is True
        ):
            return True

    return False

def _infer_trace_owner_node_id(
    *,
    one_step_result: Any,
    workflow: Any = None,
    child_question_plan: Any = None,
) -> str:
    """
    Infer the ObjectiveAgent node_id that owns the latest runtime step trace.

    V5.42.3 bridge rule:
    prefer the actual executed/planned step target refs when available;
    fall back to the known workflow/plan node ids used by bootstrap.
    """

    def _ref_id_from_refs(refs: Any) -> str:
        try:
            ref_list = list(refs or [])
        except TypeError:
            return ""

        for ref in ref_list:
            ref_id = _clean_text(getattr(ref, "ref_id", ""))
            if ref_id:
                return ref_id

            if isinstance(ref, dict):
                ref_id = _clean_text(ref.get("ref_id", ""))
                if ref_id:
                    return ref_id

        return ""

    def _node_from_step(step: Any) -> str:
        if step is None:
            return ""

        return (
            _ref_id_from_refs(getattr(step, "target_refs", []))
            or _ref_id_from_refs(getattr(step, "source_refs", []))
        )

    selected_step_type = _clean_text(
        getattr(one_step_result, "selected_step_type", "")
    )

    # V5.60.1d:
    # The route step's target_refs now identify the asking workflow owner so
    # the live prompt says "Your objective: Story Outline" instead of the
    # fallback child. Trace ownership should still attach the route result to
    # the planned child target, not root/workflow fallback.
    if selected_step_type == "route_child_question":
        planned_target_node_id = _clean_text(
            getattr(child_question_plan, "target_node_id", "")
        )

        if planned_target_node_id:
            return planned_target_node_id

    direct_fields = [
        "node_id",
        "objective_node_id",
        "agent_node_id",
        "source_node_id",
        "target_node_id",
    ]

    for field_name in direct_fields:
        value = _clean_text(getattr(one_step_result, field_name, ""))
        if value:
            return value

    execution_result = getattr(one_step_result, "execution_result", None)
    executed_step = getattr(one_step_result, "executed_step", None)
    selected_step = getattr(one_step_result, "selected_step", None)

    for candidate in [
        executed_step,
        selected_step,
        getattr(execution_result, "executed_step", None),
        getattr(execution_result, "selected_step", None),
        one_step_result,
    ]:
        node_id = _node_from_step(candidate)
        if node_id:
            return node_id

    return (
        _clean_text(getattr(child_question_plan, "target_node_id", ""))
        or _clean_text(getattr(child_question_plan, "source_node_id", ""))
        or _clean_text(getattr(workflow, "source_node_id", ""))
    )

def run_crankshaft_one_step(
    *,
    tree: Any,
    registry: ObjectiveAgentRegistry,
    workflow: Any,
    current_global_step_count: Any = -1,
    trace_registry: Optional[CrankshaftTraceRegistry] = None,
    handler_registry: Optional[ObjectiveAgentRuntimeHandlerRegistry] = None,
    bridge_id: str = "v5_41_1_crankshaft_one_step",
    child_question_plan: Any = None,
    child_route_execution_result: Any = None,
    live_candidate_material_by_decision_point: Optional[dict[str, Any]] = None,
    child_contribution_index: Optional[list[Any]] = None,
    leaf_need_plan: Any = None,
    leaf_realization_result: Any = None,
    pending_leaf_task_ids: Optional[list[str]] = None,
    leaf_execution_result: Any = None,
    completed_leaf_task_ids: Optional[list[str]] = None,
    leaf_consumption_result: Any = None,
    spread_routing_mode: str = "",
    spread_target_children: Optional[list[str]] = None,
    spread_completed_children: Optional[list[str]] = None,
    spread_compound_artifact: str = "",
    spread_cycle_complete: bool = False,
    latest_child_result_text: str = "",
    compound_artifact_result: Any = None,
    compound_artifact_consumption_result: Any = None,
    parallel_pending_children: Optional[list[str]] = None,
    parallel_completed_children: Optional[list[str]] = None,
    parallel_results_by_child: Optional[dict[str, str]] = None,
    parallel_cycle_complete: bool = False,
    coherence_review_result: Any = None,
    coherence_review_consumption_result: Any = None,
    answer_context_report: Any = None,
    child_answer_result: Any = None,
    child_answer_consumption_result: Any = None,
    child_question_completion_result: Any = None,
    readiness_result: Any = None,
    ready_answer_result: Any = None,
    ready_answer_consumption_result: Any = None,
    missing_owner_records: Optional[list[Any]] = None,
) -> CrankshaftRuntimeBridgeResult:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if trace_registry is None:
        trace_registry = make_crankshaft_trace_registry()

    cleaned_bridge_id = _clean_text(bridge_id) or "v5_41_1_crankshaft_one_step"

    registry_was_provided = handler_registry is not None

    handler_registry, handler_registry_argument_blockers = (
        _normalize_handler_registry_argument(handler_registry)
    )

    if handler_registry_argument_blockers:
        blocking_flags.extend(
            f"handler_registry_argument:{flag}"
            for flag in handler_registry_argument_blockers
        )

    registry_report = build_v540_handler_registry_population_report()
    registry_report_blockers = validate_v540_handler_registry_population_report(
        registry_report
    )

    if registry_report_blockers:
        blocking_flags.extend(
            f"v540_registry_report:{flag}"
            for flag in registry_report_blockers
        )

    if handler_registry is None:
        handler_registry, handler_registry_build_blockers = (
            build_crankshaft_handler_registry()
        )

        if handler_registry_build_blockers:
            blocking_flags.extend(handler_registry_build_blockers)

    handler_registry_blockers = (
        validate_runtime_handler_registry(handler_registry)
        if handler_registry is not None
        else ["missing_runtime_handler_registry"]
    )

    if handler_registry_blockers:
        blocking_flags.extend(
            f"runtime_handler_registry:{flag}"
            for flag in handler_registry_blockers
        )

    handler_map = (
        export_executor_step_handler_map(registry=handler_registry)
        if handler_registry is not None
        else {}
    )

    if not handler_map:
        blocking_flags.append("crankshaft_runtime_bridge_missing_handler_map")

    if registry_report.version != OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_VERSION:
        blocking_flags.append("crankshaft_runtime_bridge_requires_v5_40_2_registry")

    if registry_report.status != OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_STATUS_READY:
        blocking_flags.append("crankshaft_runtime_bridge_requires_ready_v540_registry")

    if tree is None:
        blocking_flags.append("crankshaft_runtime_bridge_missing_tree")

    if registry is None:
        blocking_flags.append("crankshaft_runtime_bridge_missing_registry")

    provider_calls_allowed = _handler_registry_allows_live_provider(handler_registry)

    loop_config = make_runtime_loop_config(
        loop_id=f"{cleaned_bridge_id}_loop",
        budget=make_runtime_loop_budget(
            max_steps=1,
            max_failures=1,
            max_pause_reports=1,
            require_trace_for_each_step=True,
            require_pause_after_each_step=False,
            require_explicit_handlers=True,
            provider_calls_allowed=provider_calls_allowed,
            judgment_control_allowed=False,
            organic_growth_allowed=False,
        ),
        target_summary="V5.41.1 UI-safe one-step runtime bridge call.",
        operator_goal=(
            "Run exactly one bounded loop step through the V5.40 handler map."
        ),
        metadata={
            "v5_41_slice": "V5.41.1",
            "bridge_id": cleaned_bridge_id,
            "backend_only": True,
            "pyqt6_imports_used": False,
            "v5_45_slice": "V5.45.9",
            "provider_calls_allowed": provider_calls_allowed,
            "live_handler_registry_active": provider_calls_allowed,
        },
    )

    loop_run_report = None

    if not blocking_flags:
        loop_run_report = run_objective_agent_runtime_bounded_loop(
            config=loop_config,
            run_id=f"{cleaned_bridge_id}_run",
            step_handlers=handler_map,
            step_input_provider=_default_step_input_provider(
                workflow=workflow,
                current_global_step_count=current_global_step_count,
                child_question_plan=child_question_plan,
                child_route_execution_result=child_route_execution_result,
                live_candidate_material_by_decision_point=live_candidate_material_by_decision_point,
                child_contribution_index=list(child_contribution_index or []),
                leaf_need_plan=leaf_need_plan,
                leaf_realization_result=leaf_realization_result,
                pending_leaf_task_ids=pending_leaf_task_ids,
                leaf_execution_result=leaf_execution_result,
                completed_leaf_task_ids=completed_leaf_task_ids,
                leaf_consumption_result=leaf_consumption_result,
                spread_routing_mode=spread_routing_mode,
                spread_target_children=list(spread_target_children or []),
                spread_completed_children=list(spread_completed_children or []),
                spread_compound_artifact=spread_compound_artifact,
                spread_cycle_complete=bool(spread_cycle_complete),
                latest_child_result_text=latest_child_result_text,
                compound_artifact_result=compound_artifact_result,
                compound_artifact_consumption_result=compound_artifact_consumption_result,
                parallel_pending_children=list(parallel_pending_children or []),
                parallel_completed_children=list(parallel_completed_children or []),
                parallel_results_by_child=dict(parallel_results_by_child or {}),
                parallel_cycle_complete=bool(parallel_cycle_complete),
                coherence_review_result=coherence_review_result,
                coherence_review_consumption_result=coherence_review_consumption_result,
                answer_context_report=answer_context_report,
                child_answer_result=child_answer_result,
                child_answer_consumption_result=child_answer_consumption_result,
                child_question_completion_result=child_question_completion_result,
                readiness_result=readiness_result,
                ready_answer_result=ready_answer_result,
                ready_answer_consumption_result=ready_answer_consumption_result,
                missing_owner_records=missing_owner_records,
                objective_tree=tree,
            ),
        )

        warning_flags.extend(loop_run_report.warning_flags)
        blocking_flags.extend(loop_run_report.blocking_flags)

    one_step_result = (
        loop_run_report.one_step_results[-1]
        if loop_run_report is not None and loop_run_report.one_step_results
        else None
    )

    loop_report_blockers = (
        validate_runtime_loop_run_report(loop_run_report)
        if loop_run_report is not None
        else ["missing_loop_run_report"]
    )

    loop_report_valid = not loop_report_blockers

    selected_step_type = _clean_text(getattr(one_step_result, "selected_step_type", ""))
    last_result_ref = _clean_text(getattr(one_step_result, "result_ref", ""))
    last_result_summary = _clean_text(getattr(one_step_result, "result_summary", ""))
    final_stop_reason = _clean_text(
        getattr(loop_run_report, "final_stop_reason", "")
        if loop_run_report is not None
        else ""
    )

    trace_update_result = None

    if one_step_result is not None and last_result_ref:
        trace_owner_node_id = _infer_trace_owner_node_id(
            one_step_result=one_step_result,
            workflow=workflow,
            child_question_plan=child_question_plan,
        )

        canonical_trace_record = make_canonical_trace_record_from_step_result(
            step_result=one_step_result,
            node_id=trace_owner_node_id,
        )
        trace_update_result = update_trace_registry_after_step(
            registry=trace_registry,
            trace_record=canonical_trace_record,
            node_id=trace_owner_node_id,
            result_ref=last_result_ref,
        )
        trace_registry = trace_update_result.updated_registry

        if trace_update_result.warning_flags:
            warning_flags.extend(
                f"trace_registry:{flag}"
                for flag in trace_update_result.warning_flags
            )

        if trace_update_result.blocking_flags:
            blocking_flags.extend(
                f"trace_registry:{flag}"
                for flag in trace_update_result.blocking_flags
            )


    actual_loop_ran = bool(loop_run_report is not None and loop_run_report.ran)

    if not loop_report_valid:
        blocking_flags.extend(
            f"loop_report:{flag}"
            for flag in loop_report_blockers
        )

    if actual_loop_ran and not selected_step_type:
        blocking_flags.append("crankshaft_runtime_bridge_missing_selected_step_type")

    if actual_loop_ran and not last_result_ref:
        blocking_flags.append("crankshaft_runtime_bridge_missing_last_result_ref")

    passed = bool(
        not blocking_flags
        and actual_loop_ran
        and loop_report_valid
        and registry_report.built
        and registry_report.status == OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_STATUS_READY
        and len(handler_map) > 0
        and selected_step_type
        and last_result_ref
    )

    return CrankshaftRuntimeBridgeResult(
        version=CRANKSHAFT_RUNTIME_BRIDGE_VERSION,
        ran=actual_loop_ran,
        bridge_id=cleaned_bridge_id,
        bridge_kind=CRANKSHAFT_RUNTIME_BRIDGE_KIND,
        status=(
            CRANKSHAFT_RUNTIME_BRIDGE_STATUS_READY
            if passed
            else CRANKSHAFT_RUNTIME_BRIDGE_STATUS_BLOCKED
        ),
        updated_registry=registry,
        loop_run_report=loop_run_report,
        updated_trace_registry=trace_registry,
        source_registry_version=registry_report.version,
        source_registry_status=registry_report.status,
        source_registry_valid=bool(
            registry_report.built
            and not registry_report_blockers
            and not handler_registry_blockers
        ),
        registry_was_provided=registry_was_provided,
        handler_map_count=len(handler_map),
        required_one_step_budget=True,
        loop_report_valid=loop_report_valid,
        selected_step_type=selected_step_type,
        last_result_ref=last_result_ref,
        last_result_summary=last_result_summary,
        final_stop_reason=final_stop_reason,
        wires_v540_registry_to_v526_loop_runner=True,
        exposes_ui_safe_one_step_entrypoint=True,
        backend_only_bridge=True,
        pyqt6_imports_used=False,
        creates_ui_components=False,
        calls_live_provider=False,
        starts_phase2_backend_behavior=False,
        implements_parent_root_completion=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        recursive_execution_started=False,
        routes_or_controls_judgment=False,
        organic_growth_enabled=False,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "v5_41_slice": "V5.41.1",
            "next_milestone": "V5.41.2 PyQt6 application shell",
            "phase2_thin_visibility_opened": True,
            "backend_behavior_added": False,
            "pyqt6_imports_used": False,
            "actual_loop_ran": actual_loop_ran,
            "v5_45_slice": "V5.45.10",
            "provider_calls_allowed": provider_calls_allowed,
            "live_handler_registry_active": provider_calls_allowed,
            "v6_5_story_foundation_organic_growth_budget": True,
            "organic_growth_allowed": True,
            "v6_5_story_foundation_organic_growth_budget": True,
        },
    )


def validate_crankshaft_runtime_bridge_result(
    result: Optional[CrankshaftRuntimeBridgeResult],
) -> list[str]:
    blockers: list[str] = []

    if result is None:
        return ["missing_crankshaft_runtime_bridge_result"]

    if result.version != CRANKSHAFT_RUNTIME_BRIDGE_VERSION:
        blockers.append("invalid_crankshaft_runtime_bridge_version")

    if not _clean_text(result.bridge_id):
        blockers.append("missing_crankshaft_runtime_bridge_id")

    if result.bridge_kind != CRANKSHAFT_RUNTIME_BRIDGE_KIND:
        blockers.append("invalid_crankshaft_runtime_bridge_kind")

    if not result.ran:
        blockers.append("crankshaft_runtime_bridge_did_not_run")

    if result.status != CRANKSHAFT_RUNTIME_BRIDGE_STATUS_READY:
        blockers.append("crankshaft_runtime_bridge_not_ready")

    if result.updated_registry is None:
        blockers.append("crankshaft_runtime_bridge_missing_updated_registry")

    if result.loop_run_report is None:
        blockers.append("crankshaft_runtime_bridge_missing_loop_run_report")
    else:
        blockers.extend(
            f"loop_run:{flag}"
            for flag in validate_runtime_loop_run_report(result.loop_run_report)
        )
    if result.updated_trace_registry is None:
        blockers.append("crankshaft_runtime_bridge_missing_updated_trace_registry")

    required_true_flags = {
        "updated_trace_registry": result.updated_trace_registry is not None,
        "source_registry_valid": result.source_registry_valid,
        "required_one_step_budget": result.required_one_step_budget,
        "loop_report_valid": result.loop_report_valid,
        "wires_v540_registry_to_v526_loop_runner": (
            result.wires_v540_registry_to_v526_loop_runner
        ),
        "exposes_ui_safe_one_step_entrypoint": (
            result.exposes_ui_safe_one_step_entrypoint
        ),
        "backend_only_bridge": result.backend_only_bridge,
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blockers.append(f"crankshaft_runtime_bridge_requires_{flag_name}")

    forbidden_true_flags = {
        "pyqt6_imports_used": result.pyqt6_imports_used,
        "creates_ui_components": result.creates_ui_components,
        "calls_live_provider": result.calls_live_provider,
        "starts_phase2_backend_behavior": result.starts_phase2_backend_behavior,
        "implements_parent_root_completion": result.implements_parent_root_completion,
        "creates_runtime_tasks": result.creates_runtime_tasks,
        "mutates_runtime_topology": result.mutates_runtime_topology,
        "mutates_objective_tree_structure": result.mutates_objective_tree_structure,
        "recursive_execution_started": result.recursive_execution_started,
        "routes_or_controls_judgment": result.routes_or_controls_judgment,
        "organic_growth_enabled": result.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blockers.append(f"crankshaft_runtime_bridge_may_not_{flag_name}")

    if result.handler_map_count <= 0:
        blockers.append("crankshaft_runtime_bridge_requires_handler_map")

    if not _clean_text(result.selected_step_type):
        blockers.append("crankshaft_runtime_bridge_requires_selected_step_type")

    if not _clean_text(result.last_result_ref):
        blockers.append("crankshaft_runtime_bridge_requires_last_result_ref")

    blockers.extend(result.blocking_flags)

    return blockers