from __future__ import annotations

import inspect

from upward_synthesis import (
    CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
    CHILD_OUTPUT_ACCEPTANCE_STATUS_GENERATED,
    CHILD_OUTPUT_ACCEPTANCE_STATUS_REJECTED,
    CHILD_OUTPUT_SOURCE_CONTRACT_VERSION,
    UPWARD_COMPLETENESS_PARENT_READY,
    UPWARD_COMPLETENESS_PARTIAL,
    ChildOutputSource,
    build_child_output_source_from_generated_content,
    child_output_source_is_synthesis_ready,
    child_output_source_to_v5_7_upward_source_metadata,
    format_child_output_source_summary,
    validate_child_output_source,
)


# ============================================================
# PROJECT CRANKSHAFT V5.8.1
# ACCEPTED CHILD OUTPUT SOURCE CONTRACT TESTS
# ============================================================
#
# Purpose:
# - Define the storage/metadata contract for generated child output.
# - Distinguish generated, accepted, and rejected child output.
# - Prove accepted child output can become a V5.7-compatible upward source.
#
# Boundary:
# - Contract/helper only.
# - No UI.
# - No AI call.
# - No ObjectiveTree mutation.
# - No ParentOrchestrationUnit creation.
# - No ChildWorkAssignment creation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.
# - No artifact attachment.
# - No synthesis execution.
# - No Judgment routing.
# - No global memory flooding.


def build_generated_protagonist_child_output() -> ChildOutputSource:
    return build_child_output_source_from_generated_content(
        source_id="child_output_source_protagonist_v5_8_1_generated",
        child_objective_node_id="node_protagonist",
        parent_objective_node_id="node_character_system",
        child_label="Protagonist",
        child_structural_role="child_objective",
        objective_answered=(
            "Generate a protagonist component for the Character System workstream."
        ),
        generated_content=(
            "Mara is a courier whose brother vanished after entering the city archive. "
            "She believes loyalty means never questioning family instructions, but the "
            "story pressures her to learn that loyalty without verification can become "
            "obedience to someone else's fear."
        ),
        parent_ready_summary=(
            "Mara gives the Character System a loyalty-versus-judgment arc: she wants "
            "to recover her brother while learning when loyalty requires verification."
        ),
        key_decisions=[
            "External goal: recover missing brother from the city archive.",
            "Internal pressure: loyalty versus independent judgment.",
            "Arc seed: verification transforms loyalty from obedience into agency.",
        ],
        assumptions=[
            "The missing brother remains emotionally central.",
            "The city archive is a major story location.",
        ],
        open_questions=[
            "Does Mara know why her brother entered the archive?",
        ],
        conflicts_or_risks=[
            "Risk: loyalty theme may become repetitive without distinct scene pressure.",
        ],
        reusable_context=[
            "Use Mara's loyalty pressure in antagonist encounters.",
        ],
        provider_name="fake_child_output_provider",
        provider_run_ref="provider_run_protagonist_v5_8_1",
        generation_prompt_ref="prompt_protagonist_v5_8_1",
        acceptance_status=CHILD_OUTPUT_ACCEPTANCE_STATUS_GENERATED,
        metadata={
            "fixture_kind": "real_child_output_contract_fixture",
            "demo_branch": "Character System",
        },
    )


def build_accepted_protagonist_child_output() -> ChildOutputSource:
    return build_child_output_source_from_generated_content(
        source_id="child_output_source_protagonist_v5_8_1_accepted",
        child_objective_node_id="node_protagonist",
        parent_objective_node_id="node_character_system",
        child_label="Protagonist",
        child_structural_role="child_objective",
        objective_answered=(
            "Generate a protagonist component for the Character System workstream."
        ),
        generated_content=(
            "Mara is a courier whose brother vanished after entering the city archive. "
            "She believes loyalty means never questioning family instructions, but the "
            "story pressures her to learn that loyalty without verification can become "
            "obedience to someone else's fear."
        ),
        parent_ready_summary=(
            "Mara gives the Character System a loyalty-versus-judgment arc: she wants "
            "to recover her brother while learning when loyalty requires verification."
        ),
        key_decisions=[
            "External goal: recover missing brother from the city archive.",
            "Internal pressure: loyalty versus independent judgment.",
            "Arc seed: verification transforms loyalty from obedience into agency.",
        ],
        assumptions=[
            "The missing brother remains emotionally central.",
            "The city archive is a major story location.",
        ],
        open_questions=[
            "Does Mara know why her brother entered the archive?",
        ],
        conflicts_or_risks=[
            "Risk: loyalty theme may become repetitive without distinct scene pressure.",
        ],
        reusable_context=[
            "Use Mara's loyalty pressure in antagonist encounters.",
        ],
        provider_name="fake_child_output_provider",
        provider_run_ref="provider_run_protagonist_v5_8_1",
        generation_prompt_ref="prompt_protagonist_v5_8_1",
        acceptance_status=CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
        operator_acceptance_ref="operator_acceptance_protagonist_v5_8_1",
        accepted_at="2026-05-16T02:58:00+00:00",
        metadata={
            "fixture_kind": "accepted_child_output_contract_fixture",
            "demo_branch": "Character System",
        },
    )


