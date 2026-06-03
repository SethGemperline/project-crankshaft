from __future__ import annotations

import copy
import inspect
import json
from types import SimpleNamespace

from objective_tree_demo_templates import build_default_novel_objective_tree

from upward_synthesis import (
    CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
    CHILD_OUTPUT_PROMPT_CONTEXT_VERSION,
    CHILD_OUTPUT_ROLE_AWARE_PROMPT_VERSION,
    ChildOutputPromptContext,
    accept_child_output_source_for_upward_synthesis,
    build_child_output_prompt_context,
    build_child_output_source_from_generated_content,
    format_child_output_generation_prompt_from_context,
    format_child_output_prompt_context,
    write_child_output_source_to_upward_source_metadata,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.9.1 / V5.9.2
# CHILD OUTPUT PROMPT CONTEXT + ROLE-AWARE PROMPTING TESTS
# ============================================================
#
# Purpose:
# - Improve child-output usefulness before adding review loops or root synthesis.
# - Build compact family-scoped prompt context:
#   root, parent/workstream, selected child, lineage, siblings, accepted context.
# - Use role-aware prompting so child output serves parent synthesis rather than
#   becoming generic standalone prose.
#
# Boundary:
# - Prompt/context only.
# - No AI call required in contract tests.
# - No ObjectiveTree shape mutation.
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
        objective_tree_selection_message="V5.9.1/V5.9.2 prompt context fixture.",
        child_output_generation_provider=provider,
        ai_decomposition_response_provider=None,
        latest_child_output_source=None,
        latest_child_output_generation_message=(
            "No child output has been generated yet."
        ),
        latest_child_output_generation_raw_text="",
        latest_child_output_prompt_context=None,
        drawer_lines=[],
        status_var=FakeStatusVar(),
    )

    def _append_drawer_line(message):
        shell.drawer_lines.append(message)

    shell._append_drawer_line = _append_drawer_line

    return shell


def bridge_accepted_sibling_output(tree, sibling, parent):
    source = accept_child_output_source_for_upward_synthesis(
        build_child_output_source_from_generated_content(
            child_objective_node_id=sibling.objective_node_id,
            parent_objective_node_id=parent.objective_node_id,
            child_label=sibling.label,
            child_structural_role="child_objective",
            objective_answered=f"Generate accepted sibling context for {sibling.label}.",
            generated_content=(
                f"{sibling.label} accepted generated content for Character System."
            ),
            parent_ready_summary=(
                f"{sibling.label} accepted sibling summary for parent context."
            ),
            key_decisions=[
                f"{sibling.label} sibling decision."
            ],
            assumptions=[
                f"{sibling.label} sibling assumption."
            ],
            open_questions=[],
            conflicts_or_risks=[],
            reusable_context=[
                f"{sibling.label} reusable sibling context."
            ],
            provider_name="fake_child_output_provider",
            provider_run_ref=f"provider_run_{sibling.objective_node_id}_v5_9_1_2",
            generation_prompt_ref=f"prompt_{sibling.objective_node_id}_v5_9_1_2",
        ),
        operator_acceptance_ref=(
            f"operator_acceptance_{sibling.objective_node_id}_v5_9_1_2"
        ),
        accepted_at="2026-05-17T00:00:00+00:00",
    )

    result = write_child_output_source_to_upward_source_metadata(
        tree=tree,
        child_objective_node_id=sibling.objective_node_id,
        source=source,
        operator_bridge_ref=f"operator_bridge_{sibling.objective_node_id}_v5_9_1_2",
        notes="V5.9.1/V5.9.2 accepted sibling context fixture.",
    )

    assert result.bridged, result.blocking_flags
    return source


