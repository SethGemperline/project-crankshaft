from __future__ import annotations

import json
import tempfile
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from types import MethodType
from typing import Any

import crankshaft_ui
from crankshaft_ui import (
    CrankshaftMainWindow,
    V7_13_BRANCH_WIDTH_CAP,
)
from objective_tree import (
    BRANCH_COMPLETION_STATE_CONTRIBUTED,
    BRANCH_COMPLETION_STATE_KEY,
)


@dataclass
class SyntheticNode:
    objective_node_id: str
    label: str
    description: str = ""
    depth: int = 0
    parent_objective_node_id: str = ""
    child_objective_node_ids: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


class SyntheticTree:
    def __init__(self) -> None:
        self.nodes_by_id: dict[str, SyntheticNode] = {}
        self.created_counter = 0

    def add_node(self, node: SyntheticNode) -> SyntheticNode:
        self.nodes_by_id[node.objective_node_id] = node
        return node

    def add_child_node(
        self,
        *,
        parent_objective_node_id: str,
        label: str,
        description: str,
        status: str,
        created_by: str,
        notes: str,
        metadata: dict[str, Any],
    ) -> SyntheticNode:
        self.created_counter += 1
        node_id = f"created_{self.created_counter}"
        parent = self.nodes_by_id[parent_objective_node_id]

        child = SyntheticNode(
            objective_node_id=node_id,
            label=label,
            description=description,
            depth=int(parent.depth or 0) + 1,
            parent_objective_node_id=parent_objective_node_id,
            child_objective_node_ids=[],
            metadata=dict(metadata or {}),
        )
        self.nodes_by_id[node_id] = child
        parent.child_objective_node_ids.append(node_id)
        return child


class SyntheticMapPanel:
    def __init__(self, tree: SyntheticTree) -> None:
        self.tree = tree
        self.selected_node_id = ""


class SyntheticSeedWindow:
    def __init__(self, tree: SyntheticTree, story_root: SyntheticNode) -> None:
        self.map_panel = SyntheticMapPanel(tree)
        self.story_root = story_root

        self._apply_seed_conductor_payload = MethodType(
            CrankshaftMainWindow._apply_seed_conductor_payload,
            self,
        )
        self._v6_22_node_metadata_ref = MethodType(
            CrankshaftMainWindow._v6_22_node_metadata_ref,
            self,
        )
        self._v6_22_node_child_ids = MethodType(
            CrankshaftMainWindow._v6_22_node_child_ids,
            self,
        )
        self._v6_22_node_completion_state = MethodType(
            CrankshaftMainWindow._v6_22_node_completion_state,
            self,
        )
        self._v7_15_branch_recursive_pending_depth_report = MethodType(
            CrankshaftMainWindow._v7_15_branch_recursive_pending_depth_report,
            self,
        )
        self._v8_1_3_6_descendant_normalized_labels = MethodType(
            CrankshaftMainWindow._v8_1_3_6_descendant_normalized_labels,
            self,
        )

    def _v6_18_reasoning_root_node(self) -> SyntheticNode:
        return self.story_root

    def _v6_19_story_outline_child_nodes(
        self,
        story_outline_node: SyntheticNode,
    ) -> list[SyntheticNode]:
        return [
            self.map_panel.tree.nodes_by_id[child_id]
            for child_id in list(story_outline_node.child_objective_node_ids or [])
            if child_id in self.map_panel.tree.nodes_by_id
        ]


class SyntheticStatusBar:
    def __init__(self) -> None:
        self.ready_messages: list[str] = []
        self.blocked_messages: list[str] = []

    def show_ready(self, message: str) -> None:
        self.ready_messages.append(message)

    def show_blocked(self, message: str) -> None:
        self.blocked_messages.append(message)


@dataclass
class FakeSaveResult:
    saved: bool
    output_path: str
    json_output_path: str
    zip_output_path: str = ""
    blocking_flags: list[str] = field(default_factory=list)