def test_child_output_source_contract_version_exists() -> None:
    assert (
        CHILD_OUTPUT_SOURCE_CONTRACT_VERSION
        == "v5_8_1_accepted_child_output_source_contract"
    )

    print("PASS: child_output_source_contract_version_exists")
    print()


def test_build_generated_child_output_source_contract() -> None:
    source = build_generated_protagonist_child_output()

    assert source.source_id == "child_output_source_protagonist_v5_8_1_generated"
    assert source.child_objective_node_id == "node_protagonist"
    assert source.parent_objective_node_id == "node_character_system"
    assert source.child_label == "Protagonist"
    assert source.child_structural_role == "child_objective"
    assert "protagonist component" in source.objective_answered
    assert "Mara is a courier" in source.generated_content
    assert "loyalty-versus-judgment arc" in source.parent_ready_summary
    assert len(source.key_decisions) == 3
    assert len(source.assumptions) == 2
    assert len(source.open_questions) == 1
    assert len(source.conflicts_or_risks) == 1
    assert len(source.reusable_context) == 1
    assert source.acceptance_status == CHILD_OUTPUT_ACCEPTANCE_STATUS_GENERATED
    assert source.operator_acceptance_ref is None
    assert source.accepted_at == ""

    source_dict = source.to_dict()

    assert source_dict["child_label"] == "Protagonist"
    assert source_dict["metadata"]["fixture_kind"] == "real_child_output_contract_fixture"

    print("PASS: build_generated_child_output_source_contract")
    print()


def test_generated_unaccepted_child_output_is_valid_but_not_synthesis_ready() -> None:
    source = build_generated_protagonist_child_output()
    validation = validate_child_output_source(source)

    assert validation.is_valid
    assert not validation.blocking_flags
    assert "child_output_not_yet_accepted" in validation.warning_flags
    assert child_output_source_is_synthesis_ready(source) is False

    print("PASS: generated_unaccepted_child_output_is_valid_but_not_synthesis_ready")
    print()


def test_accepted_child_output_is_synthesis_ready() -> None:
    source = build_accepted_protagonist_child_output()
    validation = validate_child_output_source(source)

    assert validation.is_valid
    assert not validation.blocking_flags
    assert "child_output_not_yet_accepted" not in validation.warning_flags
    assert child_output_source_is_synthesis_ready(source) is True

    print("PASS: accepted_child_output_is_synthesis_ready")
    print()


def test_accepted_child_output_converts_to_v5_7_upward_source_metadata() -> None:
    source = build_accepted_protagonist_child_output()

    metadata = child_output_source_to_v5_7_upward_source_metadata(source)

    assert metadata["source_version"] == "v5_8_1_accepted_child_output_source_contract"
    assert metadata["source_kind"] == "accepted_child_output_source"
    assert metadata["child_output_source_id"] == source.source_id
    assert metadata["child_objective_node_id"] == "node_protagonist"
    assert metadata["parent_objective_node_id"] == "node_character_system"
    assert metadata["child_label"] == "Protagonist"
    assert metadata["objective_answered"] == source.objective_answered
    assert metadata["artifact_text"] == source.generated_content
    assert metadata["parent_ready_summary"] == source.parent_ready_summary
    assert metadata["key_decisions"] == source.key_decisions
    assert metadata["assumptions"] == source.assumptions
    assert metadata["open_questions"] == source.open_questions
    assert metadata["conflicts_or_risks"] == source.conflicts_or_risks
    assert metadata["reusable_context"] == source.reusable_context
    assert metadata["completeness_status"] == UPWARD_COMPLETENESS_PARENT_READY
    assert metadata["synthesis_ready"] is True
    assert metadata["acceptance_status"] == CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED
    assert metadata["operator_acceptance_ref"] == "operator_acceptance_protagonist_v5_8_1"

    print("PASS: accepted_child_output_converts_to_v5_7_upward_source_metadata")
    print()