def fake_context_checking_provider(prompt: str, schema: dict) -> str:
    assert "PROJECT CRANKSHAFT V5.9.1 / V5.9.2" in prompt
    assert "Legacy compatibility: PROJECT CRANKSHAFT V5.8.2" in prompt

    assert "ROOT OBJECTIVE / TOP FRAME" in prompt
    assert (
        "Write a Novel" in prompt
        or "Story Outline" in prompt
    )

    assert "IMMEDIATE PARENT / WORKSTREAM" in prompt
    assert "Character System" in prompt

    assert "SELECTED CHILD OBJECTIVE" in prompt
    assert "Protagonist" in prompt

    assert "LINEAGE" in prompt
    assert (
        "Write a Novel > Character System > Protagonist" in prompt
        or "Story Outline > Character System > Protagonist" in prompt
    )

    assert "SIBLING OBJECTIVES UNDER SAME PARENT" in prompt
    assert "Antagonist / Opposition" in prompt
    assert "Supporting Cast" in prompt

    assert "ROLE-AWARE GENERATION GUIDANCE" in prompt
    assert "parent/workstream can synthesize" in prompt

    assert "generated_content" in schema["properties"]

    return json.dumps(
        {
            "objective_answered": (
                "Generate a protagonist component for the Character System workstream."
            ),
            "generated_content": (
                "Mara is the protagonist for the Character System branch. "
                "Her external goal, internal pressure, and arc seed are written "
                "to support parent synthesis rather than standalone prose."
            ),
            "parent_ready_summary": (
                "Mara gives Character System a parent-ready protagonist arc "
                "focused on external goal, internal pressure, and synthesis use."
            ),
            "key_decisions": [
                "The protagonist output must serve Character System synthesis.",
                "The protagonist should complement antagonist and supporting cast branches.",
            ],
            "assumptions": [
                "Character System is the immediate parent/workstream.",
            ],
            "open_questions": [
                "What concrete pressure should the antagonist apply to Mara?",
            ],
            "conflicts_or_risks": [
                "Risk: protagonist arc may become generic if sibling context is ignored.",
            ],
            "reusable_context": [
                "Use sibling branches to keep the protagonist distinct and complementary.",
            ],
            "provider_run_ref": "fake_provider_run_protagonist_v5_9_1_2",
            "generation_prompt_ref": "fake_prompt_protagonist_v5_9_1_2",
        }
    )


def test_v5_9_prompt_context_versions_exist() -> None:
    assert (
        CHILD_OUTPUT_PROMPT_CONTEXT_VERSION
        == "v5_9_1_child_output_prompt_context_contract"
    )
    assert (
        CHILD_OUTPUT_ROLE_AWARE_PROMPT_VERSION
        == "v5_9_2_node_role_aware_child_output_prompting"
    )

    print("PASS: v5_9_prompt_context_versions_exist")
    print()


def test_build_child_output_prompt_context_for_protagonist() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")
    character_system = find_node_by_label(tree, "Character System")

    context = build_child_output_prompt_context(
        tree=tree,
        child_node=protagonist,
        parent_node=character_system,
    )

    assert isinstance(context, ChildOutputPromptContext)
    assert context.context_version == CHILD_OUTPUT_PROMPT_CONTEXT_VERSION
    assert context.role_prompt_version == CHILD_OUTPUT_ROLE_AWARE_PROMPT_VERSION

    assert context.root_label in (
        "Write a Novel",
        "Story Outline",
    )
    assert context.parent_label == "Character System"
    assert context.parent_structural_role == "Workstream"
    assert context.child_label == "Protagonist"
    assert context.child_structural_role == "Child Objective"
    assert context.lineage_labels in (
        [
            "Write a Novel",
            "Character System",
            "Protagonist",
        ],
        [
            "Story Outline",
            "Character System",
            "Protagonist",
        ],
    )

    sibling_labels = [sibling.label for sibling in context.sibling_contexts]

    assert sibling_labels == [
        "Antagonist / Opposition",
        "Supporting Cast",
    ]

    assert context.accepted_sibling_context == []
    assert any("parent/workstream can synthesize" in item for item in context.role_guidance)
    assert any("family-scoped" in item.lower() for item in context.family_scope_notes)

    context_dict = context.to_dict()

    assert context_dict["child_label"] == "Protagonist"
    assert context_dict["sibling_contexts"][0]["label"] == "Antagonist / Opposition"

    print("PASS: build_child_output_prompt_context_for_protagonist")
    print()


def test_prompt_context_includes_accepted_sibling_context_without_whole_tree_flooding() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")
    character_system = find_node_by_label(tree, "Character System")
    antagonist = find_node_by_label(tree, "Antagonist / Opposition")

    bridge_accepted_sibling_output(tree, antagonist, character_system)

    context = build_child_output_prompt_context(
        tree=tree,
        child_node=protagonist,
        parent_node=character_system,
    )

    assert len(context.accepted_sibling_context) == 1
    assert (
        "Antagonist / Opposition accepted sibling summary for parent context."
        in context.accepted_sibling_context[0]
    )

    text = format_child_output_prompt_context(context)

    assert "ACCEPTED SIBLING CONTEXT" in text
    assert "Antagonist / Opposition accepted sibling summary" in text

    # Family-scoped: Character System siblings appear, unrelated workstreams do not.
    assert "Supporting Cast" in text
    assert "Story Foundation" not in text
    assert "Plot and Chapter Structure" not in text
    assert "Setting and World Context" not in text

    print("PASS: prompt_context_includes_accepted_sibling_context_without_whole_tree_flooding")
    print()


