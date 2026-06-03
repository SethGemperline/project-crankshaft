from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_tree import (
    OBJECTIVE_NODE_STATUS_ACTIVE,
    OBJECTIVE_NODE_STATUS_PROPOSED,
    make_objective_tree,
)

from objective_tree_visual_skeleton import (
    build_selected_path_visual_map,
    format_selected_path_operator_map,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.5.1
# OPERATOR MAP VS DEBUG MAP SPLIT TESTS
# ============================================================
#
# Purpose:
# - Prove the primary Selected-Path Map can render a clean operator map.
# - Prove the dense V5.4 selected-path report remains available as Debug Map.
# - Prove click-selection still uses the existing selected-path model.
#
# Boundary:
# - Display/selection only.
# - No ObjectiveTree mutation.
# - No ParentOrchestrationUnit creation.
# - No ChildWorkAssignment creation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.
# - No Judgment routing.
# - No leaf execution semantics.


class FakeTextWidget:
    def __init__(self):
        self.content = ""
        self.state_log = []
        self.cursor_log = []
        self.tag_add_calls = []
        self.tag_bind_calls = []
        self.tag_configure_calls = []
        self.see_calls = []

    def configure(self, **kwargs):
        if "state" in kwargs:
            self.state_log.append(kwargs["state"])
        if "cursor" in kwargs:
            self.cursor_log.append(kwargs["cursor"])

    def delete(self, start, end):
        self.content = ""

    def insert(self, index, text):
        self.content = text

    def get(self, start, end):
        return self.content

    def search(self, pattern, start, end):
        position = self.content.find(pattern)

        if position < 0:
            return ""

        before = self.content[:position]
        line = before.count("\n") + 1
        previous_newline = before.rfind("\n")
        column = position if previous_newline < 0 else position - previous_newline - 1

        return f"{line}.{column}"

    def tag_add(self, tag_name, start, end):
        self.tag_add_calls.append((tag_name, start, end))

    def tag_bind(self, tag_name, sequence, callback):
        self.tag_bind_calls.append((tag_name, sequence, callback))

    def tag_configure(self, tag_name, **kwargs):
        self.tag_configure_calls.append((tag_name, kwargs))

    def see(self, index):
        self.see_calls.append(index)


class FakeStatusVar:
    def __init__(self):
        self.value = ""

    def set(self, value):
        self.value = value


def build_v5_5_1_tree():
    tree = make_objective_tree(label="V5.5.1 Operator Map Demo")

    root = tree.add_root_node(
        label="Build an AI Writing System",
        objective_field_ref="field_root",
        description="Top-level system objective.",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    content = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Content Generation",
        objective_field_ref="field_content_generation",
        description="Content generation workstream.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    architecture = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="System Architecture",
        objective_field_ref="field_system_architecture",
        description="System architecture workstream.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    agent_orchestration = tree.add_child_node(
        parent_objective_node_id=architecture.objective_node_id,
        label="Agent Orchestration",
        objective_field_ref="field_agent_orchestration",
        description="Agent orchestration child objective.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    runtime_execution = tree.add_child_node(
        parent_objective_node_id=architecture.objective_node_id,
        label="Runtime & Execution",
        objective_field_ref="field_runtime_execution",
        description="Runtime execution child objective.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    leaf = tree.add_child_node(
        parent_objective_node_id=agent_orchestration.objective_node_id,
        label="Implement Orchestration Loop",
        objective_field_ref="field_orchestration_loop",
        description="Display-only bounded leaf candidate.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    return tree, root, content, architecture, agent_orchestration, runtime_execution, leaf


def make_shell_stub(*, tree, selected_objective_node_id):
    shell = SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        objective_tree_selection_message="V5.5.1 operator map fixture.",
        objective_tree_visual_skeleton_text=FakeTextWidget(),
        objective_tree_visual_debug_text=FakeTextWidget(),
        objective_tree_visual_skeleton_node_tag_map={},
        objective_tree_main_view_text=None,
        objective_tree_main_view_node_tag_map={},
        objective_tree_main_view_scroll_target_node_id=None,
        objective_tree_selected_detail_text=None,
        objective_tree_workflow_state_text=None,
        parent_orchestration_unit=None,
        latest_decomposition_proposal=None,
        latest_decomposition_proposal_validation=None,
        latest_objective_tree_preview=None,
        latest_objective_tree_preview_message="No ObjectiveTree preview built yet.",
        latest_objective_tree_application_result=None,
        latest_objective_tree_application_message=(
            "No ObjectiveTree preview application has been performed yet."
        ),
        latest_decomposition_parent_approval_result=None,
        latest_objective_tree_linkage_result=None,
        latest_objective_tree_linkage_message=(
            "No ObjectiveTree / ParentOrchestration linkage has been performed yet."
        ),
        latest_selected_node_decomposition_result=None,
        latest_selected_node_decomposition_message=(
            "No selected-node sub-decomposition proposal has been generated yet."
        ),
        drawer_lines=[],
        status_var=FakeStatusVar(),
    )

    def _append_drawer_line(message):
        shell.drawer_lines.append(message)

    def _refresh_objective_tree_inspector_window():
        shell.drawer_lines.append("inspector refreshed")

    def _refresh_objective_hierarchy_window():
        shell.drawer_lines.append("hierarchy refreshed")

    def _refresh_parent_orchestration_window():
        shell.drawer_lines.append("parent refreshed")

    shell._append_drawer_line = _append_drawer_line
    shell._refresh_objective_tree_inspector_window = _refresh_objective_tree_inspector_window
    shell._refresh_objective_hierarchy_window = _refresh_objective_hierarchy_window
    shell._refresh_parent_orchestration_window = _refresh_parent_orchestration_window

    return shell


def test_operator_map_formatter_hides_debug_fields() -> None:
    (
        tree,
        root,
        content,
        architecture,
        agent_orchestration,
        runtime_execution,
        leaf,
    ) = build_v5_5_1_tree()

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=agent_orchestration.objective_node_id,
    )

    text = format_selected_path_operator_map(model)

    assert (
        "PROJECT CRANKSHAFT — SELECTED-PATH OBJECTIVE MAP" in text
        or "PROJECT CRANKSHAFT — SELECTED-PATH CARD MAP" in text
    )
    assert "V5.5.1 Operator Map / Debug Map Split." in text
    assert "FOUR-BAND VISUAL SKELETON" in text

    assert "Build an AI Writing System" in text
    assert "System Architecture" in text
    assert "Agent Orchestration" in text
    assert "Implement Orchestration Loop" in text

    assert "[SELECTED]" in text
    assert "[PATH]" in text
    assert "[OPTION]" in text
    assert "children" in text

    hidden_debug_fields = [
        "RAW MODEL DEBUG",
        "visual_language=",
        "leaf_reason=",
        "leaf_semantics=",
        "leaf_future_notes=",
        "shape=",
        "fill=",
        "emphasis=",
        "compact_id",
        "Selected Node ID:",
        "Root Node ID:",
        "Sync Rule:",
    ]

    for hidden in hidden_debug_fields:
        assert hidden not in text, hidden

    print("PASS: operator_map_formatter_hides_debug_fields")
    print()


