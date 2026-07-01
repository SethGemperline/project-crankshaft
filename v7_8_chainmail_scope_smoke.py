from __future__ import annotations

from dataclasses import dataclass, field

from crankshaft_ui import _v7_8_chainmail_scope_node_keys_for_tree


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

    parent_a_scope = _v7_8_chainmail_scope_node_keys_for_tree(
        node=parent_a,
        tree=tree,
    )

    assert parent_a_scope == {
        "child_a1",
        "child_a2",
        "parent_b",
    }
    assert "child_b1" not in parent_a_scope
    assert "root" not in parent_a_scope
    assert "parent_a" not in parent_a_scope

    root_scope = _v7_8_chainmail_scope_node_keys_for_tree(
        node=root,
        tree=tree,
    )

    assert root_scope == {
        "parent_a",
        "parent_b",
    }
    assert "child_a1" not in root_scope
    assert "child_b1" not in root_scope
    assert "root" not in root_scope

    isolated_scope = _v7_8_chainmail_scope_node_keys_for_tree(
        node=isolated,
        tree=tree,
    )

    assert isolated_scope == set()


if __name__ == "__main__":
    run_smoke()
    print("PASS: v7_8_chainmail_scope_smoke")