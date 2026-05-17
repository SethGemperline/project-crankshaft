from __future__ import annotations

import copy
import inspect
import json
from types import SimpleNamespace

from objective_tree_demo_templates import build_default_novel_objective_tree

from upward_synthesis import (
    CHILD_OUTPUT_ACCEPTANCE_STATUS_GENERATED,
    ChildOutputSource,
    child_output_source_is_synthesis_ready,
    validate_child_output_source,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.8.2
# CHILD OUTPUT GENERATION PATH TESTS
# ============================================================
#
# Purpose:
# - Prove a selected child ObjectiveTree node can generate real child output
#   through a configured provider.
# - Prove generated output is stored as a ChildOutputSource.
# - Prove generated/unaccepted output is not synthesis-ready yet.
#
# Boundary:
# - Generation only.
# - No acceptance.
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
        objective_tree_selection_message="V5.8.2 child output generation fixture.",
        child_output_generation_provider=provider,
        ai_decomposition_response_provider=None,
        latest_child_output_source=None,
        latest_child_output_generation_message=(
            "No child output has been generated yet."
        ),
        latest_child_output_generation_raw_text="",
        drawer_lines=[],
        status_var=FakeStatusVar(),
    )

    def _append_drawer_line(message):
        shell.drawer_lines.append(message)

    shell._append_drawer_line = _append_drawer_line

    return shell


def fake_child_output_provider(prompt: str, schema: dict) -> str:
    assert (
        "PROJECT CRANKSHAFT V5.8.2" in prompt
        or "PROJECT CRANKSHAFT V5.9.1 / V5.9.2" in prompt
    )
    assert (
        "Selected child objective:" in prompt
        or "SELECTED CHILD OBJECTIVE" in prompt
    )
    assert "Protagonist" in prompt
    assert "Character System" in prompt
    assert "generated_content" in schema["properties"]
    return json.dumps(
        {
            "objective_answered": (
                "Generate a protagonist component for the Character System workstream."
            ),
            "generated_content": (
                "Mara is a courier whose brother vanished after entering the city archive. "
                "Her story function is to test whether loyalty can mature into judgment "
                "instead of collapsing into obedience."
            ),
            "parent_ready_summary": (
                "Mara gives the Character System a protagonist arc built around "
                "loyalty, verification, and independent judgment."
            ),
            "key_decisions": [
                "External goal: recover missing brother.",
                "Internal pressure: loyalty versus verification.",
                "Arc seed: independent judgment strengthens loyalty.",
            ],
            "assumptions": [
                "The missing brother remains central.",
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
            "provider_run_ref": "fake_provider_run_protagonist_v5_8_2",
            "generation_prompt_ref": "fake_prompt_protagonist_v5_8_2",
        }
    )


def test_child_output_generation_button_is_exposed_in_workflow_area() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    assert 'text="Generate Child Output"' in source
    assert "command=self._main_workflow_generate_child_output_for_selected_node" in source

    print("PASS: child_output_generation_button_is_exposed_in_workflow_area")
    print()


def test_v5_8_2_generation_methods_exist() -> None:
    expected_methods = [
        "_get_child_output_generation_provider",
        "_extract_json_payload_from_provider_text",
        "_child_output_generation_schema",
        "_build_child_output_generation_prompt",
        "_build_child_output_source_from_provider_payload",
        "generate_child_output_for_selected_objective_node",
        "_main_workflow_generate_child_output_for_selected_node",
        "_format_latest_child_output_generation_status",
    ]

    for method_name in expected_methods:
        assert hasattr(CrankshaftUIShell, method_name), method_name

    print("PASS: v5_8_2_generation_methods_exist")
    print()


def test_generate_child_output_for_selected_protagonist() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")
    tree_before = copy.deepcopy(tree.to_dict())

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
        provider=fake_child_output_provider,
    )

    CrankshaftUIShell.generate_child_output_for_selected_objective_node(shell)

    source = shell.latest_child_output_source

    assert isinstance(source, ChildOutputSource)
    assert source.child_objective_node_id == protagonist.objective_node_id
    assert source.parent_objective_node_id == protagonist.parent_objective_node_id
    assert source.child_label == "Protagonist"
    assert source.acceptance_status == CHILD_OUTPUT_ACCEPTANCE_STATUS_GENERATED
    assert source.provider_name == "child_output_generation_provider"
    assert source.provider_run_ref == "fake_provider_run_protagonist_v5_8_2"
    assert "Mara is a courier" in source.generated_content
    assert "loyalty, verification, and independent judgment" in (
        source.parent_ready_summary
    )

    validation = validate_child_output_source(source)

    assert validation.is_valid
    assert "child_output_not_yet_accepted" in validation.warning_flags
    assert child_output_source_is_synthesis_ready(source) is False

    assert "Generated V5.8.2 child output for Protagonist" in (
        shell.latest_child_output_generation_message
    )
    assert shell.latest_child_output_generation_raw_text

    # V5.8.2 generation stores latest UI state only; no tree mutation yet.
    assert tree.to_dict() == tree_before

    print("PASS: generate_child_output_for_selected_protagonist")
    print()


