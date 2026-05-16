from __future__ import annotations

import copy
import inspect
import json
from types import SimpleNamespace

from objective_tree_demo_templates import build_default_novel_objective_tree

from upward_synthesis import (
    CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
    CHILD_OUTPUT_ACCEPTANCE_STATUS_GENERATED,
    CHILD_OUTPUT_ACCEPTANCE_STATUS_REJECTED,
    CHILD_OUTPUT_REVIEW_ACCEPTANCE_VERSION,
    ChildOutputSource,
    accept_child_output_source_for_upward_synthesis,
    child_output_source_is_synthesis_ready,
    reject_child_output_source_for_upward_synthesis,
    validate_child_output_source,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.8.3
# CHILD OUTPUT REVIEW / ACCEPTANCE UI TESTS
# ============================================================
#
# Purpose:
# - Prove generated child output can be reviewed.
# - Prove operator acceptance marks child output synthesis-ready.
# - Prove rejection marks child output unusable for synthesis.
#
# Boundary:
# - Review/acceptance only.
# - No upward source metadata write.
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
        objective_tree_selection_message="V5.8.3 child output review fixture.",
        child_output_generation_provider=provider,
        ai_decomposition_response_provider=None,
        latest_child_output_source=None,
        latest_child_output_generation_message=(
            "No child output has been generated yet."
        ),
        latest_child_output_generation_raw_text="",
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


def fake_child_output_provider(prompt: str, schema: dict) -> str:
    assert "PROJECT CRANKSHAFT V5.8.2" in prompt
    assert "Protagonist" in prompt
    assert "Character System" in prompt

    return json.dumps(
        {
            "objective_answered": (
                "Generate a protagonist component for the Character System workstream."
            ),
            "generated_content": (
                "Mara is a courier whose brother vanished after entering the city archive. "
                "Her role is to test whether loyalty can mature into judgment instead "
                "of collapsing into obedience."
            ),
            "parent_ready_summary": (
                "Mara gives the Character System a protagonist arc about loyalty, "
                "verification, and independent judgment."
            ),
            "key_decisions": [
                "External goal: recover missing brother.",
                "Internal pressure: loyalty versus verification.",
            ],
            "assumptions": [
                "The city archive is a major setting anchor.",
            ],
            "open_questions": [
                "Does Mara know why her brother entered the archive?",
            ],
            "conflicts_or_risks": [
                "Risk: loyalty theme may become repetitive without distinct scene pressure.",
            ],
            "reusable_context": [
                "Use Mara's loyalty pressure in antagonist scenes.",
            ],
            "provider_run_ref": "fake_provider_run_protagonist_v5_8_3",
            "generation_prompt_ref": "fake_prompt_protagonist_v5_8_3",
        }
    )


def build_generated_source() -> ChildOutputSource:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
        provider=fake_child_output_provider,
    )

    CrankshaftUIShell.generate_child_output_for_selected_objective_node(shell)

    assert shell.latest_child_output_source is not None
    return shell.latest_child_output_source


def test_review_acceptance_version_exists() -> None:
    assert (
        CHILD_OUTPUT_REVIEW_ACCEPTANCE_VERSION
        == "v5_8_3_child_output_review_acceptance_ui"
    )

    print("PASS: review_acceptance_version_exists")
    print()


def test_accept_child_output_source_helper_marks_synthesis_ready() -> None:
    source = build_generated_source()

    accepted = accept_child_output_source_for_upward_synthesis(
        source,
        operator_acceptance_ref="operator_acceptance_protagonist_v5_8_3",
        accepted_at="2026-05-16T03:40:00+00:00",
    )

    validation = validate_child_output_source(accepted)

    assert accepted.acceptance_status == CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED
    assert accepted.operator_acceptance_ref == "operator_acceptance_protagonist_v5_8_3"
    assert accepted.accepted_at == "2026-05-16T03:40:00+00:00"
    assert accepted.metadata["accepted_for_upward_synthesis"] is True
    assert accepted.metadata["upward_source_metadata_written"] is False

    assert validation.is_valid
    assert not validation.blocking_flags
    assert child_output_source_is_synthesis_ready(accepted) is True

    print("PASS: accept_child_output_source_helper_marks_synthesis_ready")
    print()