class SyntheticZipWindow:
    def __init__(self, json_path: Path) -> None:
        self.latest_corpse_json_path = str(json_path)
        self.latest_corpse_zip_path = str(json_path.with_suffix(".zip"))
        self.latest_run_capture_save_result = None
        self.status_bar = SyntheticStatusBar()
        self.packet_counter = 0

        self.handle_export_corpse_zip_requested = MethodType(
            CrankshaftMainWindow.handle_export_corpse_zip_requested,
            self,
        )
        self._v7_14_zip_json_file = MethodType(
            CrankshaftMainWindow._v7_14_zip_json_file,
            self,
        )

    def _build_current_run_capture_packet(self) -> dict[str, Any]:
        self.packet_counter += 1
        return {
            "fresh_packet_counter": self.packet_counter,
            "current_state_marker": "fresh_current_state",
        }

    def _v7_14_remember_corpse_save_result(self, result: Any) -> None:
        self.latest_corpse_json_path = str(result.json_output_path)
        self.latest_corpse_zip_path = str(result.zip_output_path or "")


def _make_story_tree() -> tuple[SyntheticTree, SyntheticNode, SyntheticNode]:
    tree = SyntheticTree()

    seed = tree.add_node(
        SyntheticNode(
            objective_node_id="seed",
            label="Seed",
            depth=0,
        )
    )
    story_root = tree.add_node(
        SyntheticNode(
            objective_node_id="story_root",
            label="Hidden Magical School Short Story",
            depth=1,
            parent_objective_node_id=seed.objective_node_id,
            child_objective_node_ids=["branch_magic"],
        )
    )
    branch = tree.add_node(
        SyntheticNode(
            objective_node_id="branch_magic",
            label="MAGIC_LIMITATIONS",
            depth=2,
            parent_objective_node_id=story_root.objective_node_id,
            metadata={
                BRANCH_COMPLETION_STATE_KEY: BRANCH_COMPLETION_STATE_CONTRIBUTED,
            },
        )
    )

    return tree, story_root, branch


def _add_existing_children(
    tree: SyntheticTree,
    parent: SyntheticNode,
    count: int,
    *,
    prefix: str,
) -> None:
    for index in range(1, count + 1):
        child_id = f"{prefix}_{index}"
        child = SyntheticNode(
            objective_node_id=child_id,
            label=f"{prefix.upper()}_{index}",
            depth=int(parent.depth or 0) + 1,
            parent_objective_node_id=parent.objective_node_id,
            metadata={
                BRANCH_COMPLETION_STATE_KEY: BRANCH_COMPLETION_STATE_CONTRIBUTED,
            },
        )
        tree.add_node(child)
        parent.child_objective_node_ids.append(child_id)


def _max_direct_child_count(tree: SyntheticTree) -> int:
    return max(
        len(list(node.child_objective_node_ids or []))
        for node in tree.nodes_by_id.values()
    )


def test_subdivide_target_child_width_cap_blocks_before_apply() -> None:
    tree, story_root, branch = _make_story_tree()

    target_child = SyntheticNode(
        objective_node_id="target_child",
        label="TARGET_CHILD",
        depth=3,
        parent_objective_node_id=branch.objective_node_id,
        metadata={
            BRANCH_COMPLETION_STATE_KEY: BRANCH_COMPLETION_STATE_CONTRIBUTED,
        },
    )
    tree.add_node(target_child)
    branch.child_objective_node_ids.append(target_child.objective_node_id)
    _add_existing_children(tree, target_child, 5, prefix="existing")

    window = SyntheticSeedWindow(tree, story_root)

    payload = {
        "v7_11_weigh_outcome": "SUBDIVIDE_EXISTING_CHILD",
        "target_branch": "MAGIC_LIMITATIONS",
        "target_child": "TARGET_CHILD",
        "proposed_children": [
            {
                "label": "New Child One",
                "purpose": "First new child.",
            },
            {
                "label": "New Child Two",
                "purpose": "Second new child.",
            },
        ],
        "parse_result": {},
    }

    added_count = window._apply_seed_conductor_payload(payload)

    assert added_count == 0
    assert payload["v7_11_apply_blocking_flags"] == [
        "v7_13_subdivide_blocked_target_child_width_saturated"
    ]
    assert payload["v7_13_subdivide_distinct_new_child_count"] == 2
    assert payload["v7_13_subdivide_projected_direct_child_count"] == 7
    assert len(target_child.child_objective_node_ids) == 5
    assert _max_direct_child_count(tree) <= V7_13_BRANCH_WIDTH_CAP


