from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_phase1_signoff_boundary_freeze import (
    OBJECTIVE_AGENT_PHASE1_SIGNOFF_BOUNDARY_FREEZE_STATUS_PASSED,
    OBJECTIVE_AGENT_PHASE1_SIGNOFF_BOUNDARY_FREEZE_VERSION,
    run_phase1_signoff_boundary_freeze,
    validate_phase1_signoff_boundary_freeze_report,
)


# ============================================================
# PROJECT CRANKSHAFT V5.39.8
# PHASE 1 ARCHITECTURE HANDOFF FREEZE
# ============================================================
#
# What this module does:
# - Packages the V5.39.7 Phase 1 signoff boundary freeze into an architecture
#   handoff record.
# - Confirms V5.39.7 passed and Phase 1 is ready for architecture review.
# - Confirms Phase 2 remains closed and must be opened only by architecture
#   decision, not by this module.
#
# Boundary:
# - Handoff/freeze report only.
# - Not a new readiness gate.
# - Not a feature pass.
# - Does not start Phase 2.
# - Does not mark parent/root complete.
# - Does not mark workflow ready by shortcut.
# - Does not add runtime behavior.
# - Does not mutate ObjectiveAgent registry/state.
# - Does not mutate workflow.
# - Does not mutate node metadata.
# - Does not mutate ObjectiveTree structure.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not run a runtime loop.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.


OBJECTIVE_AGENT_PHASE1_ARCHITECTURE_HANDOFF_FREEZE_VERSION = (
    "v5_39_8_phase1_architecture_handoff_freeze"
)

OBJECTIVE_AGENT_PHASE1_ARCHITECTURE_HANDOFF_FREEZE_KIND = (
    "objective_agent_phase1_architecture_handoff_freeze"
)

OBJECTIVE_AGENT_PHASE1_ARCHITECTURE_HANDOFF_FREEZE_STATUS_PASSED = (
    "phase1_architecture_handoff_freeze_passed"
)
OBJECTIVE_AGENT_PHASE1_ARCHITECTURE_HANDOFF_FREEZE_STATUS_BLOCKED = (
    "phase1_architecture_handoff_freeze_blocked"
)


PHASE1_HANDOFF_COMPLETED_CHAIN = [
    "V5.34 provider-derived child-answer packet boundary",
    "V5.35 provider child-answer consumption and exact prerequisite completion",
    "V5.36 provider prerequisite readiness rollup",
    "V5.37 uphill answer packet build",
    "V5.38 immediate parent uphill answer consumption record",
    "V5.39 Phase 1 readiness checkpoint and signoff",
]

PHASE1_HANDOFF_BLOCKED_NEXT_ACTIONS = [
    "do_not_start_phase2_here",
    "do_not_mark_parent_or_root_complete",
    "do_not_mark_workflow_ready_by_shortcut",
    "do_not_add_runtime_loop",
    "do_not_create_runtime_tasks",
    "do_not_mutate_runtime_topology",
    "do_not_mutate_objective_tree",
    "do_not_call_live_provider",
    "do_not_route_or_control_judgment",
    "do_not_enable_organic_growth",
]

PHASE1_HANDOFF_RECOMMENDED_ARCHITECTURE_DECISIONS = [
    "decide whether Phase 2 opens now or after another architecture pass",
    "decide the first Phase 2 visibility slice",
    "decide how parent/root completion should be represented",
    "decide how workflow-ready state should be reached without shortcutting",
    "decide how AJ/passive review should inspect Phase 1 traces later",
]