def test_ui_primary_visual_surface_uses_operator_map() -> None:
    (
        tree,
        root,
        content,
        architecture,
        agent_orchestration,
        runtime_execution,
        leaf,
    ) = build_v5_5_1_tree()

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=agent_orchestration.objective_node_id,
    )

    CrankshaftUIShell._refresh_objective_tree_visual_skeleton_surface(shell)

    text = shell.objective_tree_visual_skeleton_text.content

    assert (
        "PROJECT CRANKSHAFT — SELECTED-PATH OBJECTIVE MAP" in text
        or "PROJECT CRANKSHAFT — SELECTED-PATH CARD MAP" in text
    )
    assert "V5.5.1 Operator Map / Debug Map Split." in text
    assert "Agent Orchestration" in text
    assert "Implement Orchestration Loop" in text

    assert "RAW MODEL DEBUG" not in text
    assert "leaf_reason=" not in text
    assert "visual_language=" not in text

    assert shell.objective_tree_visual_skeleton_node_tag_map
    assert "normal" in shell.objective_tree_visual_skeleton_text.state_log
    assert "disabled" in shell.objective_tree_visual_skeleton_text.state_log

    print("PASS: ui_primary_visual_surface_uses_operator_map")
    print()


def test_ui_debug_map_preserves_dense_v5_4_report() -> None:
    (
        tree,
        root,
        content,
        architecture,
        agent_orchestration,
        runtime_execution,
        leaf,
    ) = build_v5_5_1_tree()

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=agent_orchestration.objective_node_id,
    )

    CrankshaftUIShell._refresh_objective_tree_visual_debug_surface(shell)

    text = shell.objective_tree_visual_debug_text.content

    assert "PROJECT CRANKSHAFT — SELECTED-PATH OBJECTIVE MAP" in text
    assert "V5.4.2 Four-Band Visual Skeleton Surface." in text
    assert "RAW MODEL DEBUG" in text
    assert "visual_language=" in text
    assert "leaf_reason=" in text

    print("PASS: ui_debug_map_preserves_dense_v5_4_report")
    print()


def test_center_map_source_declares_operator_and_debug_tabs() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_center_map)

    assert "V5.5.1 Operator Map vs Debug Map Split" in source
    assert (
        'text="Selected-Path Map"' in source
        or 'text="Objective Agent Map"' in source
    )
    assert 'text="Debug Map"' in source
    assert 'text="ObjectiveTree"' in source
    assert 'text="Legacy Triad Map"' in source
    assert "objective_tree_visual_debug_text" in source
    assert "self.objective_tree_center_notebook.select(visual_skeleton_tab)" in source

    print("PASS: center_map_source_declares_operator_and_debug_tabs")
    print()


def test_v5_5_1_preserves_no_mutation_no_runtime_boundary() -> None:
    methods = [
        format_selected_path_operator_map,
        CrankshaftUIShell._format_objective_tree_operator_map_surface,
        CrankshaftUIShell._refresh_objective_tree_visual_skeleton_surface,
        CrankshaftUIShell._refresh_objective_tree_visual_debug_surface,
        CrankshaftUIShell._build_center_map,
    ]

    combined = "\n".join(inspect.getsource(method) for method in methods)

    forbidden_calls = [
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

    print("PASS: v5_5_1_preserves_no_mutation_no_runtime_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.5.1 OPERATOR MAP VS DEBUG MAP SPLIT TESTS")
    print("=" * 80)
    print()

    test_operator_map_formatter_hides_debug_fields()
    test_ui_primary_visual_surface_uses_operator_map()
    test_ui_debug_map_preserves_dense_v5_4_report()
    test_center_map_source_declares_operator_and_debug_tabs()
    test_v5_5_1_preserves_no_mutation_no_runtime_boundary()

    print("=" * 80)
    print("ALL V5.5.1 OPERATOR MAP VS DEBUG MAP SPLIT TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()