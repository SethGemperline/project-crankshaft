from __future__ import annotations

import uuid
from dataclasses import asdict, dataclass, field
from typing import Any, Optional


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


@dataclass
class CanopyNode:
    node_id: str
    label: str
    unit_type: str
    sequence_index: int
    parent_id: Optional[str] = None
    child_ids: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class CanopyTree:
    """
    V8.1 production-side artifact structure tree.

    This is intentionally separate from ObjectiveTree. It owns artifact-order
    structure only and carries sequence_index because the canopy eventually
    flattens into ordered output.
    """

    def __init__(self, tree_id: str = "v8_1_canopy_tree") -> None:
        self.tree_id = _clean_text(tree_id) or "v8_1_canopy_tree"
        self.nodes_by_id: dict[str, CanopyNode] = {}
        self.root_node_ids: list[str] = []

    def add_node(
        self,
        *,
        label: str,
        unit_type: str,
        parent_id: Optional[str] = None,
        sequence_index: Optional[int] = None,
        node_id: Optional[str] = None,
    ) -> CanopyNode:
        clean_label = _clean_text(label)
        clean_unit_type = _clean_text(unit_type).lower()
        clean_parent_id = _clean_text(parent_id) or None
        clean_node_id = _clean_text(node_id) or f"canopy_node_{uuid.uuid4().hex[:12]}"

        if not clean_label:
            raise ValueError("CanopyNode label is required.")

        if not clean_unit_type:
            raise ValueError("CanopyNode unit_type is required.")

        if clean_node_id in self.nodes_by_id:
            raise ValueError(f"Duplicate CanopyNode node_id: {clean_node_id}")

        if clean_parent_id is not None and clean_parent_id not in self.nodes_by_id:
            raise KeyError(f"Missing canopy parent_id: {clean_parent_id}")

        sibling_ids = (
            self.nodes_by_id[clean_parent_id].child_ids
            if clean_parent_id is not None
            else self.root_node_ids
        )
        clean_sequence_index = (
            int(sequence_index)
            if sequence_index is not None
            else len(sibling_ids) + 1
        )

        if clean_sequence_index < 1:
            raise ValueError("CanopyNode sequence_index must be >= 1.")

        for sibling_id in sibling_ids:
            sibling = self.nodes_by_id.get(sibling_id)
            if sibling is not None and sibling.sequence_index == clean_sequence_index:
                raise ValueError(
                    "Duplicate CanopyNode sequence_index "
                    f"{clean_sequence_index} under parent {clean_parent_id or '[root]'}"
                )

        node = CanopyNode(
            node_id=clean_node_id,
            label=clean_label,
            unit_type=clean_unit_type,
            sequence_index=clean_sequence_index,
            parent_id=clean_parent_id,
            child_ids=[],
        )
        self.nodes_by_id[node.node_id] = node

        if clean_parent_id is None:
            self.root_node_ids.append(node.node_id)
        else:
            self.nodes_by_id[clean_parent_id].child_ids.append(node.node_id)

        return node

    def get_node(self, node_id: str) -> Optional[CanopyNode]:
        return self.nodes_by_id.get(_clean_text(node_id))

    def children_of(self, node_id: Optional[str]) -> list[CanopyNode]:
        clean_node_id = _clean_text(node_id) or None

        if clean_node_id is None:
            child_ids = list(self.root_node_ids)
        else:
            node = self.get_node(clean_node_id)
            if node is None:
                raise KeyError(f"Missing canopy node_id: {clean_node_id}")
            child_ids = list(node.child_ids)

        children = [self.nodes_by_id[child_id] for child_id in child_ids]
        children.sort(
            key=lambda child: (
                int(child.sequence_index or 0),
                child.label,
                child.node_id,
            )
        )
        return children

    def node_count(self) -> int:
        return len(self.nodes_by_id)

    def to_dict(self) -> dict[str, Any]:
        return {
            "tree_id": self.tree_id,
            "node_count": self.node_count(),
            "root_node_ids": list(self.root_node_ids),
            "nodes_by_id": {
                node_id: node.to_dict()
                for node_id, node in sorted(self.nodes_by_id.items())
            },
        }

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "CanopyTree":
        tree = cls(tree_id=_clean_text(payload.get("tree_id", "")))
        raw_nodes = payload.get("nodes_by_id", {}) or {}

        if not isinstance(raw_nodes, dict):
            raise ValueError("CanopyTree payload nodes_by_id must be a dictionary.")

        for node_id, raw_node in raw_nodes.items():
            if not isinstance(raw_node, dict):
                raise ValueError("CanopyTree node payload must be a dictionary.")

            tree.nodes_by_id[str(node_id)] = CanopyNode(
                node_id=str(raw_node.get("node_id", node_id)),
                label=_clean_text(raw_node.get("label", "")),
                unit_type=_clean_text(raw_node.get("unit_type", "")),
                sequence_index=int(raw_node.get("sequence_index", 0) or 0),
                parent_id=(
                    _clean_text(raw_node.get("parent_id", ""))
                    or None
                ),
                child_ids=[
                    str(child_id)
                    for child_id in list(raw_node.get("child_ids", []) or [])
                ],
            )

        tree.root_node_ids = [
            str(node_id)
            for node_id in list(payload.get("root_node_ids", []) or [])
        ]
        return tree
    

def flatten_canopy_sequence(tree: CanopyTree) -> list[CanopyNode]:
    """
    V8.2:
    Flatten a CanopyTree into true document-order writable units.

    Container nodes are traversed in structural order. Only leaf nodes are
    returned, so the final child of one container is immediately followed by
    the first child of the next container when the artifact crosses a boundary.
    """
    if tree is None:
        return []

    flattened: list[CanopyNode] = []
    visited_node_ids: set[str] = set()

    def visit(parent_id: Optional[str]) -> None:
        for child in tree.children_of(parent_id):
            if child.node_id in visited_node_ids:
                raise ValueError(
                    "Cycle detected while flattening CanopyTree at node_id: "
                    f"{child.node_id}"
                )

            visited_node_ids.add(child.node_id)

            if child.child_ids:
                visit(child.node_id)
                continue

            flattened.append(child)

    visit(None)

    return flattened