@dataclass(frozen=True)
class ObjectiveAgentPhase1ArchitectureHandoffFreezeReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    source_signoff_version: str = ""
    source_signoff_passed: bool = False
    source_signoff_status: str = ""

    phase1_signoff_ready: bool = False
    architecture_review_ready: bool = False
    phase2_decision_ready: bool = False
    phase2_behavior_remains_closed: bool = False

    completed_chain: list[str] = field(default_factory=list)
    blocked_next_actions: list[str] = field(default_factory=list)
    recommended_architecture_decisions: list[str] = field(default_factory=list)

    handoff_is_architecture_ready: bool = False
    handoff_is_phase2_safe: bool = False
    handoff_contains_completed_chain: bool = False
    handoff_contains_blocked_next_actions: bool = False
    handoff_contains_recommended_decisions: bool = False

    # V5.39.8 intended behavior.
    packages_phase1_signoff_for_architecture: bool = True
    freezes_handoff_boundary: bool = True
    not_a_new_readiness_gate: bool = True
    checkpoint_only: bool = True
    handoff_only: bool = True

    # Explicit non-actions.
    starts_phase2: bool = False
    implements_new_feature_behavior: bool = False
    marks_parent_or_root_complete: bool = False
    marks_workflow_ready: bool = False
    creates_runtime_tasks: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    runs_runtime_loop: bool = False
    recursive_execution_started: bool = False
    calls_live_provider: bool = False
    routes_or_controls_judgment: bool = False
    judgment_called: bool = False
    judgment_mutation_allowed: bool = False
    organic_growth_enabled: bool = False

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentPhase1ArchitectureHandoffFreezeValidation:
    version: str
    is_valid: bool

    report_id: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _handoff_has_forbidden_behavior(
    report: ObjectiveAgentPhase1ArchitectureHandoffFreezeReport,
) -> bool:
    return any(
        [
            report.starts_phase2,
            report.implements_new_feature_behavior,
            report.marks_parent_or_root_complete,
            report.marks_workflow_ready,
            report.creates_runtime_tasks,
            report.mutates_runtime_topology,
            report.mutates_objective_tree_structure,
            report.runs_runtime_loop,
            report.recursive_execution_started,
            report.calls_live_provider,
            report.routes_or_controls_judgment,
            report.judgment_called,
            report.judgment_mutation_allowed,
            report.organic_growth_enabled,
        ]
    )