def test_widen_width_cap_behavior_stays_unchanged() -> None:
    tree, story_root, branch = _make_story_tree()
    _add_existing_children(tree, branch, 5, prefix="existing")
    window = SyntheticSeedWindow(tree, story_root)

    payload = {
        "v7_11_weigh_outcome": "WIDEN",
        "target_branch": "MAGIC_LIMITATIONS",
        "target_child": "NONE",
        "proposed_children": [
            {
                "label": "New Child One",
                "purpose": "First new child.",
            },
            {
                "label": "New Child Two",
                "purpose": "Second new child.",
            },
        ],
        "parse_result": {},
    }

    added_count = window._apply_seed_conductor_payload(payload)

    assert added_count == 0
    assert payload["v7_11_apply_blocking_flags"] == [
        "v7_13_widen_blocked_branch_width_saturated"
    ]
    assert payload["v7_13_widen_distinct_new_child_count"] == 2
    assert payload["v7_13_widen_projected_direct_child_count"] == 7
    assert len(branch.child_objective_node_ids) == 5
    assert _max_direct_child_count(tree) <= V7_13_BRANCH_WIDTH_CAP


def test_export_zip_writes_fresh_json_before_zipping() -> None:
    original_save = crankshaft_ui.save_crankshaft_run_capture_json

    with tempfile.TemporaryDirectory() as temp_dir:
        json_path = Path(temp_dir) / "stale_capture.json"
        zip_path = json_path.with_suffix(".zip")

        json_path.write_text(
            json.dumps({"current_state_marker": "stale_old_state"}),
            encoding="utf-8",
        )

        with zipfile.ZipFile(zip_path, mode="w") as zip_archive:
            zip_archive.writestr(
                json_path.name,
                json.dumps({"current_state_marker": "stale_old_state"}),
            )

        save_calls: list[dict[str, Any]] = []

        def fake_save_crankshaft_run_capture_json(*, packet: Any) -> FakeSaveResult:
            save_calls.append(dict(packet))
            json_path.write_text(json.dumps(packet), encoding="utf-8")
            return FakeSaveResult(
                saved=True,
                output_path=str(json_path),
                json_output_path=str(json_path),
                zip_output_path=str(zip_path),
            )

        crankshaft_ui.save_crankshaft_run_capture_json = (
            fake_save_crankshaft_run_capture_json
        )

        try:
            window = SyntheticZipWindow(json_path)
            window.handle_export_corpse_zip_requested()
        finally:
            crankshaft_ui.save_crankshaft_run_capture_json = original_save

        assert len(save_calls) == 1
        assert save_calls[0]["current_state_marker"] == "fresh_current_state"
        assert json.loads(json_path.read_text(encoding="utf-8"))[
            "current_state_marker"
        ] == "fresh_current_state"

        with zipfile.ZipFile(zip_path, mode="r") as zip_archive:
            zipped_payload = json.loads(
                zip_archive.read(json_path.name).decode("utf-8")
            )

        assert zipped_payload["current_state_marker"] == "fresh_current_state"
        assert "fresh capture" in window.status_bar.ready_messages[-1].lower()
        assert not window.status_bar.blocked_messages


def run_all() -> None:
    test_subdivide_target_child_width_cap_blocks_before_apply()
    test_widen_width_cap_behavior_stays_unchanged()
    test_export_zip_writes_fresh_json_before_zipping()

    print("PASS: v8_1_3_3_width_cap_and_fresh_zip_smoke")


if __name__ == "__main__":
    run_all()