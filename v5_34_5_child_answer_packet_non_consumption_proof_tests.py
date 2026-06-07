from __future__ import annotations

from objective_agent_provider_answer_packet_non_consumption_proof import (
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_NON_CONSUMPTION_PROOF_STATUS_PASSED,
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_NON_CONSUMPTION_PROOF_VERSION,
    run_provider_child_answer_packet_non_consumption_proof,
    validate_provider_child_answer_packet_non_consumption_proof_report,
)


def test_v5_34_5_packet_non_consumption_proof_passes():
    report = run_provider_child_answer_packet_non_consumption_proof()
    validation = validate_provider_child_answer_packet_non_consumption_proof_report(
        report
    )

    assert report.version == (
        OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_NON_CONSUMPTION_PROOF_VERSION
    )
    assert report.passed is True
    assert report.status == (
        OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_NON_CONSUMPTION_PROOF_STATUS_PASSED
    )
    assert validation.is_valid is True
    assert validation.blocking_flags == []


def test_v5_34_5_packet_non_consumption_proof_builds_full_chain():
    report = run_provider_child_answer_packet_non_consumption_proof()

    assert report.artifact_built is True
    assert report.contract_built is True
    assert report.binding_valid is True
    assert report.handler_succeeded is True
    assert report.holder_has_child_answer_packet is True
    assert report.packet_shape_valid is True


def test_v5_34_5_packet_non_consumption_proof_stores_built_packet():
    report = run_provider_child_answer_packet_non_consumption_proof()

    assert report.packet_id.startswith("provider_child_answer_packet_")
    assert report.packet_status == "downhill_answer_packet_built"
    assert report.packet_question_id == "question_005"
    assert report.packet_question_text == "What should the child answer for V5.34.5?"
    assert report.packet_source_node_id == "parent_node"
    assert report.packet_target_node_id == "child_node"
    assert report.packet_answer_direction == "uphill"
    assert report.packet_source_question_direction == "downhill"


def test_v5_34_5_packet_non_consumption_proof_allows_packet_creation_only():
    report = run_provider_child_answer_packet_non_consumption_proof()

    assert report.creates_child_answer_packet is True
    assert report.stores_child_answer_packet_in_safe_holder is True

    assert report.consumes_child_answers is False
    assert report.completes_child_question_prerequisites is False
    assert report.rolls_prerequisite_readiness is False
    assert report.builds_uphill_answers is False
    assert report.consumes_uphill_answers is False
    assert report.marks_workflow_ready is False


def test_v5_34_5_packet_non_consumption_proof_preserves_protected_boundaries():
    report = run_provider_child_answer_packet_non_consumption_proof()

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


def test_v5_34_5_packet_non_consumption_points_to_trace_matrix_next():
    report = run_provider_child_answer_packet_non_consumption_proof()

    assert report.metadata["next_milestone"] == (
        "V5.34.6 packet builder trace matrix"
    )


def run_all_tests():
    tests = [
        test_v5_34_5_packet_non_consumption_proof_passes,
        test_v5_34_5_packet_non_consumption_proof_builds_full_chain,
        test_v5_34_5_packet_non_consumption_proof_stores_built_packet,
        test_v5_34_5_packet_non_consumption_proof_allows_packet_creation_only,
        test_v5_34_5_packet_non_consumption_proof_preserves_protected_boundaries,
        test_v5_34_5_packet_non_consumption_points_to_trace_matrix_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.34.5 child-answer packet non-consumption proof")


if __name__ == "__main__":
    run_all_tests()