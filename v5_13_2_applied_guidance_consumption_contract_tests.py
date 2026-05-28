from __future__ import annotations

import inspect
from types import SimpleNamespace

from collaboration_consumption import (
    build_approved_guidance_consumption_preview,
)
from collaboration_context import SelectedNodeCollaborationContextPackage
from collaboration_conversation import build_node_collaboration_thread
from collaboration_guidance import capture_approved_guidance_from_conversation
from collaboration_production_context import (
    APPLIED_GUIDANCE_PRODUCTION_CONTEXT_VERSION,
    GUIDANCE_PRODUCTION_CONTEXT_STATUS_AVAILABLE,
    GUIDANCE_PRODUCTION_CONSUMER_PARENT_CARRYFORWARD,
    GUIDANCE_PRODUCTION_CONSUMER_TARGETED_CHILD_OUTPUT,
    available_production_contexts_for_target_node,
    build_applied_guidance_production_context,
    format_applied_guidance_production_context,
    validate_applied_guidance_production_context,
)
from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.13.2
# APPLIED GUIDANCE CONSUMPTION CONTRACT TESTS
# ============================================================
#
# Purpose:
# - Convert applied guidance from V5.12.9 preview into a validated
#   production-consumable context contract.
# - Prove guidance is available only to its intended target node.
# - Establish the input boundary V5.13.3 may later consume.
#
# Boundary:
# - Contract/availability only.
# - No AI call.
# - No child generation.
# - No child regeneration.
# - No parent synthesis rebuild.
# - No upward write.
# - No artifact attachment.
# - No ObjectiveTree mutation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No Production / Cycle Mode resume.


def make_context_package() -> SelectedNodeCollaborationContextPackage:
    return SelectedNodeCollaborationContextPackage(
        context_version="v5_12_4_selected_node_collaboration_context_package",
        built=True,
        operator_selected_node_id="parent_character_system",
        operator_selected_node_label="Character System",
        context_node_id="child_protagonist",
        context_node_label="Protagonist",
        context_node_description="Defines the protagonist's central conflict.",
        context_node_depth=2,
        owning_parent_node_id="parent_character_system",
        owning_parent_label="Character System",
        lineage_labels=["Write a Novel", "Character System", "Protagonist"],
        selected_review_item_id="issue_hidden_society",
        selected_review_item_status="open",
        selected_question_or_prompt=(
            "Protagonist: Is the hidden society real or a myth?"
        ),
        source_artifact_id="artifact_character_system",
        source_artifact_title="Character System Draft",
        source_artifact_summary="",
        active_question_count_for_context_node=2,
        accepted_child_output_available=True,
        accepted_child_output_source_id="child_output_protagonist",
        accepted_child_output_summary="",
        accepted_child_output_objective="",
        available_grounding=[],
        missing_grounding=[],
        future_collaboration_affordances=[],
        warning_flags=[],
        blocking_flags=[],
    )


def make_guidance_result():
    package = make_context_package()
    thread = build_node_collaboration_thread(package)

    result = capture_approved_guidance_from_conversation(
        package=package,
        thread=thread,
        approved_guidance_text=(
            "The hidden society is a manufactured membership scam "
            "disguised as a cult."
        ),
        guidance_ref="approved_guidance_hidden_society",
    )

    assert result.captured is True

    return result


def make_preview():
    preview = build_approved_guidance_consumption_preview(
        make_guidance_result()
    )

    assert preview.built is True

    return preview


def test_applied_guidance_production_context_contract_exists() -> None:
    import collaboration_production_context

    source = inspect.getsource(collaboration_production_context)

    assert (
        APPLIED_GUIDANCE_PRODUCTION_CONTEXT_VERSION
        == "v5_13_2_applied_guidance_consumption_contract"
    )
    assert "class AppliedGuidanceProductionContext" in source
    assert "def build_applied_guidance_production_context" in source
    assert "Contract/availability only." in source

    print("PASS: applied_guidance_production_context_contract_exists")
    print()


def test_ready_preview_becomes_available_unconsumed_production_context() -> None:
    context = build_applied_guidance_production_context(make_preview())

    assert context.built is True
    assert (
        context.availability_status
        == GUIDANCE_PRODUCTION_CONTEXT_STATUS_AVAILABLE
    )
    assert context.consumed is False
    assert context.context_ref == "production_context_approved_guidance_hidden_society"
    assert context.guidance_ref == "approved_guidance_hidden_society"
    assert context.target_node_id == "child_protagonist"
    assert context.target_node_label == "Protagonist"
    assert context.owning_parent_node_id == "parent_character_system"
    assert context.owning_parent_label == "Character System"
    assert "membership scam" in context.approved_guidance_text
    assert context.eligible_target_node_ids == ["child_protagonist"]
    assert (
        GUIDANCE_PRODUCTION_CONSUMER_TARGETED_CHILD_OUTPUT
        in context.allowed_consumers
    )
    assert (
        GUIDANCE_PRODUCTION_CONSUMER_PARENT_CARRYFORWARD
        in context.allowed_consumers
    )

    validation = validate_applied_guidance_production_context(context)

    assert validation.is_valid is True
    assert validation.blocking_flags == []

    print("PASS: ready_preview_becomes_available_unconsumed_production_context")
    print()


