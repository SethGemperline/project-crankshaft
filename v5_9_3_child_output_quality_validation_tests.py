from __future__ import annotations

import copy
import inspect
import json
from types import SimpleNamespace

from objective_tree_demo_templates import build_default_novel_objective_tree

from upward_synthesis import (
    CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
    CHILD_OUTPUT_QUALITY_METADATA_KEY,
    CHILD_OUTPUT_QUALITY_VALIDATION_VERSION,
    ChildOutputQualityValidationResult,
    accept_child_output_source_for_upward_synthesis,
    build_child_output_prompt_context,
    build_child_output_source_from_generated_content,
    child_output_source_with_quality_validation_metadata,
    format_child_output_quality_validation_result,
    validate_child_output_quality,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.9.3
# CHILD OUTPUT QUALITY VALIDATION / REPAIR TESTS
# ============================================================
#
# Purpose:
# - Surface child-output quality problems before operator acceptance.
# - Detect missing generated content, missing parent-ready summary, missing
#   key decisions/assumptions, weak parent-use grounding, and generic drift.
# - Keep validation lightweight and operator-facing.
#
# Boundary:
# - Quality validation only.
# - No regeneration.
# - No review-item resolution.
# - No root synthesis.
# - No ObjectiveTree shape mutation.
# - No ParentOrchestrationUnit creation.
# - No ChildWorkAssignment creation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.
# - No artifact attachment.
# - No Judgment routing.
# - No global memory flooding.


class FakeStatusVar:
    def __init__(self):
        self.value = ""

    def set(self, value):
        self.value = value


def find_node_by_label(tree, label: str):
    matches = [
        node
        for node in tree.nodes_by_id.values()
        if node.label == label
    ]

    assert matches, f"Missing node label: {label}"
    return matches[0]


def make_shell_stub(*, tree, selected_objective_node_id, provider=None):
    shell = SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        objective_tree_selection_message="V5.9.3 child output quality fixture.",
        child_output_generation_provider=provider,
        ai_decomposition_response_provider=None,
        latest_child_output_source=None,
        latest_child_output_generation_message=(
            "No child output has been generated yet."
        ),
        latest_child_output_generation_raw_text="",
        latest_child_output_prompt_context=None,
        latest_child_output_quality_validation_result=None,
        latest_child_output_quality_validation_message=(
            "No child output quality validation has been performed yet."
        ),
        latest_child_output_review_message=(
            "No child output has been reviewed yet."
        ),
        child_output_review_window=None,
        child_output_review_text=None,
        drawer_lines=[],
        status_var=FakeStatusVar(),
        objective_tree_selected_detail_text=None,
        objective_tree_workflow_state_text=None,
    )

    def _append_drawer_line(message):
        shell.drawer_lines.append(message)

    shell._append_drawer_line = _append_drawer_line

    return shell


def build_context_for_protagonist(tree):
    protagonist = find_node_by_label(tree, "Protagonist")
    character_system = find_node_by_label(tree, "Character System")

    return build_child_output_prompt_context(
        tree=tree,
        child_node=protagonist,
        parent_node=character_system,
    )


def build_quality_good_source(tree):
    context = build_context_for_protagonist(tree)

    return build_child_output_source_from_generated_content(
        child_objective_node_id=context.child_objective_node_id,
        parent_objective_node_id=context.parent_objective_node_id,
        child_label=context.child_label,
        child_structural_role=context.child_structural_role,
        objective_answered=(
            "Generate the Protagonist child objective for the Character System workstream."
        ),
        generated_content=(
            "Protagonist Mara is designed for the Character System branch. "
            "Her external goal is to recover her missing brother, her internal pressure "
            "is loyalty versus verification, and her arc supports the parent workstream "
            "by giving the character system a clear judgment-centered emotional spine."
        ),
        parent_ready_summary=(
            "For Character System synthesis, Protagonist Mara contributes an external goal, "
            "an internal loyalty-versus-verification pressure, and a judgment-centered arc."
        ),
        key_decisions=[
            "Mara's external goal is recovering her missing brother.",
            "Her internal pressure is loyalty versus verification.",
        ],
        assumptions=[
            "The Character System workstream needs a protagonist who can carry the judgment theme.",
        ],
        open_questions=[
            "What exact event first forces Mara to question loyalty without verification?",
        ],
        conflicts_or_risks=[
            "Risk: the loyalty theme could become repetitive without scene-specific pressure.",
        ],
        reusable_context=[
            "Use Mara's loyalty-versus-verification pressure when integrating antagonist pressure.",
        ],
        provider_name="fake_child_output_provider",
        provider_run_ref="provider_run_quality_good_v5_9_3",
        generation_prompt_ref="prompt_quality_good_v5_9_3",
    )