def run_phase1_architecture_handoff_freeze(
    *,
    report_id: str = "v5_39_8_phase1_architecture_handoff_freeze",
) -> ObjectiveAgentPhase1ArchitectureHandoffFreezeReport:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    source_signoff = run_phase1_signoff_boundary_freeze()
    source_validation = validate_phase1_signoff_boundary_freeze_report(
        source_signoff
    )

    warning_flags.extend(
        f"source_signoff:{flag}"
        for flag in source_validation.warning_flags
    )
    blocking_flags.extend(
        f"source_signoff:{flag}"
        for flag in source_validation.blocking_flags
    )

    if source_signoff.version != OBJECTIVE_AGENT_PHASE1_SIGNOFF_BOUNDARY_FREEZE_VERSION:
        blocking_flags.append("architecture_handoff_requires_v5_39_7_source")

    if source_signoff.status != OBJECTIVE_AGENT_PHASE1_SIGNOFF_BOUNDARY_FREEZE_STATUS_PASSED:
        blocking_flags.append("architecture_handoff_requires_passed_v5_39_7_source")

    if not source_signoff.passed:
        blocking_flags.append("architecture_handoff_source_signoff_not_passed")

    completed_chain = list(PHASE1_HANDOFF_COMPLETED_CHAIN)
    blocked_next_actions = list(PHASE1_HANDOFF_BLOCKED_NEXT_ACTIONS)
    recommended_decisions = list(PHASE1_HANDOFF_RECOMMENDED_ARCHITECTURE_DECISIONS)

    phase1_signoff_ready = bool(source_signoff.phase1_backbone_signoff_ready)
    architecture_review_ready = bool(source_signoff.architecture_review_ready)
    phase2_decision_ready = bool(source_signoff.phase2_decision_ready)
    phase2_behavior_remains_closed = bool(source_signoff.phase2_behavior_remains_closed)

    handoff_contains_completed_chain = len(completed_chain) == 6
    handoff_contains_blocked_next_actions = len(blocked_next_actions) == 10
    handoff_contains_recommended_decisions = len(recommended_decisions) >= 3

    handoff_is_architecture_ready = bool(
        source_signoff.passed
        and phase1_signoff_ready
        and architecture_review_ready
        and handoff_contains_completed_chain
        and handoff_contains_blocked_next_actions
        and handoff_contains_recommended_decisions
    )

    handoff_is_phase2_safe = bool(
        phase2_decision_ready
        and phase2_behavior_remains_closed
    )

    passed = bool(
        not blocking_flags
        and handoff_is_architecture_ready
        and handoff_is_phase2_safe
    )

    report = ObjectiveAgentPhase1ArchitectureHandoffFreezeReport(
        version=OBJECTIVE_AGENT_PHASE1_ARCHITECTURE_HANDOFF_FREEZE_VERSION,
        passed=passed,
        report_id=_clean_text(report_id) or "phase1_architecture_handoff_freeze",
        report_kind=OBJECTIVE_AGENT_PHASE1_ARCHITECTURE_HANDOFF_FREEZE_KIND,
        status=(
            OBJECTIVE_AGENT_PHASE1_ARCHITECTURE_HANDOFF_FREEZE_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_PHASE1_ARCHITECTURE_HANDOFF_FREEZE_STATUS_BLOCKED
        ),
        source_signoff_version=source_signoff.version,
        source_signoff_passed=source_signoff.passed,
        source_signoff_status=source_signoff.status,
        phase1_signoff_ready=phase1_signoff_ready,
        architecture_review_ready=architecture_review_ready,
        phase2_decision_ready=phase2_decision_ready,
        phase2_behavior_remains_closed=phase2_behavior_remains_closed,
        completed_chain=completed_chain,
        blocked_next_actions=blocked_next_actions,
        recommended_architecture_decisions=recommended_decisions,
        handoff_is_architecture_ready=handoff_is_architecture_ready,
        handoff_is_phase2_safe=handoff_is_phase2_safe,
        handoff_contains_completed_chain=handoff_contains_completed_chain,
        handoff_contains_blocked_next_actions=handoff_contains_blocked_next_actions,
        handoff_contains_recommended_decisions=handoff_contains_recommended_decisions,
        packages_phase1_signoff_for_architecture=True,
        freezes_handoff_boundary=True,
        not_a_new_readiness_gate=True,
        checkpoint_only=True,
        handoff_only=True,
        starts_phase2=False,
        implements_new_feature_behavior=False,
        marks_parent_or_root_complete=False,
        marks_workflow_ready=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        runs_runtime_loop=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        routes_or_controls_judgment=False,
        judgment_called=False,
        judgment_mutation_allowed=False,
        organic_growth_enabled=False,
        message=(
            "V5.39.8 passed: Phase 1 architecture handoff is frozen and "
            "ready for architecture review before any Phase 2 work."
            if passed
            else "V5.39.8 blocked: Phase 1 architecture handoff is not clean."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "source_gate": "V5.39.7",
            "handoff_target": "architecture_thread",
            "phase1_complete": phase1_signoff_ready,
            "architecture_review_ready": architecture_review_ready,
            "phase2_decision_ready": phase2_decision_ready,
            "phase2_opened": False,
            "recommended_next_step": "prepare_architecture_thread_handoff",
        },
    )

    if _handoff_has_forbidden_behavior(report):
        return ObjectiveAgentPhase1ArchitectureHandoffFreezeReport(
            **{
                **report.to_dict(),
                "passed": False,
                "status": (
                    OBJECTIVE_AGENT_PHASE1_ARCHITECTURE_HANDOFF_FREEZE_STATUS_BLOCKED
                ),
                "blocking_flags": [
                    *report.blocking_flags,
                    "architecture_handoff_forbidden_behavior_detected",
                ],
                "message": (
                    "V5.39.8 blocked: forbidden behavior detected in handoff."
                ),
            }
        )

    return report