def test_production_context_selection_is_scoped_to_exact_target_node() -> None:
    context = build_applied_guidance_production_context(make_preview())

    correct_target = available_production_contexts_for_target_node(
        [context],
        target_node_id="child_protagonist",
    )
    sibling_target = available_production_contexts_for_target_node(
        [context],
        target_node_id="child_antagonist",
    )
    parent_target = available_production_contexts_for_target_node(
        [context],
        target_node_id="parent_character_system",
    )

    assert correct_target == [context]
    assert sibling_target == []
    assert parent_target == []

    print("PASS: production_context_selection_is_scoped_to_exact_target_node")
    print()


def test_formatter_states_available_but_not_consumed_boundary() -> None:
    context = build_applied_guidance_production_context(make_preview())

    formatted = format_applied_guidance_production_context(context)

    assert "V5.13.2 APPLIED GUIDANCE — PRODUCTION CONTEXT CONTRACT" in formatted
    assert "Availability: available_for_targeted_output_consumption" in formatted
    assert "Consumed: False" in formatted
    assert "Node: Protagonist" in formatted
    assert "Owning Workstream: Character System" in formatted
    assert "AVAILABLE GUIDANCE" in formatted
    assert "SCOPING RULE" in formatted
    assert "Sibling or unrelated nodes must not receive this guidance." in formatted
    assert "Available now as validated context. Not consumed yet." in formatted
    assert "does not run child generation" in formatted

    print("PASS: formatter_states_available_but_not_consumed_boundary")
    print()


def test_ui_builds_and_stores_contract_automatically_from_applied_guidance_preview() -> None:
    shell = SimpleNamespace(
        approved_guidance_consumption_preview_registry={},
        latest_approved_guidance_consumption_preview=None,
        latest_approved_guidance_consumption_preview_message="",
        applied_guidance_production_context_registry={},
        latest_applied_guidance_production_context=None,
        latest_applied_guidance_production_context_message="",
    )

    preview = (
        CrankshaftUIShell._v5_12_9_build_and_store_approved_guidance_consumption_preview(
            shell,
            make_guidance_result(),
        )
    )

    assert preview.built is True
    assert shell.latest_applied_guidance_production_context is not None
    assert shell.latest_applied_guidance_production_context.built is True
    assert (
        shell.latest_applied_guidance_production_context.target_node_id
        == "child_protagonist"
    )
    assert "child_protagonist" in shell.applied_guidance_production_context_registry
    assert (
        shell.applied_guidance_production_context_registry["child_protagonist"][0]
        is shell.latest_applied_guidance_production_context
    )

    formatted = (
        CrankshaftUIShell._v5_13_2_format_latest_applied_guidance_production_context(
            shell
        )
    )

    assert "PRODUCTION CONTEXT CONTRACT" in formatted
    assert "Not consumed yet" in formatted

    print("PASS: ui_builds_and_stores_contract_automatically_from_applied_guidance_preview")
    print()


def test_ui_surfaces_contract_without_new_execution_action() -> None:
    source = inspect.getsource(CrankshaftUIShell)
    preview_bridge_source = inspect.getsource(
        CrankshaftUIShell._v5_12_9_build_and_store_approved_guidance_consumption_preview
    )
    surface_source = inspect.getsource(
        CrankshaftUIShell._format_v5_12_6_node_chat_surface
    )
    build_source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    assert "PROJECT CRANKSHAFT V5.13.2" in source
    assert "latest_applied_guidance_production_context" in source
    assert (
        "_v5_13_2_build_and_store_applied_guidance_production_context"
        in preview_bridge_source
    )
    assert (
        "_v5_13_2_format_latest_applied_guidance_production_context"
        in surface_source
    )

    assert "Run Guidance Context" not in build_source
    assert "Consume Guidance" not in build_source
    assert "Generate From Applied Guidance" not in build_source

    print("PASS: ui_surfaces_contract_without_new_execution_action")
    print()


def test_contract_preserves_no_execution_boundary() -> None:
    import collaboration_production_context

    source = inspect.getsource(collaboration_production_context)

    forbidden = [
        "request_grounded_node_ai_collaboration_turn(",
        "build_child_output_source_from_generated_content(",
        "child_output_source_with_regeneration_metadata(",
        "write_child_output_source_to_upward_source_metadata(",
        "build_parent_synthesis_rebuild_result(",
        "create_runtime_task(",
        "execute_runtime_task",
        "runtime_topology_state",
        "add_child_node(",
    ]

    for forbidden_text in forbidden:
        assert forbidden_text not in source, forbidden_text

    print("PASS: contract_preserves_no_execution_boundary")
    print()


def main() -> None:
    test_applied_guidance_production_context_contract_exists()
    test_ready_preview_becomes_available_unconsumed_production_context()
    test_production_context_selection_is_scoped_to_exact_target_node()
    test_formatter_states_available_but_not_consumed_boundary()
    test_ui_builds_and_stores_contract_automatically_from_applied_guidance_preview()
    test_ui_surfaces_contract_without_new_execution_action()
    test_contract_preserves_no_execution_boundary()

    print("=" * 80)
    print("ALL V5.13.2 APPLIED GUIDANCE CONSUMPTION CONTRACT TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()