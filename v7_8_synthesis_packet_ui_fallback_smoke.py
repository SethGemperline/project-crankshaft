from __future__ import annotations

import tempfile
import uuid
from dataclasses import dataclass, field
from pathlib import Path

from crankshaft_trunk_store import Commitment, TrunkStore
from crankshaft_ui import CrankshaftMainWindow


@dataclass
class FakeNode:
    objective_node_id: str
    label: str
    parent_objective_node_id: str = ""
    child_objective_node_ids: list[str] = field(default_factory=list)


@dataclass
class LightweightNode:
    objective_node_id: str
    label: str = ""


@dataclass
class FakeTree:
    root_objective_node_id: str
    nodes_by_id: dict[str, FakeNode]


@dataclass
class FakeMapPanel:
    tree: FakeTree


class FakeWindow:
    _v7_8_chainmail_scope_node_keys = (
        CrankshaftMainWindow._v7_8_chainmail_scope_node_keys
    )
    _build_v7_8_synthesis_packet = (
        CrankshaftMainWindow._build_v7_8_synthesis_packet
    )
    _record_v7_8_synthesis_retrieval_failure = (
        CrankshaftMainWindow._record_v7_8_synthesis_retrieval_failure
    )


def _commitment(
    *,
    node_key: str,
    text: str,
    cycle: int = 0,
) -> Commitment:
    return Commitment(
        commitment_id=f"commitment_{node_key}_{cycle}_{uuid.uuid4().hex[:8]}",
        text=text,
        node_key=node_key,
        depth=2,
        cycle=cycle,
        type_tag="reasoning",
        superseded_by=None,
        embedding=None,
    )


def run_smoke() -> None:
    root = FakeNode(
        objective_node_id="root",
        label="Root",
        child_objective_node_ids=["parent_a", "parent_b"],
    )
    parent_a = FakeNode(
        objective_node_id="parent_a",
        label="Parent A",
        parent_objective_node_id="root",
        child_objective_node_ids=["child_a1", "child_a2"],
    )
    parent_b = FakeNode(
        objective_node_id="parent_b",
        label="Parent B",
        parent_objective_node_id="root",
        child_objective_node_ids=["child_b1"],
    )
    child_a1 = FakeNode(
        objective_node_id="child_a1",
        label="Child A1",
        parent_objective_node_id="parent_a",
    )
    child_a2 = FakeNode(
        objective_node_id="child_a2",
        label="Child A2",
        parent_objective_node_id="parent_a",
    )
    child_b1 = FakeNode(
        objective_node_id="child_b1",
        label="Child B1",
        parent_objective_node_id="parent_b",
    )

    tree = FakeTree(
        root_objective_node_id="root",
        nodes_by_id={
            "root": root,
            "parent_a": parent_a,
            "parent_b": parent_b,
            "child_a1": child_a1,
            "child_a2": child_a2,
            "child_b1": child_b1,
        },
    )

    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "v7_8_ui_fallback.db"
        store = TrunkStore(db_path)

        try:
            store.write_commitment(
                _commitment(
                    node_key="child_a1",
                    text="Child A1 full reasoning.",
                    cycle=1,
                )
            )
            store.write_commitment(
                _commitment(
                    node_key="child_a2",
                    text="Child A2 full reasoning.",
                    cycle=1,
                )
            )
            store.write_commitment(
                _commitment(
                    node_key="parent_b",
                    text="Immediate sibling Parent B reasoning.",
                    cycle=1,
                )
            )
            store.write_commitment(
                _commitment(
                    node_key="child_b1",
                    text="Sibling child must not leak.",
                    cycle=1,
                )
            )
            store.write_commitment(
                _commitment(
                    node_key="root",
                    text="Grandparent must not leak.",
                    cycle=1,
                )
            )
            store.write_commitment(
                _commitment(
                    node_key="parent_a",
                    text="Self must not leak.",
                    cycle=1,
                )
            )

            fake_window = FakeWindow()
            fake_window.map_panel = FakeMapPanel(tree=tree)
            fake_window.trunk_store = store
            fake_window.global_step_count = 77
            fake_window.runtime_cycle_count = 2
            fake_window.v7_8_synthesis_retrieval_failures = []
            fake_window.v7_8_synthesis_retrieval_event_records = []

            lightweight_node = LightweightNode(
                objective_node_id="parent_a",
                label="Parent A lightweight live prompt node",
            )

            packet = fake_window._build_v7_8_synthesis_packet(
                lightweight_node,
                None,
            )

            assert packet["v7_8_synthesis_packet"] is True
            assert packet["query_node_key"] == "parent_a"
            assert packet["failure"] is False
            assert packet["skipped_reason"] == ""
            assert packet["scope_node_keys"] == [
                "child_a1",
                "child_a2",
                "parent_b",
            ]
            assert packet["children_count"] == 2
            assert packet["siblings_count"] == 1
            assert packet["commitment_count"] == 3

            child_texts = {
                record["node_key"]: record["text"]
                for record in packet["children_commitments"]
            }
            sibling_texts = {
                record["node_key"]: record["text"]
                for record in packet["sibling_commitments"]
            }

            assert child_texts == {
                "child_a1": "Child A1 full reasoning.",
                "child_a2": "Child A2 full reasoning.",
            }
            assert sibling_texts == {
                "parent_b": "Immediate sibling Parent B reasoning.",
            }

            all_text = "\n".join(
                [
                    *(record["text"] for record in packet["children_commitments"]),
                    *(record["text"] for record in packet["sibling_commitments"]),
                ]
            )

            assert "Sibling child must not leak" not in all_text
            assert "Grandparent must not leak" not in all_text
            assert "Self must not leak" not in all_text

            assert fake_window.v7_8_synthesis_retrieval_failures == []
            assert len(fake_window.v7_8_synthesis_retrieval_event_records) == 1
            assert (
                fake_window.v7_8_synthesis_retrieval_event_records[0][
                    "commitment_count"
                ]
                == 3
            )
        finally:
            store.close()


if __name__ == "__main__":
    run_smoke()
    print("PASS: v7_8_synthesis_packet_ui_fallback_smoke")