def validate_phase1_architecture_handoff_freeze_report(
    report: Optional[ObjectiveAgentPhase1ArchitectureHandoffFreezeReport],
) -> ObjectiveAgentPhase1ArchitectureHandoffFreezeValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if report is None:
        return ObjectiveAgentPhase1ArchitectureHandoffFreezeValidation(
            version=OBJECTIVE_AGENT_PHASE1_ARCHITECTURE_HANDOFF_FREEZE_VERSION,
            is_valid=False,
            blocking_flags=["missing_phase1_architecture_handoff_freeze_report"],
        )

    if report.version != OBJECTIVE_AGENT_PHASE1_ARCHITECTURE_HANDOFF_FREEZE_VERSION:
        blocking_flags.append("invalid_phase1_architecture_handoff_freeze_version")

    if not _clean_text(report.report_id):
        blocking_flags.append("missing_phase1_architecture_handoff_freeze_report_id")

    if report.report_kind != OBJECTIVE_AGENT_PHASE1_ARCHITECTURE_HANDOFF_FREEZE_KIND:
        blocking_flags.append("invalid_phase1_architecture_handoff_freeze_kind")

    if report.passed:
        if report.status != OBJECTIVE_AGENT_PHASE1_ARCHITECTURE_HANDOFF_FREEZE_STATUS_PASSED:
            blocking_flags.append(
                "passed_architecture_handoff_freeze_must_have_passed_status"
            )

        if not report.source_signoff_passed:
            blocking_flags.append("architecture_handoff_requires_passed_signoff")

        if not report.phase1_signoff_ready:
            blocking_flags.append("architecture_handoff_requires_phase1_ready")

        if not report.architecture_review_ready:
            blocking_flags.append("architecture_handoff_requires_architecture_review")

        if not report.phase2_decision_ready:
            blocking_flags.append("architecture_handoff_requires_phase2_decision_ready")

        if not report.phase2_behavior_remains_closed:
            blocking_flags.append("architecture_handoff_requires_phase2_closed")

        if not report.handoff_is_architecture_ready:
            blocking_flags.append("architecture_handoff_requires_handoff_ready")

        if not report.handoff_is_phase2_safe:
            blocking_flags.append("architecture_handoff_requires_phase2_safe")

        if not report.handoff_contains_completed_chain:
            blocking_flags.append("architecture_handoff_requires_completed_chain")

        if not report.handoff_contains_blocked_next_actions:
            blocking_flags.append("architecture_handoff_requires_blocked_next_actions")

        if not report.handoff_contains_recommended_decisions:
            blocking_flags.append("architecture_handoff_requires_recommended_decisions")

    if not report.passed:
        if report.status != OBJECTIVE_AGENT_PHASE1_ARCHITECTURE_HANDOFF_FREEZE_STATUS_BLOCKED:
            blocking_flags.append(
                "blocked_architecture_handoff_freeze_must_have_blocked_status"
            )

    required_true_flags = {
        "packages_phase1_signoff_for_architecture": (
            report.packages_phase1_signoff_for_architecture
        ),
        "freezes_handoff_boundary": report.freezes_handoff_boundary,
        "not_a_new_readiness_gate": report.not_a_new_readiness_gate,
        "checkpoint_only": report.checkpoint_only,
        "handoff_only": report.handoff_only,
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(f"architecture_handoff_requires_{flag_name}")

    forbidden_true_flags = {
        "starts_phase2": report.starts_phase2,
        "implements_new_feature_behavior": report.implements_new_feature_behavior,
        "marks_parent_or_root_complete": report.marks_parent_or_root_complete,
        "marks_workflow_ready": report.marks_workflow_ready,
        "creates_runtime_tasks": report.creates_runtime_tasks,
        "mutates_runtime_topology": report.mutates_runtime_topology,
        "mutates_objective_tree_structure": report.mutates_objective_tree_structure,
        "runs_runtime_loop": report.runs_runtime_loop,
        "recursive_execution_started": report.recursive_execution_started,
        "calls_live_provider": report.calls_live_provider,
        "routes_or_controls_judgment": report.routes_or_controls_judgment,
        "judgment_called": report.judgment_called,
        "judgment_mutation_allowed": report.judgment_mutation_allowed,
        "organic_growth_enabled": report.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blocking_flags.append(f"architecture_handoff_may_not_{flag_name}")

    blocking_flags.extend(report.blocking_flags)
    warning_flags.extend(report.warning_flags)

    return ObjectiveAgentPhase1ArchitectureHandoffFreezeValidation(
        version=OBJECTIVE_AGENT_PHASE1_ARCHITECTURE_HANDOFF_FREEZE_VERSION,
        is_valid=not blocking_flags,
        report_id=report.report_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )