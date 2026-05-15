from __future__ import annotations

import copy
import inspect
from types import SimpleNamespace

from objective_tree_demo_templates import build_default_novel_objective_tree

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.7.3
# SYNTHESIS PACKET PREVIEW UI TESTS
# ============================================================
#
# Purpose:
# - Prove the selected-node Workflow area exposes upward synthesis preview.
# - Prove the UI can build a ParentSynthesisPacket for the selected node.
# - Prove the preview window content is operator-readable before synthesis.
#
# Compatibility:
# - V5.7.4 expands the same preview window to include draft artifact preview.
# - These tests remain focused on the V5.7.3 packet-preview behavior while
#   allowing the V5.7.4 expanded window header/content.
#
# Boundary:
# - UI preview only.
# - No AI call.
# - No synthesis execution.
# - No ObjectiveTree mutation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ParentOrchestrationUnit creation.
# - No ChildWorkAssignment creation.
# - No artifact attachment.
# - No autonomous approval.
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


def make_shell_stub(*, tree, selected_objective_node_id):
    shell = SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        objective_tree_selection_message="V5.7.3 synthesis preview fixture.",
        latest_parent_synthesis_packet=None,
        latest_parent_synthesis_packet_message=(
            "No parent synthesis packet has been built yet."
        ),
        latest_parent_synthesis_artifact=None,
        latest_parent_synthesis_artifact_message=(
            "No parent synthesis artifact draft has been generated yet."
        ),
        parent_synthesis_packet_preview_window=None,
        parent_synthesis_packet_preview_text=None,
        drawer_lines=[],
        calls=[],
        status_var=FakeStatusVar(),
        objective_tree_main_view_text=None,
        objective_tree_selected_detail_text=None,
    )

    def _append_drawer_line(message):
        shell.drawer_lines.append(message)

    def refresh_decomposition_proposal_window():
        shell.calls.append("refresh_decomposition_proposal_window")

    def _refresh_objective_tree_inspector_window():
        shell.calls.append("_refresh_objective_tree_inspector_window")

    def _refresh_parent_orchestration_window():
        shell.calls.append("_refresh_parent_orchestration_window")

    def _refresh_objective_hierarchy_window():
        shell.calls.append("_refresh_objective_hierarchy_window")

    shell._append_drawer_line = _append_drawer_line
    shell.refresh_decomposition_proposal_window = refresh_decomposition_proposal_window
    shell._refresh_objective_tree_inspector_window = _refresh_objective_tree_inspector_window
    shell._refresh_parent_orchestration_window = _refresh_parent_orchestration_window
    shell._refresh_objective_hierarchy_window = _refresh_objective_hierarchy_window

    return shell


def test_workflow_area_exposes_synthesis_packet_preview_actions() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    assert 'text="Build Synthesis Packet"' in source
    assert "command=self._main_workflow_build_parent_synthesis_packet" in source

    assert 'text="Open Synthesis Preview"' in source
    assert "command=self.open_parent_synthesis_packet_preview_window" in source

    print("PASS: workflow_area_exposes_synthesis_packet_preview_actions")
    print()


def test_v5_7_3_methods_exist() -> None:
    expected_methods = [
        "_build_preview_upward_packets_for_selected_parent",
        "build_parent_synthesis_packet_for_selected_objective_node",
        "_main_workflow_build_parent_synthesis_packet",
        "_format_parent_synthesis_packet_preview_window_content",
        "open_parent_synthesis_packet_preview_window",
        "refresh_parent_synthesis_packet_preview_window",
    ]

    for method_name in expected_methods:
        assert hasattr(CrankshaftUIShell, method_name), method_name

    print("PASS: v5_7_3_methods_exist")
    print()