def test_unaccepted_child_output_converts_to_partial_upward_source_metadata() -> None:
    source = build_generated_protagonist_child_output()

    metadata = child_output_source_to_v5_7_upward_source_metadata(source)

    assert metadata["source_kind"] == "unaccepted_child_output_source"
    assert metadata["completeness_status"] == UPWARD_COMPLETENESS_PARTIAL
    assert metadata["synthesis_ready"] is False
    assert metadata["acceptance_status"] == CHILD_OUTPUT_ACCEPTANCE_STATUS_GENERATED
    assert "Do not use Protagonist for final parent synthesis until accepted." in (
        metadata["suggested_parent_use"]
    )

    print("PASS: unaccepted_child_output_converts_to_partial_upward_source_metadata")
    print()


def test_rejected_child_output_is_not_synthesis_ready() -> None:
    source = build_child_output_source_from_generated_content(
        source_id="child_output_source_protagonist_v5_8_1_rejected",
        child_objective_node_id="node_protagonist",
        parent_objective_node_id="node_character_system",
        child_label="Protagonist",
        child_structural_role="child_objective",
        objective_answered="Generate protagonist component.",
        generated_content="This generated output is intentionally rejected.",
        parent_ready_summary="Rejected output should not feed parent synthesis.",
        provider_name="fake_child_output_provider",
        provider_run_ref="provider_run_rejected_v5_8_1",
        acceptance_status=CHILD_OUTPUT_ACCEPTANCE_STATUS_REJECTED,
    )

    validation = validate_child_output_source(source)

    assert validation.is_valid
    assert "child_output_rejected" in validation.warning_flags
    assert child_output_source_is_synthesis_ready(source) is False

    print("PASS: rejected_child_output_is_not_synthesis_ready")
    print()


def test_invalid_child_output_source_missing_core_fields_blocks_validation() -> None:
    missing_content = build_child_output_source_from_generated_content(
        source_id="child_output_source_missing_content_v5_8_1",
        child_objective_node_id="node_protagonist",
        parent_objective_node_id="node_character_system",
        child_label="Protagonist",
        child_structural_role="child_objective",
        objective_answered="Generate protagonist component.",
        generated_content="",
        parent_ready_summary="Missing content should block.",
        provider_name="fake_child_output_provider",
        acceptance_status=CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
        operator_acceptance_ref="operator_acceptance_missing_content",
    )

    missing_child = build_child_output_source_from_generated_content(
        source_id="child_output_source_missing_child_v5_8_1",
        child_objective_node_id="",
        parent_objective_node_id="node_character_system",
        child_label="Protagonist",
        child_structural_role="child_objective",
        objective_answered="Generate protagonist component.",
        generated_content="Generated protagonist content.",
        parent_ready_summary="Missing child id should block.",
        provider_name="fake_child_output_provider",
        acceptance_status=CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
        operator_acceptance_ref="operator_acceptance_missing_child",
    )

    missing_parent = build_child_output_source_from_generated_content(
        source_id="child_output_source_missing_parent_v5_8_1",
        child_objective_node_id="node_protagonist",
        parent_objective_node_id="",
        child_label="Protagonist",
        child_structural_role="child_objective",
        objective_answered="Generate protagonist component.",
        generated_content="Generated protagonist content.",
        parent_ready_summary="Missing parent id should block.",
        provider_name="fake_child_output_provider",
        acceptance_status=CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
        operator_acceptance_ref="operator_acceptance_missing_parent",
    )

    missing_summary = build_child_output_source_from_generated_content(
        source_id="child_output_source_missing_summary_v5_8_1",
        child_objective_node_id="node_protagonist",
        parent_objective_node_id="node_character_system",
        child_label="Protagonist",
        child_structural_role="child_objective",
        objective_answered="Generate protagonist component.",
        generated_content="Generated protagonist content.",
        parent_ready_summary="",
        provider_name="fake_child_output_provider",
        acceptance_status=CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
        operator_acceptance_ref="operator_acceptance_missing_summary",
    )

    assert "missing_generated_content" in (
        validate_child_output_source(missing_content).blocking_flags
    )
    assert "missing_child_objective_node_id" in (
        validate_child_output_source(missing_child).blocking_flags
    )
    assert "missing_parent_objective_node_id" in (
        validate_child_output_source(missing_parent).blocking_flags
    )
    assert "missing_parent_ready_summary" in (
        validate_child_output_source(missing_summary).blocking_flags
    )

    assert child_output_source_is_synthesis_ready(missing_content) is False
    assert child_output_source_is_synthesis_ready(missing_child) is False
    assert child_output_source_is_synthesis_ready(missing_parent) is False
    assert child_output_source_is_synthesis_ready(missing_summary) is False

    print("PASS: invalid_child_output_source_missing_core_fields_blocks_validation")
    print()


