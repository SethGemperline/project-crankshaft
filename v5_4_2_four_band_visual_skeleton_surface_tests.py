from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_tree import (
    OBJECTIVE_NODE_STATUS_ACTIVE,
    OBJECTIVE_NODE_STATUS_PROPOSED,
    make_objective_tree,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.4.2
# FOUR-BAND VISUAL SKELETON SURFACE TESTS
# ============================================================
#
# Purpose:
# - Add a selected-path visual skeleton surface to ObjectiveTree Mode.
# - Display four bands: Root/Grandparent, Parent/Workstream, Child Objective,
#   Leaf/One-Shot Candidate.
# - Keep text ObjectiveTree and Legacy Triad Map available.
#
# Boundary:
# - UI/display only.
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

    def configure(self, **kwargs):
        if "state" in kwargs:
            self.state_log.append(kwargs["state"])

    def delete(self, start, end):
        self.content = ""

    def insert(self, index, text):
        self.content = text


def build_four_level_tree():
    tree = make_objective_tree(label="V5.4.2 Visual Skeleton UI Demo")

    root = tree.add_root_node(
        label="Root Visual Demo Objective",
        objective_field_ref="field_root",
        description="Top-level project frame.",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    workstream = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Museum Layout Workstream",
        objective_field_ref="field_workstream",
        description="Primary workstream.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    child = tree.add_child_node(
        parent_objective_node_id=workstream.objective_node_id,
        label="Visitor Flow Child Objective",
        objective_field_ref="field_child",
        description="Child objective.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    leaf = tree.add_child_node(
        parent_objective_node_id=child.objective_node_id,
        label="Entrance Signage Leaf Candidate",
        objective_field_ref="field_leaf",
        description="Leaf-style bounded candidate.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    return tree, root, workstream, child, leaf


def make_shell_stub(*, tree=None, selected_objective_node_id=None, text_widget=None):
    return SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        objective_tree_selection_message="V5.4.2 selected-path map fixture.",
        objective_tree_visual_skeleton_text=text_widget,
        parent_orchestration_unit=None,
        latest_selected_node_decomposition_result=None,
        latest_selected_node_decomposition_message=(
            "No selected-node sub-decomposition proposal has been generated yet."
        ),
        latest_decomposition_parent_approval_result=None,
        latest_objective_tree_linkage_result=None,
    )


def test_center_map_source_adds_selected_path_map_tab_without_removing_existing_tabs() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_center_map)

    # V5.4.2 added the Selected-Path Map tab.
    # V5.5.1 keeps that tab, but splits the display into:
    # - clean operator-facing Selected-Path Map
    # - dense Debug Map preserving the old V5.4 diagnostic report
    assert "V5.5.1 Operator Map vs Debug Map Split" in source
    assert "Selected-Path Map" in source
    assert "objective_tree_visual_skeleton_text" in source
    assert "Refresh Operator Map" in source

    # Dense V5.4 report remains available instead of being deleted.
    assert 'text="Debug Map"' in source
    assert "objective_tree_visual_debug_text" in source
    assert "Refresh Debug Map" in source

    # Existing fallback/legacy tabs remain available.
    assert 'text="ObjectiveTree"' in source
    assert 'text="Legacy Triad Map"' in source

    print("PASS: center_map_source_adds_selected_path_map_tab_without_removing_existing_tabs")
    print()

def test_visual_skeleton_surface_formats_four_bands_for_selected_path() -> None:
    tree, root, workstream, child, leaf = build_four_level_tree()

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=child.objective_node_id,
    )

    text = CrankshaftUIShell._format_objective_tree_visual_skeleton_surface(shell)

    assert "PROJECT CRANKSHAFT — SELECTED-PATH OBJECTIVE MAP" in text
    assert "V5.4.2 Four-Band Visual Skeleton Surface." in text

    assert "ROOT / GRANDPARENT" in text
    assert "PARENT / WORKSTREAM" in text
    assert "CHILD OBJECTIVE" in text
    assert "LEAF / ONE-SHOT CANDIDATE" in text

    assert "Root Visual Demo Objective" in text
    assert "Museum Layout Workstream" in text
    assert "Visitor Flow Child Objective" in text
    assert "Entrance Signage Leaf Candidate" in text

    assert "[SELECTED]" in text
    assert "[PATH]" in text
    assert "[DIRECT CHILD]" in text
    assert "shape=circle" in text
    assert "shape=triangle" in text

    print("PASS: visual_skeleton_surface_formats_four_bands_for_selected_path")
    print()


def test_visual_skeleton_surface_tolerates_empty_lower_bands() -> None:
    tree = make_objective_tree(label="V5.4.2 Empty Lower Band Demo")

    root = tree.add_root_node(
        label="Root Only Objective",
        objective_field_ref="field_root",
        description="Root only.",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=root.objective_node_id,
    )

    text = CrankshaftUIShell._format_objective_tree_visual_skeleton_surface(shell)

    assert "Root Only Objective" in text
    assert "ROOT / GRANDPARENT" in text
    assert "PARENT / WORKSTREAM" in text
    assert "No visible descendants" in text or "- none" in text

    print("PASS: visual_skeleton_surface_tolerates_empty_lower_bands")
    print()


def test_refresh_visual_skeleton_surface_updates_fake_text_widget() -> None:
    tree, root, workstream, child, leaf = build_four_level_tree()
    fake_text = FakeTextWidget()

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=workstream.objective_node_id,
        text_widget=fake_text,
    )

    CrankshaftUIShell._refresh_objective_tree_visual_skeleton_surface(shell)

    assert fake_text.content

    # V5.4.2 originally refreshed the four-band operator surface.
    # V5.6.1 keeps that same primary surface, but renders it as a card map.
    assert (
        "PROJECT CRANKSHAFT — SELECTED-PATH OBJECTIVE MAP" in fake_text.content
        or "PROJECT CRANKSHAFT — SELECTED-PATH CARD MAP" in fake_text.content
    )

    assert "Museum Layout Workstream" in fake_text.content
    assert "FOUR-BAND VISUAL SKELETON" in fake_text.content

    assert "normal" in fake_text.state_log
    assert "disabled" in fake_text.state_log

    print("PASS: refresh_visual_skeleton_surface_updates_fake_text_widget")
    print()


def test_v5_4_2_preserves_display_only_boundary() -> None:
    methods = [
        CrankshaftUIShell._format_objective_tree_visual_skeleton_surface,
        CrankshaftUIShell._refresh_objective_tree_visual_skeleton_surface,
        CrankshaftUIShell._safe_refresh_objective_tree_visual_skeleton_surface,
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
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in combined, forbidden

    print("PASS: v5_4_2_preserves_display_only_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.4.2 FOUR-BAND VISUAL SKELETON SURFACE TESTS")
    print("=" * 80)
    print()

    test_center_map_source_adds_selected_path_map_tab_without_removing_existing_tabs()
    test_visual_skeleton_surface_formats_four_bands_for_selected_path()
    test_visual_skeleton_surface_tolerates_empty_lower_bands()
    test_refresh_visual_skeleton_surface_updates_fake_text_widget()
    test_v5_4_2_preserves_display_only_boundary()

    print("=" * 80)
    print("ALL V5.4.2 FOUR-BAND VISUAL SKELETON SURFACE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()