def test_reject_child_output_source_helper_marks_not_ready() -> None:
    source = build_generated_source()

    rejected = reject_child_output_source_for_upward_synthesis(
        source,
        operator_rejection_ref="operator_rejection_protagonist_v5_8_3",
        rejection_reason="Needs stronger protagonist specificity.",
    )

    validation = validate_child_output_source(rejected)

    assert rejected.acceptance_status == CHILD_OUTPUT_ACCEPTANCE_STATUS_REJECTED
    assert rejected.operator_acceptance_ref is None
    assert rejected.accepted_at == ""
    assert rejected.metadata["accepted_for_upward_synthesis"] is False
    assert rejected.metadata["rejection_reason"] == "Needs stronger protagonist specificity."

    assert validation.is_valid
    assert "child_output_rejected" in validation.warning_flags
    assert child_output_source_is_synthesis_ready(rejected) is False

    print("PASS: reject_child_output_source_helper_marks_not_ready")
    print()


def test_review_buttons_are_exposed() -> None:
    right_panel_source = inspect.getsource(CrankshaftUIShell._build_right_panels)
    review_window_source = inspect.getsource(CrankshaftUIShell.open_child_output_review_window)

    assert 'text="Open Child Output Review"' in right_panel_source
    assert "command=self.open_child_output_review_window" in right_panel_source

    assert 'text="Accept Child Output"' in right_panel_source
    assert "command=self._main_workflow_accept_child_output_for_upward_synthesis" in right_panel_source

    assert 'text="Accept Output"' in review_window_source
    assert 'text="Reject Output"' in review_window_source
    assert 'text="Generate / Regenerate"' in review_window_source

    print("PASS: review_buttons_are_exposed")
    print()


def test_v5_8_3_methods_exist() -> None:
    expected_methods = [
        "_refresh_child_output_review_surfaces",
        "accept_latest_child_output_for_upward_synthesis",
        "reject_latest_child_output_for_upward_synthesis",
        "_main_workflow_accept_child_output_for_upward_synthesis",
        "_main_workflow_reject_child_output_for_upward_synthesis",
        "_format_child_output_review_window_content",
        "open_child_output_review_window",
        "refresh_child_output_review_window",
    ]

    for method_name in expected_methods:
        assert hasattr(CrankshaftUIShell, method_name), method_name

    print("PASS: v5_8_3_methods_exist")
    print()


def test_ui_accepts_generated_child_output_without_tree_mutation() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")
    tree_before = copy.deepcopy(tree.to_dict())

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
        provider=fake_child_output_provider,
    )

    CrankshaftUIShell.generate_child_output_for_selected_objective_node(shell)

    assert shell.latest_child_output_source.acceptance_status == (
        CHILD_OUTPUT_ACCEPTANCE_STATUS_GENERATED
    )

    result = CrankshaftUIShell._main_workflow_accept_child_output_for_upward_synthesis(
        shell
    )

    accepted = shell.latest_child_output_source

    assert result is True
    assert accepted.acceptance_status == CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED
    assert accepted.operator_acceptance_ref.startswith("operator_acceptance_")
    assert accepted.accepted_at
    assert child_output_source_is_synthesis_ready(accepted) is True
    assert "Accepted V5.8.3 child output for Protagonist" in (
        shell.latest_child_output_review_message
    )
    assert "Child output accepted." in shell.status_var.value

    # V5.8.3 acceptance does not write into ObjectiveTree metadata yet.
    assert tree.to_dict() == tree_before

    print("PASS: ui_accepts_generated_child_output_without_tree_mutation")
    print()


