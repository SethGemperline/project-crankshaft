from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from crankshaft_canopy_assembly import (
    assemble_canopy_artifact,
    strip_internal_identifiers_for_export,
)
from crankshaft_canopy_tree import CanopyTree
from crankshaft_trunk_store import Commitment, TrunkStore
from objective_agent_runtime_scanner import (
    V7_12_LAST_ROUTED_GLOBAL_STEP_METADATA_KEY,
    V8_9_ROUTING_AGE_ORIGIN_GLOBAL_STEP_METADATA_KEY,
    V8_9_ROUTING_AGED_PRIORITY_CEILING,
    V8_9_ROUTING_AGING_ESCALATION_THRESHOLD_STEPS,
    _v6_22_order_child_nodes_for_routing,
)
from objective_tree import (
    BRANCH_COMPLETION_STATE_ACTIVE,
    BRANCH_COMPLETION_STATE_CONTRIBUTED,
    BRANCH_COMPLETION_STATE_KEY,
    BRANCH_COMPLETION_STATE_SEEDED,
)


@dataclass
class SmokeNode:
    objective_node_id: str
    label: str
    description: str = ""
    parent_objective_node_id: str = ""
    depth: int = 0
    child_objective_node_ids: list[str] = field(
        default_factory=list
    )
    metadata: dict[str, Any] = field(
        default_factory=dict
    )


@dataclass
class SmokeTree:
    nodes_by_id: dict[str, SmokeNode]
    root_objective_node_id: str = "root"


def _make_node(
    *,
    node_id: str,
    label: str,
    state: str,
    depth: int = 1,
    child_ids: list[str] | None = None,
    creation_step: int | None = None,
    last_routed_step: int | None = None,
) -> SmokeNode:
    metadata: dict[str, Any] = {
        BRANCH_COMPLETION_STATE_KEY: state,
    }

    if creation_step is not None:
        metadata[
            V8_9_ROUTING_AGE_ORIGIN_GLOBAL_STEP_METADATA_KEY
        ] = creation_step

    if last_routed_step is not None:
        metadata[
            V7_12_LAST_ROUTED_GLOBAL_STEP_METADATA_KEY
        ] = last_routed_step

    return SmokeNode(
        objective_node_id=node_id,
        label=label,
        depth=depth,
        child_objective_node_ids=list(
            child_ids or []
        ),
        metadata=metadata,
    )


def _record_for_node(
    records: list[dict[str, Any]],
    node_id: str,
) -> dict[str, Any]:
    return next(
        record
        for record in records
        if record.get("node_id") == node_id
    )


def test_stale_deep_node_ages_above_contributed_rotation(
) -> None:
    threshold = (
        V8_9_ROUTING_AGING_ESCALATION_THRESHOLD_STEPS
    )

    shallow_contributed = _make_node(
        node_id="shallow_contributed",
        label="Shallow Contributed",
        state=BRANCH_COMPLETION_STATE_CONTRIBUTED,
        depth=2,
        last_routed_step=threshold - 1,
    )
    deep_seeded = _make_node(
        node_id="deep_seeded",
        label="Deep Seeded",
        state=BRANCH_COMPLETION_STATE_SEEDED,
        depth=4,
        creation_step=0,
    )
    tree = SmokeTree(
        nodes_by_id={
            shallow_contributed.objective_node_id: (
                shallow_contributed
            ),
            deep_seeded.objective_node_id: deep_seeded,
        }
    )

    before_order, before_records, _ = (
        _v6_22_order_child_nodes_for_routing(
            child_nodes=[
                shallow_contributed,
                deep_seeded,
            ],
            objective_tree=tree,
            current_global_step_count=threshold,
        )
    )

    assert before_order[0] is shallow_contributed

    deep_before = _record_for_node(
        before_records,
        deep_seeded.objective_node_id,
    )

    assert (
        deep_before["v8_9_routing_wait_steps"]
        == threshold
    )
    assert (
        deep_before["v8_9_routing_aging_applied"]
        is False
    )
    assert deep_before["routing_priority_rank"] == 4

    after_order, after_records, reordered = (
        _v6_22_order_child_nodes_for_routing(
            child_nodes=[
                shallow_contributed,
                deep_seeded,
            ],
            objective_tree=tree,
            current_global_step_count=(
                threshold + 1
            ),
        )
    )

    assert after_order[0] is deep_seeded
    assert reordered is True

    deep_after = _record_for_node(
        after_records,
        deep_seeded.objective_node_id,
    )

    assert (
        deep_after["v8_9_routing_wait_steps"]
        == threshold + 1
    )
    assert (
        deep_after["v8_9_routing_aging_applied"]
        is True
    )
    assert (
        deep_after[
            "v8_9_base_routing_priority_rank"
        ]
        == 4
    )
    assert (
        deep_after[
            "v8_9_effective_routing_priority_rank"
        ]
        == V8_9_ROUTING_AGED_PRIORITY_CEILING
    )
    assert (
        deep_after["routing_priority_rank"]
        == V8_9_ROUTING_AGED_PRIORITY_CEILING
    )
    assert (
        deep_after["routing_priority_label"]
        == "aged_seeded"
    )


