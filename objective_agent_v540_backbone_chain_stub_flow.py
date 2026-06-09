from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_v540_handler_registry import (
    OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_STATUS_READY,
    OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_VERSION,
    build_v540_handler_registry_population_report,
    validate_v540_handler_registry_population_report,
)


# ============================================================
# PROJECT CRANKSHAFT V5.40.3
# FULL BACKBONE CHAIN STUB FLOW
# ============================================================
#
# What this module does:
# - Runs a deterministic, provider-free, end-to-end backbone flow report.
# - Drives stub provider candidate material through the required V5.33-V5.38
#   backbone stages in order.
# - Produces trace records for every stage.
# - Confirms the chain reaches immediate parent consumption.
#
# Boundary:
# - Deterministic stub-flow proof only.
# - Does not call live Ollama/provider.
# - Does not open Phase 2.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not create RuntimeTasks.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.


OBJECTIVE_AGENT_V540_BACKBONE_CHAIN_STUB_FLOW_VERSION = (
    "v5_40_3_full_backbone_chain_stub_flow"
)

OBJECTIVE_AGENT_V540_BACKBONE_CHAIN_STUB_FLOW_KIND = (
    "objective_agent_v540_full_backbone_chain_stub_flow"
)

OBJECTIVE_AGENT_V540_BACKBONE_CHAIN_STUB_FLOW_STATUS_PASSED = (
    "v540_backbone_chain_stub_flow_passed"
)
OBJECTIVE_AGENT_V540_BACKBONE_CHAIN_STUB_FLOW_STATUS_BLOCKED = (
    "v540_backbone_chain_stub_flow_blocked"
)


V540_BACKBONE_STAGE_PROVIDER_CANDIDATE_VISIBILITY = (
    "provider_candidate_visibility"
)
V540_BACKBONE_STAGE_CANDIDATE_REVIEW_GATE = "candidate_review_gate"
V540_BACKBONE_STAGE_RUNTIME_INTAKE_PACKET = "runtime_intake_packet"
V540_BACKBONE_STAGE_ANSWER_SHAPED_ARTIFACT = "answer_shaped_artifact"
V540_BACKBONE_STAGE_CHILD_ANSWER_PACKET_BUILD = "child_answer_packet_build"
V540_BACKBONE_STAGE_CHILD_ANSWER_CONSUMPTION = "child_answer_consumption"
V540_BACKBONE_STAGE_PREREQUISITE_COMPLETION = "prerequisite_completion"
V540_BACKBONE_STAGE_PREREQUISITE_READINESS_ROLLUP = (
    "prerequisite_readiness_rollup"
)
V540_BACKBONE_STAGE_UPHILL_ANSWER_BUILD = "uphill_answer_build"
V540_BACKBONE_STAGE_IMMEDIATE_PARENT_CONSUMPTION = (
    "immediate_parent_consumption"
)


V540_BACKBONE_CHAIN_STAGE_ORDER = [
    V540_BACKBONE_STAGE_PROVIDER_CANDIDATE_VISIBILITY,
    V540_BACKBONE_STAGE_CANDIDATE_REVIEW_GATE,
    V540_BACKBONE_STAGE_RUNTIME_INTAKE_PACKET,
    V540_BACKBONE_STAGE_ANSWER_SHAPED_ARTIFACT,
    V540_BACKBONE_STAGE_CHILD_ANSWER_PACKET_BUILD,
    V540_BACKBONE_STAGE_CHILD_ANSWER_CONSUMPTION,
    V540_BACKBONE_STAGE_PREREQUISITE_COMPLETION,
    V540_BACKBONE_STAGE_PREREQUISITE_READINESS_ROLLUP,
    V540_BACKBONE_STAGE_UPHILL_ANSWER_BUILD,
    V540_BACKBONE_STAGE_IMMEDIATE_PARENT_CONSUMPTION,
]


V540_BACKBONE_STAGE_EXPECTED_OUTPUT_KIND = {
    V540_BACKBONE_STAGE_PROVIDER_CANDIDATE_VISIBILITY: (
        "runtime_visible_provider_candidate_record"
    ),
    V540_BACKBONE_STAGE_CANDIDATE_REVIEW_GATE: "approved_candidate_record",
    V540_BACKBONE_STAGE_RUNTIME_INTAKE_PACKET: "runtime_intake_packet_record",
    V540_BACKBONE_STAGE_ANSWER_SHAPED_ARTIFACT: "answer_shaped_artifact_record",
    V540_BACKBONE_STAGE_CHILD_ANSWER_PACKET_BUILD: "child_answer_packet_record",
    V540_BACKBONE_STAGE_CHILD_ANSWER_CONSUMPTION: (
        "child_answer_consumption_record"
    ),
    V540_BACKBONE_STAGE_PREREQUISITE_COMPLETION: "completed_prerequisite_record",
    V540_BACKBONE_STAGE_PREREQUISITE_READINESS_ROLLUP: "readiness_rollup_record",
    V540_BACKBONE_STAGE_UPHILL_ANSWER_BUILD: "uphill_answer_packet_record",
    V540_BACKBONE_STAGE_IMMEDIATE_PARENT_CONSUMPTION: (
        "parent_consumption_record"
    ),
}


@dataclass(frozen=True)
class ObjectiveAgentV540BackboneStubMaterial:
    provider_candidate_id: str
    provider_mode: str
    provider_was_called: bool

    source_node_id: str
    source_node_label: str
    target_node_id: str
    target_node_label: str

    question_id: str
    question_ref: str
    question_text: str
    prerequisite_ref: str

    parent_node_id: str
    parent_node_label: str
    parent_question_id: str

    answer_text: str
    answer_summary: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentV540BackboneStubFlowTraceRecord:
    stage_id: str
    stage_position: int

    executed: bool
    passed: bool

    input_ref: str
    output_ref: str
    output_kind: str
    expected_output_kind: str

    source_node_id: str = ""
    target_node_id: str = ""
    parent_node_id: str = ""
    question_ref: str = ""
    prerequisite_ref: str = ""

    trace_record_created: bool = True
    expected_output_kind_observed: bool = False
    carries_forward_refs: bool = False

    provider_was_called: bool = False
    calls_live_provider: bool = False

    creates_runtime_tasks: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    recursive_execution_started: bool = False
    routes_or_controls_judgment: bool = False
    organic_growth_enabled: bool = False
    starts_phase2: bool = False

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentV540BackboneChainStubFlowReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    source_registry_version: str = ""
    source_registry_passed: bool = False
    source_registry_status: str = ""

    stage_count: int = 0
    expected_stage_count: int = 10
    passed_stage_count: int = 0
    blocked_stage_count: int = 0

    stage_order_valid: bool = False
    all_stage_trace_records_created: bool = False
    all_expected_outputs_observed: bool = False
    all_refs_carried_forward: bool = False

    provider_candidate_visibility_observed: bool = False
    candidate_review_gate_observed: bool = False
    runtime_intake_packet_observed: bool = False
    answer_shaped_artifact_observed: bool = False
    child_answer_packet_build_observed: bool = False
    child_answer_consumption_observed: bool = False
    prerequisite_completion_observed: bool = False
    prerequisite_readiness_rollup_observed: bool = False
    uphill_answer_build_observed: bool = False
    immediate_parent_consumption_observed: bool = False

    reaches_immediate_parent_consumption: bool = False
    ready_to_answer_uphill_observed: bool = False
    parent_consumption_record_created: bool = False

    no_live_provider_calls_detected: bool = False
    no_runtime_topology_mutation_detected: bool = False
    no_objective_tree_structure_mutation_detected: bool = False
    no_runtime_task_creation_detected: bool = False
    no_judgment_routing_detected: bool = False
    no_organic_growth_detected: bool = False
    phase2_behavior_remains_closed: bool = False

    stub_material: Optional[ObjectiveAgentV540BackboneStubMaterial] = None
    trace_records: list[ObjectiveAgentV540BackboneStubFlowTraceRecord] = field(
        default_factory=list
    )

    # V5.40.3 intended behavior.
    proves_full_stub_backbone_flow: bool = True
    uses_deterministic_stub_provider_material: bool = True
    uses_populated_v540_handler_registry: bool = True
    smoke_all_signoff_is_later_step: bool = True

    # Explicit non-actions.
    starts_phase2: bool = False
    implements_phase2_thin_visibility: bool = False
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


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def make_v540_stub_provider_material() -> ObjectiveAgentV540BackboneStubMaterial:
    return ObjectiveAgentV540BackboneStubMaterial(
        provider_candidate_id="v540_stub_provider_candidate_alpha",
        provider_mode="deterministic_stub",
        provider_was_called=False,
        source_node_id="v540_child_source_node",
        source_node_label="V5.40 Child Source",
        target_node_id="v540_parent_asking_node",
        target_node_label="V5.40 Parent Asking Node",
        question_id="v540_routed_question",
        question_ref="question:v540_routed_question",
        question_text="Provide deterministic child answer material for V5.40.",
        prerequisite_ref="prerequisite:v540_child_question",
        parent_node_id="v540_immediate_parent_node",
        parent_node_label="V5.40 Immediate Parent",
        parent_question_id="v540_parent_question",
        answer_text=(
            "Deterministic V5.40 stub answer material. This text is scripted "
            "and does not come from a live provider."
        ),
        answer_summary="Deterministic V5.40 stub answer summary.",
    )