def test_ui_rejects_generated_child_output_without_tree_mutation() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")
    tree_before = copy.deepcopy(tree.to_dict())

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
        provider=fake_child_output_provider,
    )

    CrankshaftUIShell.generate_child_output_for_selected_objective_node(shell)

    result = CrankshaftUIShell._main_workflow_reject_child_output_for_upward_synthesis(
        shell
    )

    rejected = shell.latest_child_output_source

    assert result is True
    assert rejected.acceptance_status == CHILD_OUTPUT_ACCEPTANCE_STATUS_REJECTED
    assert child_output_source_is_synthesis_ready(rejected) is False
    assert "Rejected V5.8.3 child output for Protagonist" in (
        shell.latest_child_output_review_message
    )
    assert "Child output rejected." in shell.status_var.value

    assert tree.to_dict() == tree_before

    print("PASS: ui_rejects_generated_child_output_without_tree_mutation")
    print()


def test_accept_without_generated_output_fails_visibly() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
        provider=fake_child_output_provider,
    )

    result = CrankshaftUIShell._main_workflow_accept_child_output_for_upward_synthesis(
        shell
    )

    assert result is False
    assert shell.latest_child_output_source is None
    assert "no generated child output is available" in (
        shell.latest_child_output_review_message
    )
    assert "no generated child output is available" in shell.status_var.value

    print("PASS: accept_without_generated_output_fails_visibly")
    print()


def test_review_window_content_reports_generated_and_accepted_states() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
        provider=fake_child_output_provider,
    )

    CrankshaftUIShell.generate_child_output_for_selected_objective_node(shell)

    generated_text = CrankshaftUIShell._format_child_output_review_window_content(
        shell
    )

    assert "PROJECT CRANKSHAFT — CHILD OUTPUT REVIEW" in generated_text
    assert "GENERATED — AWAITING OPERATOR ACCEPTANCE" in generated_text
    assert "Acceptance Status: generated" in generated_text
    assert "Synthesis Ready: False" in generated_text
    assert "Mara is a courier" in generated_text

    CrankshaftUIShell._main_workflow_accept_child_output_for_upward_synthesis(shell)

    accepted_text = CrankshaftUIShell._format_child_output_review_window_content(
        shell
    )

    assert "ACCEPTED FOR UPWARD SYNTHESIS" in accepted_text
    assert "Acceptance Status: accepted" in accepted_text
    assert "Synthesis Ready: True" in accepted_text
    assert "Operator Acceptance Ref:" in accepted_text

    print("PASS: review_window_content_reports_generated_and_accepted_states")
    print()


def test_v5_8_3_preserves_review_acceptance_only_boundary() -> None:
    methods = [
        accept_child_output_source_for_upward_synthesis,
        reject_child_output_source_for_upward_synthesis,
        CrankshaftUIShell._refresh_child_output_review_surfaces,
        CrankshaftUIShell.accept_latest_child_output_for_upward_synthesis,
        CrankshaftUIShell.reject_latest_child_output_for_upward_synthesis,
        CrankshaftUIShell._main_workflow_accept_child_output_for_upward_synthesis,
        CrankshaftUIShell._main_workflow_reject_child_output_for_upward_synthesis,
        CrankshaftUIShell._format_child_output_review_window_content,
        CrankshaftUIShell.open_child_output_review_window,
        CrankshaftUIShell.refresh_child_output_review_window,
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
        "child_output_source_to_v5_7_upward_source_metadata(",
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in combined, forbidden

    print("PASS: v5_8_3_preserves_review_acceptance_only_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.8.3 CHILD OUTPUT REVIEW / ACCEPTANCE UI TESTS")
    print("=" * 80)
    print()

    test_review_acceptance_version_exists()
    test_accept_child_output_source_helper_marks_synthesis_ready()
    test_reject_child_output_source_helper_marks_not_ready()
    test_review_buttons_are_exposed()
    test_v5_8_3_methods_exist()
    test_ui_accepts_generated_child_output_without_tree_mutation()
    test_ui_rejects_generated_child_output_without_tree_mutation()
    test_accept_without_generated_output_fails_visibly()
    test_review_window_content_reports_generated_and_accepted_states()
    test_v5_8_3_preserves_review_acceptance_only_boundary()

    print("=" * 80)
    print("ALL V5.8.3 CHILD OUTPUT REVIEW / ACCEPTANCE UI TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()