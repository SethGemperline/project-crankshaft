from __future__ import annotations

import tempfile
import uuid
from dataclasses import dataclass, field
from pathlib import Path

from crankshaft_trunk_store import Commitment, TrunkStore
from crankshaft_ui import _build_v7_8_synthesis_packet_from_store


@dataclass
class FakeNode:
    objective_node_id: str
    label: str
    parent_objective_node_id: str = ""
    child_objective_node_ids: list[str] = field(default_factory=list)


@dataclass
class FakeTree:
    root_objective_node_id: str
    nodes_by_id: dict[str, FakeNode]


def _commitment(
    *,
    node_key: str,
    text: str,
    cycle: int = 0,
    superseded_by: str | None = None,
) -> Commitment:
    return Commitment(
        commitment_id=f"commitment_{node_key}_{cycle}_{uuid.uuid4().hex[:8]}",
        text=text,
        node_key=node_key,
        depth=2,
        cycle=cycle,
        type_tag="reasoning",
        superseded_by=superseded_by,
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
    isolated = FakeNode(
        objective_node_id="isolated",
        label="Isolated",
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
            "isolated": isolated,
        },
    )

    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "v7_8_synthesis_packet.db"
        store = TrunkStore(db_path)

        try:
            store.write_commitment(
                _commitment(
                    node_key="child_a1",
                    text="OLD child A1 reasoning that should be replaced by latest.",
                    cycle=0,
                )
            )
            store.write_commitment(
                _commitment(
                    node_key="child_a1",
                    text="LATEST child A1 full-fidelity reasoning.",
                    cycle=2,
                )
            )
            store.write_commitment(
                _commitment(
                    node_key="child_a2",
                    text="SUPERSEDED child A2 reasoning that must not appear.",
                    cycle=9,
                    superseded_by="replacement_commitment",
                )
            )
            store.write_commitment(
                _commitment(
                    node_key="child_a2",
                    text="ACTIVE child A2 full-fidelity reasoning.",
                    cycle=1,
                )
            )
            store.write_commitment(
                _commitment(
                    node_key="parent_b",
                    text="Sibling Parent B established reasoning.",
                    cycle=3,
                )
            )

            # Out-of-scope records that must not leak.
            store.write_commitment(
                _commitment(
                    node_key="parent_a",
                    text="SELF reasoning must not appear.",
                    cycle=4,
                )
            )
            store.write_commitment(
                _commitment(
                    node_key="child_b1",
                    text="Sibling child reasoning must not appear.",
                    cycle=5,
                )
            )
            store.write_commitment(
                _commitment(
                    node_key="root",
                    text="Grandparent reasoning must not appear.",
                    cycle=6,
                )
            )

            packet = _build_v7_8_synthesis_packet_from_store(
                trunk_store=store,
                node=parent_a,
                tree=tree,
            )

            assert packet["v7_8_synthesis_packet"] is True
            assert packet["query_node_key"] == "parent_a"
            assert packet["failure"] is False
            assert packet["scope_node_keys"] == [
                "child_a1",
                "child_a2",
                "parent_b",
            ]
            assert packet["children_count"] == 2
            assert packet["siblings_count"] == 1
            assert packet["commitment_count"] == 3

            child_records = packet["children_commitments"]
            sibling_records = packet["sibling_commitments"]

            child_texts = {
                record["node_key"]: record["text"]
                for record in child_records
            }
            sibling_texts = {
                record["node_key"]: record["text"]
                for record in sibling_records
            }

            assert child_texts == {
                "child_a1": "LATEST child A1 full-fidelity reasoning.",
                "child_a2": "ACTIVE child A2 full-fidelity reasoning.",
            }
            assert sibling_texts == {
                "parent_b": "Sibling Parent B established reasoning.",
            }

            all_text = "\n".join(
                [
                    *(record["text"] for record in child_records),
                    *(record["text"] for record in sibling_records),
                ]
            )

            assert "OLD child A1" not in all_text
            assert "SUPERSEDED child A2" not in all_text
            assert "SELF reasoning" not in all_text
            assert "Sibling child reasoning" not in all_text
            assert "Grandparent reasoning" not in all_text

            isolated_packet = _build_v7_8_synthesis_packet_from_store(
                trunk_store=store,
                node=isolated,
                tree=tree,
            )

            assert isolated_packet["v7_8_synthesis_packet"] is True
            assert isolated_packet["query_node_key"] == "isolated"
            assert isolated_packet["scope_node_keys"] == []
            assert isolated_packet["children_count"] == 0
            assert isolated_packet["siblings_count"] == 0
            assert isolated_packet["commitment_count"] == 0
            assert isolated_packet["skipped_reason"] == "empty_chainmail_scope"
            assert isolated_packet["failure"] is False
        finally:
            store.close()


if __name__ == "__main__":
    run_smoke()
    print("PASS: v7_8_synthesis_packet_smoke")