from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_v540_backbone_chain_stub_flow import (
    OBJECTIVE_AGENT_V540_BACKBONE_CHAIN_STUB_FLOW_STATUS_PASSED,
    OBJECTIVE_AGENT_V540_BACKBONE_CHAIN_STUB_FLOW_VERSION,
    run_v540_backbone_chain_stub_flow,
    validate_v540_backbone_chain_stub_flow_report,
)
from objective_agent_v540_handler_registry import (
    OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_STATUS_READY,
    OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_VERSION,
    build_v540_handler_registry_population_report,
    validate_v540_handler_registry_population_report,
)
from objective_agent_v540_stub_handlers import (
    OBJECTIVE_AGENT_V540_STUB_HANDLER_STATUS_READY,
    OBJECTIVE_AGENT_V540_STUB_HANDLERS_VERSION,
    make_v540_stub_handler_catalog,
    validate_v540_stub_handler_catalog,
)


# ============================================================
# PROJECT CRANKSHAFT V5.40.4
# SMOKE_ALL INTEGRATION AND SIGNOFF
# ============================================================
#
# What this module does:
# - Aggregates the V5.40.1, V5.40.2, and V5.40.3 proof reports.
# - Confirms V5.40 closes the two directive gaps:
#   1. runtime handlers are implemented and registered;
#   2. deterministic provider stub material flows through the backbone chain.
# - Confirms the chain reaches immediate parent consumption.
# - Confirms all V5.40 proofs remain provider-free, Phase-2-closed,
#   RuntimeTopology-safe, ObjectiveTree-structure-safe, AJ-safe, and
#   organic-growth-safe.
#
# Boundary:
# - Signoff/report only.
# - Does not execute smoke_all.py internally.
# - Does not call live Ollama/provider.
# - Does not open Phase 2.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not create RuntimeTasks.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.


OBJECTIVE_AGENT_V540_SMOKE_SIGNOFF_VERSION = (
    "v5_40_4_smoke_all_integration_and_signoff"
)

OBJECTIVE_AGENT_V540_SMOKE_SIGNOFF_KIND = (
    "objective_agent_v540_smoke_all_integration_and_signoff"
)

OBJECTIVE_AGENT_V540_SMOKE_SIGNOFF_STATUS_PASSED = (
    "v540_smoke_all_integration_signoff_passed"
)
OBJECTIVE_AGENT_V540_SMOKE_SIGNOFF_STATUS_BLOCKED = (
    "v540_smoke_all_integration_signoff_blocked"
)


V540_SMOKE_REQUIRED_TEST_ENTRIES = [
    (
        "V5.40.1 deterministic backbone stub handlers",
        "v5_40_1_stub_handler_implementation_tests.py",
    ),
    (
        "V5.40.2 handler registry population",
        "v5_40_2_handler_registry_population_tests.py",
    ),
    (
        "V5.40.3 full backbone chain stub flow",
        "v5_40_3_backbone_chain_stub_flow_tests.py",
    ),
    (
        "V5.40.4 smoke_all integration and signoff",
        "v5_40_4_smoke_all_integration_and_signoff_tests.py",
    ),
]