def test_active_and_pending_depth_remain_above_aged_work(
) -> None:
    current_step = (
        V8_9_ROUTING_AGING_ESCALATION_THRESHOLD_STEPS
        + 100
    )

    active = _make_node(
        node_id="active",
        label="Active",
        state=BRANCH_COMPLETION_STATE_ACTIVE,
        last_routed_step=current_step - 1,
    )
    pending_child = _make_node(
        node_id="pending_child",
        label="Pending Child",
        state=BRANCH_COMPLETION_STATE_SEEDED,
        depth=3,
        creation_step=current_step - 2,
    )
    pending_depth = _make_node(
        node_id="pending_depth",
        label="Pending Depth",
        state=BRANCH_COMPLETION_STATE_CONTRIBUTED,
        depth=2,
        child_ids=[
            pending_child.objective_node_id
        ],
        last_routed_step=current_step - 1,
    )
    aged_contributed = _make_node(
        node_id="aged_contributed",
        label="Aged Contributed",
        state=BRANCH_COMPLETION_STATE_CONTRIBUTED,
        depth=4,
        last_routed_step=0,
    )
    tree = SmokeTree(
        nodes_by_id={
            active.objective_node_id: active,
            pending_depth.objective_node_id: (
                pending_depth
            ),
            pending_child.objective_node_id: (
                pending_child
            ),
            aged_contributed.objective_node_id: (
                aged_contributed
            ),
        }
    )

    ordered, records, _ = (
        _v6_22_order_child_nodes_for_routing(
            child_nodes=[
                aged_contributed,
                pending_depth,
                active,
            ],
            objective_tree=tree,
            current_global_step_count=current_step,
        )
    )

    assert [
        node.objective_node_id
        for node in ordered
    ] == [
        "active",
        "pending_depth",
        "aged_contributed",
    ]

    active_record = _record_for_node(
        records,
        "active",
    )
    pending_record = _record_for_node(
        records,
        "pending_depth",
    )
    aged_record = _record_for_node(
        records,
        "aged_contributed",
    )

    assert active_record["routing_priority_rank"] == 1
    assert (
        active_record["v8_9_routing_aging_applied"]
        is False
    )

    assert pending_record["routing_priority_rank"] == 2
    assert (
        pending_record["routing_priority_label"]
        == "pending_depth"
    )
    assert (
        pending_record["v8_9_routing_aging_applied"]
        is False
    )

    assert (
        aged_record["v8_9_routing_aging_applied"]
        is True
    )
    assert aged_record["routing_priority_rank"] == 3


def test_export_strips_only_known_internal_identifiers(
) -> None:
    raw_text = (
        "The technician opened canopy_node_deadbeef "
        "and checked objective_node_a1b2c3. "
        "The log showed commitment_id: abcdef123456. "
        "Later, canopy_node_deadbeef appeared again."
    )

    cleaned_text, matches = (
        strip_internal_identifiers_for_export(
            raw_text
        )
    )

    assert matches == [
        "canopy_node_deadbeef",
        "objective_node_a1b2c3",
        "commitment_id: abcdef123456",
    ]
    assert "canopy_node_deadbeef" not in cleaned_text
    assert "objective_node_a1b2c3" not in cleaned_text
    assert "commitment_id:" not in cleaned_text

    clean_text = (
        "Professor Xiǎolóng entered the "
        "Bibliothèque d'Aetheris."
    )
    unchanged_text, clean_matches = (
        strip_internal_identifiers_for_export(
            clean_text
        )
    )

    assert unchanged_text == clean_text
    assert clean_matches == []