def fake_quality_good_provider(prompt: str, schema: dict) -> str:
    assert "PROJECT CRANKSHAFT V5.9.1 / V5.9.2" in prompt
    assert "CHILD OUTPUT PROMPT CONTEXT" in prompt
    assert "Protagonist" in prompt
    assert "Character System" in prompt

    return json.dumps(
        {
            "objective_answered": (
                "Generate the Protagonist child objective for the Character System workstream."
            ),
            "generated_content": (
                "Protagonist Mara is designed for the Character System branch. "
                "Her external goal is to recover her missing brother, while her internal "
                "pressure is loyalty versus verification. This gives the parent workstream "
                "a concrete emotional spine and a judgment-centered character arc."
            ),
            "parent_ready_summary": (
                "For Character System synthesis, Protagonist Mara contributes a goal, "
                "a loyalty-versus-verification pressure, and a parent-ready judgment arc."
            ),
            "key_decisions": [
                "Mara wants to recover her missing brother.",
                "Her arc tests loyalty through verification.",
            ],
            "assumptions": [
                "Character System needs a protagonist who can carry the judgment theme.",
            ],
            "open_questions": [
                "What first makes Mara doubt family instructions?",
            ],
            "conflicts_or_risks": [
                "Risk: loyalty pressure may become repetitive without specific scene tests.",
            ],
            "reusable_context": [
                "Use loyalty-versus-verification as the protagonist thread for parent synthesis.",
            ],
            "provider_run_ref": "fake_provider_run_quality_good_v5_9_3",
            "generation_prompt_ref": "fake_prompt_quality_good_v5_9_3",
        }
    )


def test_child_output_quality_validation_version_exists() -> None:
    assert (
        CHILD_OUTPUT_QUALITY_VALIDATION_VERSION
        == "v5_9_3_child_output_quality_validation_repair"
    )

    print("PASS: child_output_quality_validation_version_exists")
    print()


def test_quality_validation_accepts_parent_grounded_child_output() -> None:
    tree = build_default_novel_objective_tree()
    context = build_context_for_protagonist(tree)
    source = build_quality_good_source(tree)

    result = validate_child_output_quality(
        source,
        prompt_context=context,
    )

    assert isinstance(result, ChildOutputQualityValidationResult)
    assert result.is_valid
    assert result.acceptable_for_operator_review
    assert not result.blocking_flags
    assert result.child_label == "Protagonist"
    assert result.parent_label == "Character System"

    text = format_child_output_quality_validation_result(result)

    assert "CHILD OUTPUT QUALITY VALIDATION" in text
    assert "Version: v5_9_3_child_output_quality_validation_repair" in text
    assert "Acceptable For Operator Review: True" in text
    assert "Blocking: none" in text

    print("PASS: quality_validation_accepts_parent_grounded_child_output")
    print()


def test_quality_validation_blocks_missing_core_output_fields() -> None:
    tree = build_default_novel_objective_tree()
    context = build_context_for_protagonist(tree)

    bad_source = build_child_output_source_from_generated_content(
        child_objective_node_id=context.child_objective_node_id,
        parent_objective_node_id=context.parent_objective_node_id,
        child_label=context.child_label,
        child_structural_role=context.child_structural_role,
        objective_answered="Generate the Protagonist child objective.",
        generated_content="",
        parent_ready_summary="",
        key_decisions=[],
        assumptions=[],
        provider_name="fake_child_output_provider",
    )

    result = validate_child_output_quality(
        bad_source,
        prompt_context=context,
    )

    assert not result.is_valid
    assert not result.acceptable_for_operator_review
    assert "missing_generated_content" in result.blocking_flags
    assert "missing_parent_ready_summary" in result.blocking_flags
    assert any("Generate concrete child output" in repair for repair in result.suggested_repairs)

    print("PASS: quality_validation_blocks_missing_core_output_fields")
    print()


def test_quality_validation_warns_for_weak_parent_use_material() -> None:
    tree = build_default_novel_objective_tree()
    context = build_context_for_protagonist(tree)

    weak_source = build_child_output_source_from_generated_content(
        child_objective_node_id=context.child_objective_node_id,
        parent_objective_node_id=context.parent_objective_node_id,
        child_label=context.child_label,
        child_structural_role=context.child_structural_role,
        objective_answered="Protagonist sketch.",
        generated_content=(
            "A hero does things in a story and has a problem. This selected node "
            "needs generic output and placeholder material for later."
        ),
        parent_ready_summary="Hero summary.",
        key_decisions=[],
        assumptions=[],
        reusable_context=[],
        provider_name="fake_child_output_provider",
    )

    result = validate_child_output_quality(
        weak_source,
        prompt_context=context,
    )

    assert result.is_valid
    assert result.acceptable_for_operator_review
    assert "missing_key_decisions" in result.warning_flags
    assert "missing_assumptions" in result.warning_flags
    assert "missing_reusable_context" in result.warning_flags
    assert "output_may_not_reference_parent_workstream" in result.warning_flags
    assert "output_may_contain_generic_or_scaffold_language" in result.warning_flags

    print("PASS: quality_validation_warns_for_weak_parent_use_material")
    print()