def test_main_workflow_wrapper_generates_child_output() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
        provider=fake_child_output_provider,
    )

    result = CrankshaftUIShell._main_workflow_generate_child_output_for_selected_node(
        shell
    )

    assert result is True
    assert shell.latest_child_output_source is not None
    assert "Child output generated." in shell.status_var.value
    assert shell.drawer_lines

    print("PASS: main_workflow_wrapper_generates_child_output")
    print()


def test_provider_unavailable_fails_visibly_without_fake_output() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")
    tree_before = copy.deepcopy(tree.to_dict())

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
        provider=None,
    )

    result = CrankshaftUIShell._main_workflow_generate_child_output_for_selected_node(
        shell
    )

    assert result is False
    assert shell.latest_child_output_source is None
    assert "no child-output provider is configured" in (
        shell.latest_child_output_generation_message
    )
    assert "no child-output provider is configured" in shell.status_var.value

    # No scaffold output is secretly generated.
    assert tree.to_dict() == tree_before

    print("PASS: provider_unavailable_fails_visibly_without_fake_output")
    print()


def test_root_node_cannot_generate_child_output() -> None:
    tree = build_default_novel_objective_tree()
    root = tree.get_root_node()
    assert root is not None

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=root.objective_node_id,
        provider=fake_child_output_provider,
    )

    result = CrankshaftUIShell._main_workflow_generate_child_output_for_selected_node(
        shell
    )

    assert result is False
    assert shell.latest_child_output_source is None
    assert "selected node is the root" in shell.latest_child_output_generation_message

    print("PASS: root_node_cannot_generate_child_output")
    print()


def test_child_output_generation_status_is_operator_readable() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
        provider=fake_child_output_provider,
    )

    CrankshaftUIShell.generate_child_output_for_selected_objective_node(shell)

    text = CrankshaftUIShell._format_latest_child_output_generation_status(shell)

    assert "CHILD OUTPUT GENERATION STATUS" in text
    assert "Generated V5.8.2 child output for Protagonist" in text
    assert "CHILD OUTPUT SOURCE" in text
    assert "Child: Protagonist" in text
    assert "Acceptance Status: generated" in text
    assert "Synthesis Ready: False" in text
    assert "Generated Content:" in text
    assert "Mara is a courier" in text

    print("PASS: child_output_generation_status_is_operator_readable")
    print()


def test_v5_8_2_preserves_generation_only_boundary() -> None:
    methods = [
        CrankshaftUIShell._get_child_output_generation_provider,
        CrankshaftUIShell._extract_json_payload_from_provider_text,
        CrankshaftUIShell._child_output_generation_schema,
        CrankshaftUIShell._build_child_output_generation_prompt,
        CrankshaftUIShell._build_child_output_source_from_provider_payload,
        CrankshaftUIShell.generate_child_output_for_selected_objective_node,
        CrankshaftUIShell._main_workflow_generate_child_output_for_selected_node,
        CrankshaftUIShell._format_latest_child_output_generation_status,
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

    print("PASS: v5_8_2_preserves_generation_only_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.8.2 CHILD OUTPUT GENERATION PATH TESTS")
    print("=" * 80)
    print()

    test_child_output_generation_button_is_exposed_in_workflow_area()
    test_v5_8_2_generation_methods_exist()
    test_generate_child_output_for_selected_protagonist()
    test_main_workflow_wrapper_generates_child_output()
    test_provider_unavailable_fails_visibly_without_fake_output()
    test_root_node_cannot_generate_child_output()
    test_child_output_generation_status_is_operator_readable()
    test_v5_8_2_preserves_generation_only_boundary()

    print("=" * 80)
    print("ALL V5.8.2 CHILD OUTPUT GENERATION PATH TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()