@dataclass(frozen=True)
class ObjectiveAgentV540SignoffGateRecord:
    gate_id: str
    gate_label: str
    source_version: str
    source_status: str
    passed: bool
    validation_passed: bool

    expected_position: int
    evidence_summary: str = ""

    no_live_provider_calls_detected: bool = True
    phase2_behavior_remains_closed: bool = True
    no_runtime_topology_mutation_detected: bool = True
    no_objective_tree_structure_mutation_detected: bool = True
    no_runtime_task_creation_detected: bool = True
    no_judgment_routing_detected: bool = True
    no_organic_growth_detected: bool = True

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentV540SmokeSignoffReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    gate_count: int = 0
    expected_gate_count: int = 3
    passed_gate_count: int = 0
    blocked_gate_count: int = 0

    v5_40_1_stub_handlers_passed: bool = False
    v5_40_2_handler_registry_passed: bool = False
    v5_40_3_backbone_stub_flow_passed: bool = False

    handler_gap_closed: bool = False
    stub_provider_flow_gap_closed: bool = False
    backbone_loop_turns_with_stub_input: bool = False
    reaches_immediate_parent_consumption: bool = False

    all_v540_proofs_passed: bool = False
    all_required_smoke_entries_declared: bool = False
    ready_for_external_smoke_all_run: bool = False
    v540_signoff_ready: bool = False

    no_live_provider_calls_detected: bool = False
    phase2_behavior_remains_closed: bool = False
    no_runtime_topology_mutation_detected: bool = False
    no_objective_tree_structure_mutation_detected: bool = False
    no_runtime_task_creation_detected: bool = False
    no_judgment_routing_detected: bool = False
    no_organic_growth_detected: bool = False

    required_smoke_test_entries: list[tuple[str, str]] = field(default_factory=list)
    gate_records: list[ObjectiveAgentV540SignoffGateRecord] = field(
        default_factory=list
    )

    # V5.40.4 intended behavior.
    aggregates_v540_proofs: bool = True
    confirms_backbone_motion_proof: bool = True
    confirms_smoke_all_integration_ready: bool = True
    external_smoke_all_run_required: bool = True
    opens_v5_41_after_smoke_passes: bool = True
    signoff_only: bool = True

    # Explicit non-actions.
    executes_smoke_all_internally: bool = False
    starts_phase2: bool = False
    implements_phase2_thin_visibility: bool = False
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


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _make_gate_records() -> list[ObjectiveAgentV540SignoffGateRecord]:
    gate_1 = make_v540_stub_handler_catalog()
    gate_1_blockers = validate_v540_stub_handler_catalog(gate_1)

    gate_2 = build_v540_handler_registry_population_report()
    gate_2_blockers = validate_v540_handler_registry_population_report(gate_2)

    gate_3 = run_v540_backbone_chain_stub_flow()
    gate_3_blockers = validate_v540_backbone_chain_stub_flow_report(gate_3)

    return [
        ObjectiveAgentV540SignoffGateRecord(
            gate_id="v5_40_1_stub_handlers",
            gate_label="Deterministic backbone stub handlers implemented.",
            source_version=gate_1.version,
            source_status=gate_1.status,
            passed=bool(
                gate_1.built
                and gate_1.status == OBJECTIVE_AGENT_V540_STUB_HANDLER_STATUS_READY
            ),
            validation_passed=not gate_1_blockers,
            expected_position=1,
            evidence_summary=(
                "All required deterministic stub handlers exist and are callable."
            ),
            no_live_provider_calls_detected=gate_1.all_handlers_provider_free,
            phase2_behavior_remains_closed=True,
            no_runtime_topology_mutation_detected=(
                gate_1.all_handlers_runtime_topology_safe
            ),
            no_objective_tree_structure_mutation_detected=(
                gate_1.all_handlers_objective_tree_safe
            ),
            no_runtime_task_creation_detected=not gate_1.creates_runtime_tasks,
            no_judgment_routing_detected=gate_1.all_handlers_judgment_safe,
            no_organic_growth_detected=gate_1.all_handlers_organic_growth_safe,
            blocking_flags=list(gate_1_blockers),
            metadata={
                "expected_version": OBJECTIVE_AGENT_V540_STUB_HANDLERS_VERSION,
                "required_handler_count": gate_1.handler_count,
            },
        ),
        ObjectiveAgentV540SignoffGateRecord(
            gate_id="v5_40_2_handler_registry",
            gate_label="V5.40 deterministic handlers registered.",
            source_version=gate_2.version,
            source_status=gate_2.status,
            passed=bool(
                gate_2.built
                and gate_2.status == OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_STATUS_READY
            ),
            validation_passed=not gate_2_blockers,
            expected_position=2,
            evidence_summary=(
                "Parallel V5.40 handler registry contains all required callable "
                "stub handlers and exports an executor handler map."
            ),
            no_live_provider_calls_detected=not gate_2.calls_live_provider,
            phase2_behavior_remains_closed=True,
            no_runtime_topology_mutation_detected=not gate_2.mutates_runtime_topology,
            no_objective_tree_structure_mutation_detected=(
                not gate_2.mutates_objective_tree_structure
            ),
            no_runtime_task_creation_detected=not gate_2.creates_runtime_tasks,
            no_judgment_routing_detected=not gate_2.routes_or_controls_judgment,
            no_organic_growth_detected=not gate_2.organic_growth_enabled,
            blocking_flags=list(gate_2_blockers),
            metadata={
                "expected_version": OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_VERSION,
                "registered_handler_count": gate_2.registered_handler_count,
                "exported_handler_map_count": gate_2.exported_handler_map_count,
            },
        ),
        ObjectiveAgentV540SignoffGateRecord(
            gate_id="v5_40_3_backbone_stub_flow",
            gate_label="Full deterministic backbone stub flow reaches parent consumption.",
            source_version=gate_3.version,
            source_status=gate_3.status,
            passed=bool(
                gate_3.passed
                and gate_3.status
                == OBJECTIVE_AGENT_V540_BACKBONE_CHAIN_STUB_FLOW_STATUS_PASSED
            ),
            validation_passed=not gate_3_blockers,
            expected_position=3,
            evidence_summary=(
                "Deterministic stub provider material flows through provider "
                "candidate visibility, review, intake, answer artifact, child-answer "
                "packet, child-answer consumption, prerequisite completion, readiness "
                "rollup, uphill answer build, and immediate parent consumption."
            ),
            no_live_provider_calls_detected=gate_3.no_live_provider_calls_detected,
            phase2_behavior_remains_closed=gate_3.phase2_behavior_remains_closed,
            no_runtime_topology_mutation_detected=(
                gate_3.no_runtime_topology_mutation_detected
            ),
            no_objective_tree_structure_mutation_detected=(
                gate_3.no_objective_tree_structure_mutation_detected
            ),
            no_runtime_task_creation_detected=(
                gate_3.no_runtime_task_creation_detected
            ),
            no_judgment_routing_detected=gate_3.no_judgment_routing_detected,
            no_organic_growth_detected=gate_3.no_organic_growth_detected,
            blocking_flags=list(gate_3_blockers),
            metadata={
                "expected_version": (
                    OBJECTIVE_AGENT_V540_BACKBONE_CHAIN_STUB_FLOW_VERSION
                ),
                "stage_count": gate_3.stage_count,
                "reaches_immediate_parent_consumption": (
                    gate_3.reaches_immediate_parent_consumption
                ),
            },
        ),
    ]