def test_accepted_child_output_requires_operator_acceptance_ref() -> None:
    source = build_child_output_source_from_generated_content(
        source_id="child_output_source_missing_acceptance_ref_v5_8_1",
        child_objective_node_id="node_protagonist",
        parent_objective_node_id="node_character_system",
        child_label="Protagonist",
        child_structural_role="child_objective",
        objective_answered="Generate protagonist component.",
        generated_content="Generated protagonist content.",
        parent_ready_summary="Generated protagonist content summary.",
        provider_name="fake_child_output_provider",
        provider_run_ref="provider_run_missing_acceptance_ref",
        acceptance_status=CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
        operator_acceptance_ref="",
    )

    validation = validate_child_output_source(source)

    assert not validation.is_valid
    assert "accepted_child_output_missing_operator_acceptance_ref" in (
        validation.blocking_flags
    )
    assert child_output_source_is_synthesis_ready(source) is False

    print("PASS: accepted_child_output_requires_operator_acceptance_ref")
    print()


def test_format_child_output_source_summary_is_operator_readable() -> None:
    source = build_accepted_protagonist_child_output()

    text = format_child_output_source_summary(source)

    assert "CHILD OUTPUT SOURCE" in text
    assert "Version: v5_8_1_accepted_child_output_source_contract" in text
    assert "Child: Protagonist" in text
    assert "Parent Node ID: node_character_system" in text
    assert "Acceptance Status: accepted" in text
    assert "Synthesis Ready: True" in text
    assert "Provider: fake_child_output_provider" in text
    assert "Operator Acceptance Ref: operator_acceptance_protagonist_v5_8_1" in text
    assert "Objective Answered:" in text
    assert "Parent-Ready Summary:" in text
    assert "Generated Content:" in text
    assert "Validation Valid: True" in text

    print("PASS: format_child_output_source_summary_is_operator_readable")
    print()


def test_v5_8_1_preserves_contract_only_boundary() -> None:
    methods = [
        build_child_output_source_from_generated_content,
        validate_child_output_source,
        child_output_source_is_synthesis_ready,
        child_output_source_to_v5_7_upward_source_metadata,
        format_child_output_source_summary,
    ]

    combined = "\n".join(inspect.getsource(method) for method in methods)

    forbidden_calls = [
        "request_ai_decomposition_proposal(",
        "create_parent_orchestration_unit(",
        "add_child_work_assignment(",
        "approve_decomposition_proposal_into_parent_assignments(",
        "create_runtime_task(",
        "execute_runtime_task_with_microcycle(",
        "build_runtime_topology_from_cycle(",
        "apply_objective_tree_preview_to_tree(",
        "link_parent_orchestration_to_objective_tree(",
        "run_full_cycle(",
        "run_active_scoped_runtime_task(",
        "assign_triad_to_objective_node(",
        "attach_parent_synthesis_artifact_to_objective_node(",
        "capture_parent_synthesis_review_items_on_attached_artifact(",
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in combined, forbidden

    print("PASS: v5_8_1_preserves_contract_only_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.8.1 ACCEPTED CHILD OUTPUT SOURCE CONTRACT TESTS")
    print("=" * 80)
    print()

    test_child_output_source_contract_version_exists()
    test_build_generated_child_output_source_contract()
    test_generated_unaccepted_child_output_is_valid_but_not_synthesis_ready()
    test_accepted_child_output_is_synthesis_ready()
    test_accepted_child_output_converts_to_v5_7_upward_source_metadata()
    test_unaccepted_child_output_converts_to_partial_upward_source_metadata()
    test_rejected_child_output_is_not_synthesis_ready()
    test_invalid_child_output_source_missing_core_fields_blocks_validation()
    test_accepted_child_output_requires_operator_acceptance_ref()
    test_format_child_output_source_summary_is_operator_readable()
    test_v5_8_1_preserves_contract_only_boundary()

    print("=" * 80)
    print("ALL V5.8.1 ACCEPTED CHILD OUTPUT SOURCE CONTRACT TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()