def _build_single_leaf_canopy(
) -> tuple[CanopyTree, Any]:
    tree = CanopyTree(
        tree_id="v8_9_export_only_canopy"
    )
    act = tree.add_node(
        node_id="act_1",
        label="Installation",
        unit_type="act",
        sequence_index=1,
    )
    leaf = tree.add_node(
        node_id="section_0",
        label="Cable Test",
        unit_type="section",
        parent_id=act.node_id,
        sequence_index=1,
    )

    return tree, leaf


def test_stripping_does_not_edit_raw_assembly_or_commitment(
) -> None:
    tree, leaf = _build_single_leaf_canopy()
    raw_prose = (
        "Gary checked canopy_node_deadbeef "
        "before testing the router."
    )

    with TemporaryDirectory() as temp_dir:
        store = TrunkStore(
            Path(temp_dir)
            / "v8_9_export_only.db"
        )
        store.write_commitment(
            Commitment(
                commitment_id=(
                    "v8_9_raw_canopy_commitment"
                ),
                text=raw_prose,
                node_key=leaf.node_id,
                depth=2,
                cycle=1,
                type_tag="canopy_prose",
                global_sequence_index=0,
                embedding=None,
            )
        )

        raw_artifact = assemble_canopy_artifact(
            store,
            tree,
        )
        exported_copy, matches = (
            strip_internal_identifiers_for_export(
                raw_artifact
            )
        )

        assert (
            "canopy_node_deadbeef"
            in raw_artifact
        )
        assert (
            "canopy_node_deadbeef"
            not in exported_copy
        )
        assert matches == [
            "canopy_node_deadbeef"
        ]

        stored_after = store.read_by_node_key(
            leaf.node_id
        )

        assert len(stored_after) == 1
        assert stored_after[0].text == raw_prose
        assert (
            "canopy_node_deadbeef"
            in stored_after[0].text
        )

        store.close()


def test_raw_assembly_remains_unmodified_and_ui_logs_redaction(
) -> None:
    assembly_source = Path(
        "crankshaft_canopy_assembly.py"
    ).read_text(encoding="utf-8")

    assembly_function_start = (
        assembly_source.index(
            "def assemble_canopy_artifact("
        )
    )
    raw_assembly_function = assembly_source[
        assembly_function_start:
    ]

    assert (
        "strip_internal_identifiers_for_export("
        not in raw_assembly_function
    )
    assert (
        "detect_internal_identifier_leak("
        not in raw_assembly_function
    )
    assert "write_commitment(" not in assembly_source

    ui_source = Path(
        "crankshaft_ui.py"
    ).read_text(encoding="utf-8")

    handler_start = ui_source.index(
        "    def handle_export_assembled_artifact_requested("
    )
    handler_end = ui_source.index(
        "    def _v8_8_reasoning_anchor_status_report(",
        handler_start,
    )
    export_handler = ui_source[
        handler_start:handler_end
    ]

    assert (
        "raw_artifact_text = "
        "assemble_canopy_artifact("
        in export_handler
    )
    assert (
        "strip_internal_identifiers_for_export("
        in export_handler
    )
    assert (
        "output_path.write_text("
        in export_handler
    )
    assert (
        '"v8_9_internal_identifier_matches"'
        in export_handler
    )
    assert (
        '"v8_9_internal_identifier_strip_records"'
        in export_handler
    )
    assert (
        '"v8_9_internal_identifiers_removed"'
        in export_handler
    )
    assert (
        '"v8_9_stored_commitments_edited": False'
        in export_handler
    )
    assert (
        '"writes_trunk_store": False'
        in export_handler
    )
    assert (
        "self.latest_v8_4_assembly_result = result"
        in export_handler
    )


def run_all() -> None:
    test_stale_deep_node_ages_above_contributed_rotation()
    test_active_and_pending_depth_remain_above_aged_work()
    test_export_strips_only_known_internal_identifiers()
    test_stripping_does_not_edit_raw_assembly_or_commitment()
    test_raw_assembly_remains_unmodified_and_ui_logs_redaction()

    print(
        "PASS: "
        "v8_9_deep_pending_routing_aging_"
        "and_export_stripping_smoke"
    )


if __name__ == "__main__":
    run_all()