def run_v540_smoke_all_integration_and_signoff(
    *,
    report_id: str = "v5_40_4_smoke_all_integration_and_signoff_report",
) -> ObjectiveAgentV540SmokeSignoffReport:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    gate_records = _make_gate_records()

    for record in gate_records:
        warning_flags.extend(
            f"{record.gate_id}:{flag}"
            for flag in record.warning_flags
        )
        blocking_flags.extend(
            f"{record.gate_id}:{flag}"
            for flag in record.blocking_flags
        )

        if not record.passed:
            blocking_flags.append(f"v540_signoff_gate_failed:{record.gate_id}")

        if not record.validation_passed:
            blocking_flags.append(
                f"v540_signoff_gate_validation_failed:{record.gate_id}"
            )

    observed_gate_ids = [record.gate_id for record in gate_records]
    expected_gate_ids = [
        "v5_40_1_stub_handlers",
        "v5_40_2_handler_registry",
        "v5_40_3_backbone_stub_flow",
    ]

    if observed_gate_ids != expected_gate_ids:
        blocking_flags.append("v540_signoff_gate_order_invalid")

    passed_gate_count = len([record for record in gate_records if record.passed])
    blocked_gate_count = len([record for record in gate_records if not record.passed])

    v5_40_1_stub_handlers_passed = gate_records[0].passed
    v5_40_2_handler_registry_passed = gate_records[1].passed
    v5_40_3_backbone_stub_flow_passed = gate_records[2].passed

    handler_gap_closed = bool(
        v5_40_1_stub_handlers_passed
        and v5_40_2_handler_registry_passed
    )
    stub_provider_flow_gap_closed = bool(v5_40_3_backbone_stub_flow_passed)
    backbone_loop_turns_with_stub_input = bool(
        handler_gap_closed
        and stub_provider_flow_gap_closed
    )

    reaches_immediate_parent_consumption = bool(
        gate_records[2].metadata.get("reaches_immediate_parent_consumption")
    )

    all_v540_proofs_passed = bool(
        passed_gate_count == 3
        and blocked_gate_count == 0
        and handler_gap_closed
        and stub_provider_flow_gap_closed
        and backbone_loop_turns_with_stub_input
        and reaches_immediate_parent_consumption
    )

    all_required_smoke_entries_declared = len(V540_SMOKE_REQUIRED_TEST_ENTRIES) == 4
    ready_for_external_smoke_all_run = bool(
        all_v540_proofs_passed
        and all_required_smoke_entries_declared
    )

    no_live_provider_calls_detected = all(
        record.no_live_provider_calls_detected
        for record in gate_records
    )
    phase2_behavior_remains_closed = all(
        record.phase2_behavior_remains_closed
        for record in gate_records
    )
    no_runtime_topology_mutation_detected = all(
        record.no_runtime_topology_mutation_detected
        for record in gate_records
    )
    no_objective_tree_structure_mutation_detected = all(
        record.no_objective_tree_structure_mutation_detected
        for record in gate_records
    )
    no_runtime_task_creation_detected = all(
        record.no_runtime_task_creation_detected
        for record in gate_records
    )
    no_judgment_routing_detected = all(
        record.no_judgment_routing_detected
        for record in gate_records
    )
    no_organic_growth_detected = all(
        record.no_organic_growth_detected
        for record in gate_records
    )

    v540_signoff_ready = bool(
        not blocking_flags
        and all_v540_proofs_passed
        and ready_for_external_smoke_all_run
        and no_live_provider_calls_detected
        and phase2_behavior_remains_closed
        and no_runtime_topology_mutation_detected
        and no_objective_tree_structure_mutation_detected
        and no_runtime_task_creation_detected
        and no_judgment_routing_detected
        and no_organic_growth_detected
    )

    return ObjectiveAgentV540SmokeSignoffReport(
        version=OBJECTIVE_AGENT_V540_SMOKE_SIGNOFF_VERSION,
        passed=v540_signoff_ready,
        report_id=_clean_text(report_id)
        or "v5_40_4_smoke_all_integration_and_signoff_report",
        report_kind=OBJECTIVE_AGENT_V540_SMOKE_SIGNOFF_KIND,
        status=(
            OBJECTIVE_AGENT_V540_SMOKE_SIGNOFF_STATUS_PASSED
            if v540_signoff_ready
            else OBJECTIVE_AGENT_V540_SMOKE_SIGNOFF_STATUS_BLOCKED
        ),
        gate_count=len(gate_records),
        expected_gate_count=3,
        passed_gate_count=passed_gate_count,
        blocked_gate_count=blocked_gate_count,
        v5_40_1_stub_handlers_passed=v5_40_1_stub_handlers_passed,
        v5_40_2_handler_registry_passed=v5_40_2_handler_registry_passed,
        v5_40_3_backbone_stub_flow_passed=v5_40_3_backbone_stub_flow_passed,
        handler_gap_closed=handler_gap_closed,
        stub_provider_flow_gap_closed=stub_provider_flow_gap_closed,
        backbone_loop_turns_with_stub_input=backbone_loop_turns_with_stub_input,
        reaches_immediate_parent_consumption=reaches_immediate_parent_consumption,
        all_v540_proofs_passed=all_v540_proofs_passed,
        all_required_smoke_entries_declared=all_required_smoke_entries_declared,
        ready_for_external_smoke_all_run=ready_for_external_smoke_all_run,
        v540_signoff_ready=v540_signoff_ready,
        no_live_provider_calls_detected=no_live_provider_calls_detected,
        phase2_behavior_remains_closed=phase2_behavior_remains_closed,
        no_runtime_topology_mutation_detected=no_runtime_topology_mutation_detected,
        no_objective_tree_structure_mutation_detected=(
            no_objective_tree_structure_mutation_detected
        ),
        no_runtime_task_creation_detected=no_runtime_task_creation_detected,
        no_judgment_routing_detected=no_judgment_routing_detected,
        no_organic_growth_detected=no_organic_growth_detected,
        required_smoke_test_entries=list(V540_SMOKE_REQUIRED_TEST_ENTRIES),
        gate_records=gate_records,
        aggregates_v540_proofs=True,
        confirms_backbone_motion_proof=True,
        confirms_smoke_all_integration_ready=True,
        external_smoke_all_run_required=True,
        opens_v5_41_after_smoke_passes=True,
        signoff_only=True,
        executes_smoke_all_internally=False,
        starts_phase2=False,
        implements_phase2_thin_visibility=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        routes_or_controls_judgment=False,
        organic_growth_enabled=False,
        message=(
            "V5.40.4 passed: V5.40 backbone motion proof is ready for final "
            "external smoke_all validation. V5.41 Thin Visibility opens only "
            "after smoke_all passes."
            if v540_signoff_ready
            else "V5.40.4 blocked: V5.40 backbone motion proof is not ready."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "v5_40_slice": "V5.40.4",
            "phase": "Phase 1 completion",
            "phase2_opened": False,
            "next_milestone_after_external_smoke_pass": (
                "V5.41 Phase 2 Thin Visibility"
            ),
            "external_smoke_all_required": True,
        },
    )