def test_build_parent_synthesis_packet_for_selected_character_system() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")
    tree_before = copy.deepcopy(tree.to_dict())

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )

    CrankshaftUIShell.build_parent_synthesis_packet_for_selected_objective_node(shell)

    packet = shell.latest_parent_synthesis_packet

    assert packet is not None
    assert packet.selected_parent_node_id == character_system.objective_node_id
    assert packet.selected_parent_label == "Character System"
    assert packet.recommended_synthesis_artifact_type == "Character System Synthesis Package"
    assert packet.status == "draft"

    assert len(packet.child_packet_refs) == 3
    assert len(packet.child_packet_summaries) == 3

    assert any("Protagonist" in summary for summary in packet.child_packet_summaries)
    assert any("Antagonist / Opposition" in summary for summary in packet.child_packet_summaries)
    assert any("Supporting Cast" in summary for summary in packet.child_packet_summaries)

    assert packet.detected_open_questions
    assert packet.detected_conflicts
    assert "Built V5.7.3 parent synthesis packet preview" in (
        shell.latest_parent_synthesis_packet_message
    )
    assert shell.drawer_lines

    assert tree.to_dict() == tree_before

    print("PASS: build_parent_synthesis_packet_for_selected_character_system")
    print()


def test_preview_window_content_is_operator_readable() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )

    CrankshaftUIShell.build_parent_synthesis_packet_for_selected_objective_node(shell)

    text = CrankshaftUIShell._format_parent_synthesis_packet_preview_window_content(
        shell
    )

    assert "PROJECT CRANKSHAFT — PARENT SYNTHESIS PACKET PREVIEW" in text

    # This window was introduced in V5.7.3 and expanded in V5.7.4/V5.7.5.
    # Do not lock this test to one exact version sentence.
    assert "Synthesis Packet" in text
    assert "Preview" in text
    assert "Attachment" in text or "Artifact" in text

    assert "Does not create RuntimeTasks." in text
    assert "Does not mutate RuntimeTopology." in text
    assert (
        "Does not mutate ObjectiveTree." in text
        or "V5.7.5 attachment mutates only selected ObjectiveTreeNode metadata." in text
    )

    assert (
        "VALIDATION" in text
        or "PACKET VALIDATION" in text
    )

    assert "PARENT SYNTHESIS PACKET PREVIEW" in text
    assert "Selected Parent: Character System" in text
    assert "Recommended Artifact Type: Character System Synthesis Package" in text
    assert "Child Packet Summaries:" in text
    assert "Protagonist" in text
    assert "Antagonist / Opposition" in text
    assert "Supporting Cast" in text
    assert "Detected Open Questions:" in text
    assert "Synthesis Instructions:" in text

    print("PASS: preview_window_content_is_operator_readable")
    print()

def test_main_workflow_wrapper_builds_packet_without_backend_execution() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )

    result = CrankshaftUIShell._main_workflow_build_parent_synthesis_packet(shell)

    assert result is True
    assert shell.latest_parent_synthesis_packet is not None
    assert "Parent synthesis packet preview built." in shell.status_var.value
    assert shell.drawer_lines

    print("PASS: main_workflow_wrapper_builds_packet_without_backend_execution")
    print()


def test_no_packet_content_handles_empty_state() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )

    text = CrankshaftUIShell._format_parent_synthesis_packet_preview_window_content(
        shell
    )

    assert "NO SYNTHESIS PACKET BUILT YET" in text
    assert "Use Workflow → Build Synthesis Packet" in text

    print("PASS: no_packet_content_handles_empty_state")
    print()


def test_v5_7_3_preserves_preview_ui_only_boundary() -> None:
    methods = [
        CrankshaftUIShell._build_preview_upward_packets_for_selected_parent,
        CrankshaftUIShell.build_parent_synthesis_packet_for_selected_objective_node,
        CrankshaftUIShell._main_workflow_build_parent_synthesis_packet,
        CrankshaftUIShell._format_parent_synthesis_packet_preview_window_content,
        CrankshaftUIShell.open_parent_synthesis_packet_preview_window,
        CrankshaftUIShell.refresh_parent_synthesis_packet_preview_window,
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
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in combined, forbidden

    print("PASS: v5_7_3_preserves_preview_ui_only_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.7.3 SYNTHESIS PACKET PREVIEW UI TESTS")
    print("=" * 80)
    print()

    test_workflow_area_exposes_synthesis_packet_preview_actions()
    test_v5_7_3_methods_exist()
    test_build_parent_synthesis_packet_for_selected_character_system()
    test_preview_window_content_is_operator_readable()
    test_main_workflow_wrapper_builds_packet_without_backend_execution()
    test_no_packet_content_handles_empty_state()
    test_v5_7_3_preserves_preview_ui_only_boundary()

    print("=" * 80)
    print("ALL V5.7.3 SYNTHESIS PACKET PREVIEW UI TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()