def test_quality_validation_metadata_is_attached_to_child_output_source() -> None:
    tree = build_default_novel_objective_tree()
    context = build_context_for_protagonist(tree)
    source = build_quality_good_source(tree)

    result = validate_child_output_quality(
        source,
        prompt_context=context,
    )
    updated = child_output_source_with_quality_validation_metadata(
        source,
        result,
    )

    assert CHILD_OUTPUT_QUALITY_METADATA_KEY in updated.metadata
    assert updated.metadata[CHILD_OUTPUT_QUALITY_METADATA_KEY]["source_id"] == (
        source.source_id
    )
    assert updated.metadata[CHILD_OUTPUT_QUALITY_METADATA_KEY][
        "acceptable_for_operator_review"
    ] is True

    print("PASS: quality_validation_metadata_is_attached_to_child_output_source")
    print()


def test_generation_path_records_quality_validation_without_tree_mutation() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")
    tree_before = copy.deepcopy(tree.to_dict())

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
        provider=fake_quality_good_provider,
    )

    result = CrankshaftUIShell._main_workflow_generate_child_output_for_selected_node(
        shell
    )

    assert result is True
    assert shell.latest_child_output_source is not None
    assert shell.latest_child_output_quality_validation_result is not None
    assert shell.latest_child_output_quality_validation_result.acceptable_for_operator_review
    assert "quality_acceptable=True" in shell.latest_child_output_generation_message

    assert CHILD_OUTPUT_QUALITY_METADATA_KEY in shell.latest_child_output_source.metadata

    status_text = CrankshaftUIShell._format_latest_child_output_generation_status(
        shell
    )

    assert "CHILD OUTPUT QUALITY VALIDATION STATUS" in status_text
    assert "Acceptable For Operator Review: True" in status_text

    assert tree.to_dict() == tree_before

    print("PASS: generation_path_records_quality_validation_without_tree_mutation")
    print()


def test_acceptance_blocks_quality_blocking_output() -> None:
    tree = build_default_novel_objective_tree()
    context = build_context_for_protagonist(tree)
    protagonist = find_node_by_label(tree, "Protagonist")

    bad_source = build_child_output_source_from_generated_content(
        child_objective_node_id=context.child_objective_node_id,
        parent_objective_node_id=context.parent_objective_node_id,
        child_label=context.child_label,
        child_structural_role=context.child_structural_role,
        objective_answered="Generate Protagonist.",
        generated_content="",
        parent_ready_summary="",
        provider_name="fake_child_output_provider",
    )

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
    )
    shell.latest_child_output_source = bad_source
    shell.latest_child_output_prompt_context = context

    result = CrankshaftUIShell._main_workflow_accept_child_output_for_upward_synthesis(
        shell
    )

    assert result is False
    assert shell.latest_child_output_source.acceptance_status != (
        CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED
    )
    assert "quality validation has blocking issues" in (
        shell.latest_child_output_review_message
    )

    print("PASS: acceptance_blocks_quality_blocking_output")
    print()


def test_review_window_content_surfaces_quality_validation() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
        provider=fake_quality_good_provider,
    )

    CrankshaftUIShell._main_workflow_generate_child_output_for_selected_node(shell)

    review_text = CrankshaftUIShell._format_child_output_review_window_content(shell)

    assert "PROJECT CRANKSHAFT — CHILD OUTPUT REVIEW" in review_text
    assert "CHILD OUTPUT QUALITY VALIDATION STATUS" in review_text
    assert "Acceptable For Operator Review: True" in review_text
    assert "Suggested Repairs:" in review_text

    print("PASS: review_window_content_surfaces_quality_validation")
    print()


def test_v5_9_3_preserves_quality_validation_only_boundary() -> None:
    methods = [
        validate_child_output_quality,
        child_output_source_with_quality_validation_metadata,
        format_child_output_quality_validation_result,
        CrankshaftUIShell._format_latest_child_output_quality_validation_status,
        CrankshaftUIShell._format_latest_child_output_generation_status,
        CrankshaftUIShell.accept_latest_child_output_for_upward_synthesis,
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
        ".add_child_node(",
        ".add_root_node(",
        "run_full_cycle(",
        "run_active_scoped_runtime_task(",
        "assign_triad_to_objective_node(",
        "attach_parent_synthesis_artifact_to_objective_node(",
        "capture_parent_synthesis_review_items_on_attached_artifact(",
        "build_parent_synthesis_artifact_from_packet(",
        "write_child_output_source_to_upward_source_metadata(",
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in combined, forbidden

    print("PASS: v5_9_3_preserves_quality_validation_only_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.9.3 CHILD OUTPUT QUALITY VALIDATION / REPAIR TESTS")
    print("=" * 80)
    print()

    test_child_output_quality_validation_version_exists()
    test_quality_validation_accepts_parent_grounded_child_output()
    test_quality_validation_blocks_missing_core_output_fields()
    test_quality_validation_warns_for_weak_parent_use_material()
    test_quality_validation_metadata_is_attached_to_child_output_source()
    test_generation_path_records_quality_validation_without_tree_mutation()
    test_acceptance_blocks_quality_blocking_output()
    test_review_window_content_surfaces_quality_validation()
    test_v5_9_3_preserves_quality_validation_only_boundary()

    print("=" * 80)
    print("ALL V5.9.3 CHILD OUTPUT QUALITY VALIDATION / REPAIR TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()