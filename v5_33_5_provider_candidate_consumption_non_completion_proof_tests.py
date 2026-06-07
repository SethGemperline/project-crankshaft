from __future__ import annotations

from objective_agent_provider_candidate_consumption_non_completion_proof import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_NON_COMPLETION_PROOF_STATUS_PASSED,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_NON_COMPLETION_PROOF_VERSION,
    run_provider_candidate_consumption_non_completion_proof,
    validate_provider_candidate_consumption_non_completion_proof_report,
)


def test_v5_33_5_non_completion_proof_passes():
    report = run_provider_candidate_consumption_non_completion_proof()
    validation = validate_provider_candidate_consumption_non_completion_proof_report(
        report
    )

    assert report.version == (
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_NON_COMPLETION_PROOF_VERSION
    )
    assert report.passed is True
    assert report.status == (
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_NON_COMPLETION_PROOF_STATUS_PASSED
    )
    assert validation.is_valid is True
    assert validation.blocking_flags == []


def test_v5_33_5_non_completion_proof_executes_one_handler_step():
    report = run_provider_candidate_consumption_non_completion_proof()

    assert report.registry_adapter_ready is True
    assert report.registry_valid is True
    assert report.handler_map_contains_step is True
    assert report.plan_valid is True
    assert report.execution_valid is True
    assert report.executed_exactly_one_step is True


def test_v5_33_5_non_completion_proof_stores_valid_answer_shaped_artifact():
    report = run_provider_candidate_consumption_non_completion_proof()

    assert report.holder_has_answer_shaped_artifact is True
    assert report.artifact_valid is True
    assert report.artifact_status == "answer_shaped_artifact_normalized"
    assert report.artifact_id.startswith("answer_shaped_artifact_")
    assert report.artifact_source_visible_material_id == (
        "v5_33_5_visible_provider_candidate"
    )
    assert report.creates_answer_shaped_artifact is True
    assert report.stores_artifact_in_safe_holder is True


def test_v5_33_5_non_completion_proof_does_not_packetize_or_consume():
    report = run_provider_candidate_consumption_non_completion_proof()

    assert report.creates_child_answer_packet is False
    assert report.consumes_child_answers is False
    assert report.completes_child_question_prerequisites is False
    assert report.rolls_prerequisite_readiness is False
    assert report.builds_uphill_answers is False
    assert report.consumes_uphill_answers is False
    assert report.marks_workflow_ready is False


def test_v5_33_5_non_completion_proof_preserves_protected_boundaries():
    report = run_provider_candidate_consumption_non_completion_proof()

    assert report.accepts_provider_output_as_trusted_state is False
    assert report.mutates_trusted_state is False
    assert report.mutates_agent_registry is False
    assert report.mutates_workflow is False
    assert report.mutates_node_metadata is False
    assert report.creates_runtime_tasks is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False
    assert report.recursive_execution_started is False
    assert report.calls_live_provider is False
    assert report.routes_or_controls_judgment is False
    assert report.organic_growth_enabled is False


def run_all_tests():
    tests = [
        test_v5_33_5_non_completion_proof_passes,
        test_v5_33_5_non_completion_proof_executes_one_handler_step,
        test_v5_33_5_non_completion_proof_stores_valid_answer_shaped_artifact,
        test_v5_33_5_non_completion_proof_does_not_packetize_or_consume,
        test_v5_33_5_non_completion_proof_preserves_protected_boundaries,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.33.5 provider candidate consumption non-completion proof")


if __name__ == "__main__":
    run_all_tests()