def test_role_aware_prompt_contains_context_and_json_expectations() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")
    character_system = find_node_by_label(tree, "Character System")

    context = build_child_output_prompt_context(
        tree=tree,
        child_node=protagonist,
        parent_node=character_system,
    )

    prompt = format_child_output_generation_prompt_from_context(context)

    assert "PROJECT CRANKSHAFT V5.9.1 / V5.9.2" in prompt
    assert "Legacy compatibility: PROJECT CRANKSHAFT V5.8.2" in prompt
    assert "ROOT OBJECTIVE / TOP FRAME" in prompt
    assert "IMMEDIATE PARENT / WORKSTREAM" in prompt
    assert "SELECTED CHILD OBJECTIVE" in prompt
    assert "SIBLING OBJECTIVES UNDER SAME PARENT" in prompt
    assert "ROLE-AWARE GENERATION GUIDANCE" in prompt
    assert "Return JSON only with these fields:" in prompt

    assert "objective_answered" in prompt
    assert "generated_content" in prompt
    assert "parent_ready_summary" in prompt
    assert "key_decisions" in prompt
    assert "assumptions" in prompt
    assert "open_questions" in prompt
    assert "conflicts_or_risks" in prompt
    assert "reusable_context" in prompt

    assert "Do not generate a parent synthesis artifact." in prompt
    assert "Do not summarize the whole tree." in prompt

    print("PASS: role_aware_prompt_contains_context_and_json_expectations")
    print()


def test_ui_prompt_builder_records_latest_prompt_context() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")
    character_system = find_node_by_label(tree, "Character System")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
    )

    prompt = CrankshaftUIShell._build_child_output_generation_prompt(
        shell,
        tree=tree,
        child_node=protagonist,
        parent_node=character_system,
    )

    assert "PROJECT CRANKSHAFT V5.9.1 / V5.9.2" in prompt
    assert (
        "Write a Novel" in prompt
        or "Story Outline" in prompt
    )
    assert "Character System" in prompt
    assert "Protagonist" in prompt
    assert "Antagonist / Opposition" in prompt
    assert "Supporting Cast" in prompt

    assert shell.latest_child_output_prompt_context is not None
    assert shell.latest_child_output_prompt_context.child_label == "Protagonist"
    assert shell.latest_child_output_prompt_context.parent_label == "Character System"

    print("PASS: ui_prompt_builder_records_latest_prompt_context")
    print()


def test_generation_path_uses_context_grounded_prompt_without_tree_mutation() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")
    tree_before = copy.deepcopy(tree.to_dict())

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
        provider=fake_context_checking_provider,
    )

    result = CrankshaftUIShell._main_workflow_generate_child_output_for_selected_node(
        shell
    )

    assert result is True
    assert shell.latest_child_output_source is not None
    assert shell.latest_child_output_prompt_context is not None

    source = shell.latest_child_output_source

    assert source.child_label == "Protagonist"
    assert "parent synthesis rather than standalone prose" in source.generated_content
    assert "Character System" in source.parent_ready_summary
    assert source.provider_run_ref == "fake_provider_run_protagonist_v5_9_1_2"

    # V5.9.1/V5.9.2 only improves prompt context; generation still does not mutate tree.
    assert tree.to_dict() == tree_before

    print("PASS: generation_path_uses_context_grounded_prompt_without_tree_mutation")
    print()


def test_v5_9_1_2_preserves_prompt_only_boundary() -> None:
    methods = [
        build_child_output_prompt_context,
        format_child_output_prompt_context,
        format_child_output_generation_prompt_from_context,
        CrankshaftUIShell._build_child_output_generation_prompt,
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
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in combined, forbidden

    print("PASS: v5_9_1_2_preserves_prompt_only_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.9.1 / V5.9.2 CHILD OUTPUT PROMPT CONTEXT + ROLE-AWARE PROMPTING TESTS")
    print("=" * 80)
    print()

    test_v5_9_prompt_context_versions_exist()
    test_build_child_output_prompt_context_for_protagonist()
    test_prompt_context_includes_accepted_sibling_context_without_whole_tree_flooding()
    test_role_aware_prompt_contains_context_and_json_expectations()
    test_ui_prompt_builder_records_latest_prompt_context()
    test_generation_path_uses_context_grounded_prompt_without_tree_mutation()
    test_v5_9_1_2_preserves_prompt_only_boundary()

    print("=" * 80)
    print("ALL V5.9.1 / V5.9.2 CHILD OUTPUT PROMPT CONTEXT + ROLE-AWARE PROMPTING TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()