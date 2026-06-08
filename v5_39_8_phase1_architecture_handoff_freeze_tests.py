from __future__ import annotations

from objective_agent_phase1_architecture_handoff_freeze import (
    OBJECTIVE_AGENT_PHASE1_ARCHITECTURE_HANDOFF_FREEZE_STATUS_PASSED,
    OBJECTIVE_AGENT_PHASE1_ARCHITECTURE_HANDOFF_FREEZE_VERSION,
    PHASE1_HANDOFF_BLOCKED_NEXT_ACTIONS,
    PHASE1_HANDOFF_COMPLETED_CHAIN,
    PHASE1_HANDOFF_RECOMMENDED_ARCHITECTURE_DECISIONS,
    run_phase1_architecture_handoff_freeze,
    validate_phase1_architecture_handoff_freeze_report,
)


def test_v5_39_8_phase1_architecture_handoff_freeze_passes():
    report = run_phase1_architecture_handoff_freeze()
    validation = validate_phase1_architecture_handoff_freeze_report(report)

    assert report.version == (
        OBJECTIVE_AGENT_PHASE1_ARCHITECTURE_HANDOFF_FREEZE_VERSION
    )
    assert report.passed is True
    assert report.status == (
        OBJECTIVE_AGENT_PHASE1_ARCHITECTURE_HANDOFF_FREEZE_STATUS_PASSED
    )
    assert validation.is_valid is True
    assert validation.blocking_flags == []


def test_v5_39_8_handoff_uses_v5_39_7_signoff_source():
    report = run_phase1_architecture_handoff_freeze()

    assert report.source_signoff_passed is True
    assert report.source_signoff_status == "phase1_signoff_boundary_freeze_passed"


def test_v5_39_8_handoff_confirms_phase1_review_ready():
    report = run_phase1_architecture_handoff_freeze()

    assert report.phase1_signoff_ready is True
    assert report.architecture_review_ready is True
    assert report.phase2_decision_ready is True
    assert report.handoff_is_architecture_ready is True
    assert report.handoff_is_phase2_safe is True


def test_v5_39_8_handoff_contains_completed_chain():
    report = run_phase1_architecture_handoff_freeze()

    assert report.completed_chain == PHASE1_HANDOFF_COMPLETED_CHAIN
    assert report.handoff_contains_completed_chain is True

    assert "V5.34 provider-derived child-answer packet boundary" in report.completed_chain
    assert "V5.38 immediate parent uphill answer consumption record" in report.completed_chain
    assert "V5.39 Phase 1 readiness checkpoint and signoff" in report.completed_chain


def test_v5_39_8_handoff_contains_blocked_next_actions():
    report = run_phase1_architecture_handoff_freeze()

    assert report.blocked_next_actions == PHASE1_HANDOFF_BLOCKED_NEXT_ACTIONS
    assert report.handoff_contains_blocked_next_actions is True

    assert "do_not_start_phase2_here" in report.blocked_next_actions
    assert "do_not_mark_parent_or_root_complete" in report.blocked_next_actions
    assert "do_not_mark_workflow_ready_by_shortcut" in report.blocked_next_actions
    assert "do_not_call_live_provider" in report.blocked_next_actions
    assert "do_not_enable_organic_growth" in report.blocked_next_actions


def test_v5_39_8_handoff_contains_recommended_architecture_decisions():
    report = run_phase1_architecture_handoff_freeze()

    assert (
        report.recommended_architecture_decisions
        == PHASE1_HANDOFF_RECOMMENDED_ARCHITECTURE_DECISIONS
    )
    assert report.handoff_contains_recommended_decisions is True

    assert (
        "decide whether Phase 2 opens now or after another architecture pass"
        in report.recommended_architecture_decisions
    )


def test_v5_39_8_handoff_keeps_phase2_closed():
    report = run_phase1_architecture_handoff_freeze()

    assert report.phase2_behavior_remains_closed is True

    assert report.starts_phase2 is False
    assert report.implements_new_feature_behavior is False
    assert report.marks_parent_or_root_complete is False
    assert report.marks_workflow_ready is False
    assert report.creates_runtime_tasks is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False
    assert report.runs_runtime_loop is False
    assert report.recursive_execution_started is False
    assert report.calls_live_provider is False
    assert report.routes_or_controls_judgment is False
    assert report.judgment_called is False
    assert report.judgment_mutation_allowed is False
    assert report.organic_growth_enabled is False


def test_v5_39_8_handoff_is_not_a_new_gate_or_feature():
    report = run_phase1_architecture_handoff_freeze()

    assert report.packages_phase1_signoff_for_architecture is True
    assert report.freezes_handoff_boundary is True
    assert report.not_a_new_readiness_gate is True
    assert report.checkpoint_only is True
    assert report.handoff_only is True


def test_v5_39_8_handoff_points_to_architecture_thread_next():
    report = run_phase1_architecture_handoff_freeze()

    assert report.metadata["source_gate"] == "V5.39.7"
    assert report.metadata["handoff_target"] == "architecture_thread"
    assert report.metadata["phase1_complete"] is True
    assert report.metadata["architecture_review_ready"] is True
    assert report.metadata["phase2_decision_ready"] is True
    assert report.metadata["phase2_opened"] is False
    assert report.metadata["recommended_next_step"] == (
        "prepare_architecture_thread_handoff"
    )


def run_all_tests():
    tests = [
        test_v5_39_8_phase1_architecture_handoff_freeze_passes,
        test_v5_39_8_handoff_uses_v5_39_7_signoff_source,
        test_v5_39_8_handoff_confirms_phase1_review_ready,
        test_v5_39_8_handoff_contains_completed_chain,
        test_v5_39_8_handoff_contains_blocked_next_actions,
        test_v5_39_8_handoff_contains_recommended_architecture_decisions,
        test_v5_39_8_handoff_keeps_phase2_closed,
        test_v5_39_8_handoff_is_not_a_new_gate_or_feature,
        test_v5_39_8_handoff_points_to_architecture_thread_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.39.8 phase1 architecture handoff freeze")


if __name__ == "__main__":
    run_all_tests()