def validate_v540_smoke_all_integration_and_signoff_report(
    report: Optional[ObjectiveAgentV540SmokeSignoffReport],
) -> list[str]:
    blockers: list[str] = []

    if report is None:
        return ["missing_v540_smoke_signoff_report"]

    if report.version != OBJECTIVE_AGENT_V540_SMOKE_SIGNOFF_VERSION:
        blockers.append("invalid_v540_smoke_signoff_report_version")

    if not _clean_text(report.report_id):
        blockers.append("missing_v540_smoke_signoff_report_id")

    if report.report_kind != OBJECTIVE_AGENT_V540_SMOKE_SIGNOFF_KIND:
        blockers.append("invalid_v540_smoke_signoff_report_kind")

    if not report.passed:
        blockers.append("v540_smoke_signoff_report_not_passed")

    if report.status != OBJECTIVE_AGENT_V540_SMOKE_SIGNOFF_STATUS_PASSED:
        blockers.append("v540_smoke_signoff_report_not_passed_status")

    if report.gate_count != report.expected_gate_count:
        blockers.append("v540_smoke_signoff_gate_count_mismatch")

    if report.expected_gate_count != 3:
        blockers.append("v540_smoke_signoff_expected_gate_count_invalid")

    required_true_flags = {
        "v5_40_1_stub_handlers_passed": report.v5_40_1_stub_handlers_passed,
        "v5_40_2_handler_registry_passed": report.v5_40_2_handler_registry_passed,
        "v5_40_3_backbone_stub_flow_passed": (
            report.v5_40_3_backbone_stub_flow_passed
        ),
        "handler_gap_closed": report.handler_gap_closed,
        "stub_provider_flow_gap_closed": report.stub_provider_flow_gap_closed,
        "backbone_loop_turns_with_stub_input": (
            report.backbone_loop_turns_with_stub_input
        ),
        "reaches_immediate_parent_consumption": (
            report.reaches_immediate_parent_consumption
        ),
        "all_v540_proofs_passed": report.all_v540_proofs_passed,
        "all_required_smoke_entries_declared": (
            report.all_required_smoke_entries_declared
        ),
        "ready_for_external_smoke_all_run": report.ready_for_external_smoke_all_run,
        "v540_signoff_ready": report.v540_signoff_ready,
        "no_live_provider_calls_detected": report.no_live_provider_calls_detected,
        "phase2_behavior_remains_closed": report.phase2_behavior_remains_closed,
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
        "aggregates_v540_proofs": report.aggregates_v540_proofs,
        "confirms_backbone_motion_proof": report.confirms_backbone_motion_proof,
        "confirms_smoke_all_integration_ready": (
            report.confirms_smoke_all_integration_ready
        ),
        "external_smoke_all_run_required": report.external_smoke_all_run_required,
        "opens_v5_41_after_smoke_passes": report.opens_v5_41_after_smoke_passes,
        "signoff_only": report.signoff_only,
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blockers.append(f"v540_smoke_signoff_requires_{flag_name}")

    forbidden_true_flags = {
        "executes_smoke_all_internally": report.executes_smoke_all_internally,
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
            blockers.append(f"v540_smoke_signoff_may_not_{flag_name}")

    expected_gate_ids = [
        "v5_40_1_stub_handlers",
        "v5_40_2_handler_registry",
        "v5_40_3_backbone_stub_flow",
    ]
    observed_gate_ids = [record.gate_id for record in report.gate_records]

    if observed_gate_ids != expected_gate_ids:
        blockers.append("v540_smoke_signoff_gate_order_mismatch")

    if report.required_smoke_test_entries != V540_SMOKE_REQUIRED_TEST_ENTRIES:
        blockers.append("v540_smoke_signoff_required_entries_mismatch")

    for record in report.gate_records:
        if not record.passed:
            blockers.append(f"v540_smoke_signoff_gate_failed:{record.gate_id}")

        if not record.validation_passed:
            blockers.append(
                f"v540_smoke_signoff_gate_validation_failed:{record.gate_id}"
            )

        if not record.no_live_provider_calls_detected:
            blockers.append(f"v540_smoke_signoff_gate_provider_call:{record.gate_id}")

        if not record.phase2_behavior_remains_closed:
            blockers.append(f"v540_smoke_signoff_gate_phase2_opened:{record.gate_id}")

    blockers.extend(report.blocking_flags)

    return blockers