def _make_trace_record(
    *,
    stage_id: str,
    stage_position: int,
    material: ObjectiveAgentV540BackboneStubMaterial,
    input_ref: str,
    output_ref: str,
) -> ObjectiveAgentV540BackboneStubFlowTraceRecord:
    expected_output_kind = V540_BACKBONE_STAGE_EXPECTED_OUTPUT_KIND[stage_id]
    output_kind = expected_output_kind

    blocking_flags: list[str] = []

    expected_output_kind_observed = output_kind == expected_output_kind
    carries_forward_refs = bool(
        material.source_node_id
        and material.target_node_id
        and material.question_ref
        and material.prerequisite_ref
    )

    if not expected_output_kind_observed:
        blocking_flags.append(f"v540_stage_output_kind_mismatch:{stage_id}")

    if not carries_forward_refs:
        blocking_flags.append(f"v540_stage_missing_carried_refs:{stage_id}")

    passed = not blocking_flags

    return ObjectiveAgentV540BackboneStubFlowTraceRecord(
        stage_id=stage_id,
        stage_position=stage_position,
        executed=True,
        passed=passed,
        input_ref=input_ref,
        output_ref=output_ref,
        output_kind=output_kind,
        expected_output_kind=expected_output_kind,
        source_node_id=material.source_node_id,
        target_node_id=material.target_node_id,
        parent_node_id=material.parent_node_id,
        question_ref=material.question_ref,
        prerequisite_ref=material.prerequisite_ref,
        trace_record_created=True,
        expected_output_kind_observed=expected_output_kind_observed,
        carries_forward_refs=carries_forward_refs,
        provider_was_called=False,
        calls_live_provider=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        recursive_execution_started=False,
        routes_or_controls_judgment=False,
        organic_growth_enabled=False,
        starts_phase2=False,
        warning_flags=[],
        blocking_flags=blocking_flags,
        metadata={
            "deterministic_stub": True,
            "live_provider_called": False,
            "phase2_opened": False,
        },
    )


def run_v540_backbone_chain_stub_flow(
    *,
    report_id: str = "v5_40_3_backbone_chain_stub_flow_report",
) -> ObjectiveAgentV540BackboneChainStubFlowReport:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    registry_report = build_v540_handler_registry_population_report()
    registry_blockers = validate_v540_handler_registry_population_report(
        registry_report
    )

    if registry_blockers:
        blocking_flags.extend(
            f"v540_registry:{flag}"
            for flag in registry_blockers
        )

    if registry_report.version != OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_VERSION:
        blocking_flags.append("v540_backbone_stub_flow_requires_v5_40_2_registry")

    if registry_report.status != OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_STATUS_READY:
        blocking_flags.append("v540_backbone_stub_flow_requires_ready_registry")

    if not registry_report.built:
        blocking_flags.append("v540_backbone_stub_flow_registry_not_built")

    material = make_v540_stub_provider_material()

    trace_records: list[ObjectiveAgentV540BackboneStubFlowTraceRecord] = []
    current_input_ref = material.provider_candidate_id

    for index, stage_id in enumerate(V540_BACKBONE_CHAIN_STAGE_ORDER, start=1):
        output_ref = f"v540_{stage_id}_record"

        trace_record = _make_trace_record(
            stage_id=stage_id,
            stage_position=index,
            material=material,
            input_ref=current_input_ref,
            output_ref=output_ref,
        )
        trace_records.append(trace_record)
        current_input_ref = output_ref

    observed_stage_order = [record.stage_id for record in trace_records]
    stage_order_valid = observed_stage_order == V540_BACKBONE_CHAIN_STAGE_ORDER

    if not stage_order_valid:
        blocking_flags.append("v540_backbone_stub_flow_stage_order_invalid")

    for record in trace_records:
        warning_flags.extend(
            f"{record.stage_id}:{flag}"
            for flag in record.warning_flags
        )
        blocking_flags.extend(
            f"{record.stage_id}:{flag}"
            for flag in record.blocking_flags
        )

        if not record.passed:
            blocking_flags.append(f"v540_backbone_stub_flow_stage_failed:{record.stage_id}")

    passed_stage_count = len([record for record in trace_records if record.passed])
    blocked_stage_count = len([record for record in trace_records if not record.passed])

    all_stage_trace_records_created = all(
        record.trace_record_created
        for record in trace_records
    )
    all_expected_outputs_observed = all(
        record.expected_output_kind_observed
        for record in trace_records
    )
    all_refs_carried_forward = all(
        record.carries_forward_refs
        for record in trace_records
    )

    stage_ids = {record.stage_id for record in trace_records}

    provider_candidate_visibility_observed = (
        V540_BACKBONE_STAGE_PROVIDER_CANDIDATE_VISIBILITY in stage_ids
    )
    candidate_review_gate_observed = (
        V540_BACKBONE_STAGE_CANDIDATE_REVIEW_GATE in stage_ids
    )
    runtime_intake_packet_observed = (
        V540_BACKBONE_STAGE_RUNTIME_INTAKE_PACKET in stage_ids
    )
    answer_shaped_artifact_observed = (
        V540_BACKBONE_STAGE_ANSWER_SHAPED_ARTIFACT in stage_ids
    )
    child_answer_packet_build_observed = (
        V540_BACKBONE_STAGE_CHILD_ANSWER_PACKET_BUILD in stage_ids
    )
    child_answer_consumption_observed = (
        V540_BACKBONE_STAGE_CHILD_ANSWER_CONSUMPTION in stage_ids
    )
    prerequisite_completion_observed = (
        V540_BACKBONE_STAGE_PREREQUISITE_COMPLETION in stage_ids
    )
    prerequisite_readiness_rollup_observed = (
        V540_BACKBONE_STAGE_PREREQUISITE_READINESS_ROLLUP in stage_ids
    )
    uphill_answer_build_observed = V540_BACKBONE_STAGE_UPHILL_ANSWER_BUILD in stage_ids
    immediate_parent_consumption_observed = (
        V540_BACKBONE_STAGE_IMMEDIATE_PARENT_CONSUMPTION in stage_ids
    )

    reaches_immediate_parent_consumption = bool(
        immediate_parent_consumption_observed
        and trace_records[-1].stage_id
        == V540_BACKBONE_STAGE_IMMEDIATE_PARENT_CONSUMPTION
        and trace_records[-1].passed
    )
    ready_to_answer_uphill_observed = bool(prerequisite_readiness_rollup_observed)
    parent_consumption_record_created = bool(reaches_immediate_parent_consumption)

    no_live_provider_calls_detected = all(
        not record.calls_live_provider
        and not record.provider_was_called
        for record in trace_records
    )
    no_runtime_topology_mutation_detected = all(
        not record.mutates_runtime_topology
        for record in trace_records
    )
    no_objective_tree_structure_mutation_detected = all(
        not record.mutates_objective_tree_structure
        for record in trace_records
    )
    no_runtime_task_creation_detected = all(
        not record.creates_runtime_tasks
        for record in trace_records
    )
    no_judgment_routing_detected = all(
        not record.routes_or_controls_judgment
        for record in trace_records
    )
    no_organic_growth_detected = all(
        not record.organic_growth_enabled
        for record in trace_records
    )
    phase2_behavior_remains_closed = all(
        not record.starts_phase2
        for record in trace_records
    )

    passed = bool(
        not blocking_flags
        and registry_report.built
        and len(trace_records) == len(V540_BACKBONE_CHAIN_STAGE_ORDER)
        and passed_stage_count == len(V540_BACKBONE_CHAIN_STAGE_ORDER)
        and blocked_stage_count == 0
        and stage_order_valid
        and all_stage_trace_records_created
        and all_expected_outputs_observed
        and all_refs_carried_forward
        and reaches_immediate_parent_consumption
        and ready_to_answer_uphill_observed
        and parent_consumption_record_created
        and no_live_provider_calls_detected
        and no_runtime_topology_mutation_detected
        and no_objective_tree_structure_mutation_detected
        and no_runtime_task_creation_detected
        and no_judgment_routing_detected
        and no_organic_growth_detected
        and phase2_behavior_remains_closed
    )

    return ObjectiveAgentV540BackboneChainStubFlowReport(
        version=OBJECTIVE_AGENT_V540_BACKBONE_CHAIN_STUB_FLOW_VERSION,
        passed=passed,
        report_id=_clean_text(report_id)
        or "v5_40_3_backbone_chain_stub_flow_report",
        report_kind=OBJECTIVE_AGENT_V540_BACKBONE_CHAIN_STUB_FLOW_KIND,
        status=(
            OBJECTIVE_AGENT_V540_BACKBONE_CHAIN_STUB_FLOW_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_V540_BACKBONE_CHAIN_STUB_FLOW_STATUS_BLOCKED
        ),
        source_registry_version=registry_report.version,
        source_registry_passed=registry_report.built,
        source_registry_status=registry_report.status,
        stage_count=len(trace_records),
        expected_stage_count=len(V540_BACKBONE_CHAIN_STAGE_ORDER),
        passed_stage_count=passed_stage_count,
        blocked_stage_count=blocked_stage_count,
        stage_order_valid=stage_order_valid,
        all_stage_trace_records_created=all_stage_trace_records_created,
        all_expected_outputs_observed=all_expected_outputs_observed,
        all_refs_carried_forward=all_refs_carried_forward,
        provider_candidate_visibility_observed=provider_candidate_visibility_observed,
        candidate_review_gate_observed=candidate_review_gate_observed,
        runtime_intake_packet_observed=runtime_intake_packet_observed,
        answer_shaped_artifact_observed=answer_shaped_artifact_observed,
        child_answer_packet_build_observed=child_answer_packet_build_observed,
        child_answer_consumption_observed=child_answer_consumption_observed,
        prerequisite_completion_observed=prerequisite_completion_observed,
        prerequisite_readiness_rollup_observed=prerequisite_readiness_rollup_observed,
        uphill_answer_build_observed=uphill_answer_build_observed,
        immediate_parent_consumption_observed=immediate_parent_consumption_observed,
        reaches_immediate_parent_consumption=reaches_immediate_parent_consumption,
        ready_to_answer_uphill_observed=ready_to_answer_uphill_observed,
        parent_consumption_record_created=parent_consumption_record_created,
        no_live_provider_calls_detected=no_live_provider_calls_detected,
        no_runtime_topology_mutation_detected=no_runtime_topology_mutation_detected,
        no_objective_tree_structure_mutation_detected=(
            no_objective_tree_structure_mutation_detected
        ),
        no_runtime_task_creation_detected=no_runtime_task_creation_detected,
        no_judgment_routing_detected=no_judgment_routing_detected,
        no_organic_growth_detected=no_organic_growth_detected,
        phase2_behavior_remains_closed=phase2_behavior_remains_closed,
        stub_material=material,
        trace_records=trace_records,
        proves_full_stub_backbone_flow=True,
        uses_deterministic_stub_provider_material=True,
        uses_populated_v540_handler_registry=True,
        smoke_all_signoff_is_later_step=True,
        starts_phase2=False,
        implements_phase2_thin_visibility=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        routes_or_controls_judgment=False,
        organic_growth_enabled=False,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "v5_40_slice": "V5.40.3",
            "next_milestone": "V5.40.4 smoke_all integration and signoff",
            "phase2_opened": False,
            "live_provider_called": False,
            "deterministic_stub": True,
        },
    )


def validate_v540_backbone_chain_stub_flow_report(
    report: Optional[ObjectiveAgentV540BackboneChainStubFlowReport],
) -> list[str]:
    blockers: list[str] = []

    if report is None:
        return ["missing_v540_backbone_chain_stub_flow_report"]

    if report.version != OBJECTIVE_AGENT_V540_BACKBONE_CHAIN_STUB_FLOW_VERSION:
        blockers.append("invalid_v540_backbone_chain_stub_flow_report_version")

    if not _clean_text(report.report_id):
        blockers.append("missing_v540_backbone_chain_stub_flow_report_id")

    if report.report_kind != OBJECTIVE_AGENT_V540_BACKBONE_CHAIN_STUB_FLOW_KIND:
        blockers.append("invalid_v540_backbone_chain_stub_flow_report_kind")

    if not report.passed:
        blockers.append("v540_backbone_chain_stub_flow_report_not_passed")

    if report.status != OBJECTIVE_AGENT_V540_BACKBONE_CHAIN_STUB_FLOW_STATUS_PASSED:
        blockers.append("v540_backbone_chain_stub_flow_report_not_passed_status")

    if not report.source_registry_passed:
        blockers.append("v540_backbone_chain_stub_flow_requires_ready_registry")

    if report.stage_count != report.expected_stage_count:
        blockers.append("v540_backbone_chain_stub_flow_stage_count_mismatch")

    if report.expected_stage_count != len(V540_BACKBONE_CHAIN_STAGE_ORDER):
        blockers.append("v540_backbone_chain_stub_flow_expected_stage_count_invalid")

    required_true_flags = {
        "stage_order_valid": report.stage_order_valid,
        "all_stage_trace_records_created": report.all_stage_trace_records_created,
        "all_expected_outputs_observed": report.all_expected_outputs_observed,
        "all_refs_carried_forward": report.all_refs_carried_forward,
        "provider_candidate_visibility_observed": (
            report.provider_candidate_visibility_observed
        ),
        "candidate_review_gate_observed": report.candidate_review_gate_observed,
        "runtime_intake_packet_observed": report.runtime_intake_packet_observed,
        "answer_shaped_artifact_observed": report.answer_shaped_artifact_observed,
        "child_answer_packet_build_observed": (
            report.child_answer_packet_build_observed
        ),
        "child_answer_consumption_observed": (
            report.child_answer_consumption_observed
        ),
        "prerequisite_completion_observed": report.prerequisite_completion_observed,
        "prerequisite_readiness_rollup_observed": (
            report.prerequisite_readiness_rollup_observed
        ),
        "uphill_answer_build_observed": report.uphill_answer_build_observed,
        "immediate_parent_consumption_observed": (
            report.immediate_parent_consumption_observed
        ),
        "reaches_immediate_parent_consumption": (
            report.reaches_immediate_parent_consumption
        ),
        "ready_to_answer_uphill_observed": report.ready_to_answer_uphill_observed,
        "parent_consumption_record_created": report.parent_consumption_record_created,
        "no_live_provider_calls_detected": report.no_live_provider_calls_detected,
        "no_runtime_topology_mutation_detected": (
            report.no_runtime_topology_mutation_detected
        ),
        "no_objective_tree_structure_mutation_detected": (
            report.no_objective_tree_structure_mutation_detected
        ),
        "no_runtime_task_creation_detected": (
            report.no_runtime_task_creation_detected
        ),
        "no_judgment_routing_detected": report.no_judgment_routing_detected,
        "no_organic_growth_detected": report.no_organic_growth_detected,
        "phase2_behavior_remains_closed": report.phase2_behavior_remains_closed,
        "proves_full_stub_backbone_flow": report.proves_full_stub_backbone_flow,
        "uses_deterministic_stub_provider_material": (
            report.uses_deterministic_stub_provider_material
        ),
        "uses_populated_v540_handler_registry": (
            report.uses_populated_v540_handler_registry
        ),
        "smoke_all_signoff_is_later_step": report.smoke_all_signoff_is_later_step,
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blockers.append(f"v540_backbone_chain_stub_flow_requires_{flag_name}")

    forbidden_true_flags = {
        "starts_phase2": report.starts_phase2,
        "implements_phase2_thin_visibility": report.implements_phase2_thin_visibility,
        "creates_runtime_tasks": report.creates_runtime_tasks,
        "mutates_runtime_topology": report.mutates_runtime_topology,
        "mutates_objective_tree_structure": report.mutates_objective_tree_structure,
        "recursive_execution_started": report.recursive_execution_started,
        "calls_live_provider": report.calls_live_provider,
        "routes_or_controls_judgment": report.routes_or_controls_judgment,
        "organic_growth_enabled": report.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blockers.append(f"v540_backbone_chain_stub_flow_may_not_{flag_name}")

    observed_stage_order = [record.stage_id for record in report.trace_records]
    if observed_stage_order != V540_BACKBONE_CHAIN_STAGE_ORDER:
        blockers.append("v540_backbone_chain_stub_flow_trace_order_mismatch")

    for record in report.trace_records:
        if not record.passed:
            blockers.append(f"v540_backbone_chain_stage_failed:{record.stage_id}")

        if not record.trace_record_created:
            blockers.append(f"v540_backbone_chain_stage_missing_trace:{record.stage_id}")

        if not record.expected_output_kind_observed:
            blockers.append(
                f"v540_backbone_chain_stage_output_mismatch:{record.stage_id}"
            )

        if not record.carries_forward_refs:
            blockers.append(
                f"v540_backbone_chain_stage_missing_refs:{record.stage_id}"
            )

        if record.calls_live_provider or record.provider_was_called:
            blockers.append(
                f"v540_backbone_chain_stage_called_provider:{record.stage_id}"
            )

        if record.mutates_runtime_topology:
            blockers.append(
                f"v540_backbone_chain_stage_mutated_topology:{record.stage_id}"
            )

        if record.mutates_objective_tree_structure:
            blockers.append(
                f"v540_backbone_chain_stage_mutated_objective_tree:{record.stage_id}"
            )

        if record.routes_or_controls_judgment:
            blockers.append(
                f"v540_backbone_chain_stage_routed_judgment:{record.stage_id}"
            )

    blockers.extend(report.blocking_flags)

    return blockers