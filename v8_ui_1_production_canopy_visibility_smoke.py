from __future__ import annotations

from pathlib import Path
from tempfile import TemporaryDirectory

from crankshaft_canopy_tree import CanopyTree
from crankshaft_trunk_store import Commitment, TrunkStore
from crankshaft_ui_map_panel import (
    CANOPY_NODE_SELECTION_PREFIX,
    build_canopy_map_node_records,
)


def _basis_vector(index: int) -> list[float]:
    vector = [0.0 for _ in range(768)]
    vector[index] = 1.0
    return vector


def _build_cross_boundary_canopy() -> CanopyTree:
    tree = CanopyTree(tree_id="v8_ui_1_canopy")
    act_one = tree.add_node(
        node_id="act_1",
        label="Act I",
        unit_type="act",
        sequence_index=1,
    )
    act_two = tree.add_node(
        node_id="act_2",
        label="Act II",
        unit_type="act",
        sequence_index=2,
    )

    tree.add_node(
        node_id="act_1_chapter_1",
        label="Act I Chapter 1",
        unit_type="chapter",
        parent_id=act_one.node_id,
        sequence_index=1,
    )
    tree.add_node(
        node_id="act_1_chapter_2",
        label="Act I Chapter 2",
        unit_type="chapter",
        parent_id=act_one.node_id,
        sequence_index=2,
    )
    tree.add_node(
        node_id="act_2_chapter_1",
        label="Act II Chapter 1",
        unit_type="chapter",
        parent_id=act_two.node_id,
        sequence_index=1,
    )

    return tree


def test_canopy_records_show_sequence_order_and_written_status() -> None:
    tree = _build_cross_boundary_canopy()

    with TemporaryDirectory() as temp_dir:
        store = TrunkStore(Path(temp_dir) / "v8_ui_1.db")
        store.write_commitment(
            Commitment(
                commitment_id="written_act_1_chapter_2",
                text="Written canopy prose for the second chapter.",
                node_key="act_1_chapter_2",
                depth=1,
                cycle=22,
                type_tag="canopy_prose",
                global_sequence_index=1,
                embedding=_basis_vector(3),
            )
        )

        records = build_canopy_map_node_records(
            canopy_tree=tree,
            trunk_store=store,
        )
        leaf_records = [
            record
            for record in records
            if record.unit_type == "chapter"
        ]

        assert [record.node_id for record in leaf_records] == [
            "act_1_chapter_1",
            "act_1_chapter_2",
            "act_2_chapter_1",
        ]
        assert [record.global_sequence_index for record in leaf_records] == [
            0,
            1,
            2,
        ]
        assert leaf_records[0].commitment_status == "not yet written"
        assert leaf_records[1].commitment_status == "written"
        assert leaf_records[1].commitment_id == "written_act_1_chapter_2"
        assert leaf_records[1].commitment_cycle == 22
        assert leaf_records[1].commitment_text_chars > 0
        assert leaf_records[2].selection_node_id == (
            CANOPY_NODE_SELECTION_PREFIX + "act_2_chapter_1"
        )

        store.close()


def test_map_panel_source_contains_second_section_visibility() -> None:
    source = Path("crankshaft_ui_map_panel.py").read_text(encoding="utf-8")

    assert "Production / Canopy" in source
    assert "Sprout" in source
    assert "awaiting production switch" in source
    assert "awaiting Sprout Structure Proposal" in source
    assert "build_canopy_map_node_records" in source
    assert "not yet written" in source
    assert "written" in source
    assert "CANOPY_NODE_SELECTION_PREFIX" in source
    assert "NODE_KIND_ROLE" in source


def test_diagnostic_panel_source_contains_canopy_selection_mode() -> None:
    source = Path("crankshaft_ui_diagnostic_panel.py").read_text(
        encoding="utf-8"
    )

    assert "CANOPY_NODE_SELECTION_PREFIX" in source
    assert "_select_canopy_node" in source
    assert "Selection Kind" in source
    assert "Sequence Index" in source
    assert "Unit Type" in source
    assert "Commitment Status" in source
    assert "not applicable" in source
    assert "not yet written" in source


def test_ui_passes_canopy_state_to_panels_without_touching_writer() -> None:
    source = Path("crankshaft_ui.py").read_text(encoding="utf-8")

    assert "canopy_tree=self.canopy_tree" in source
    assert "trunk_store=self.trunk_store" in source
    assert "production_mode_enabled=self.production_mode_enabled" in source
    assert "production_artifact_label=(" in source
    assert "getattr(self.runtime_tree, \"label\", \"\")" in source
    assert "handle_refresh_requested(check_provider_status=False)" in source

    writer_source = Path("crankshaft_canopy_writing_leaf.py").read_text(
        encoding="utf-8"
    )
    assert "Production / Canopy" not in writer_source
    assert "CrankshaftObjectiveAgentMapPanel" not in writer_source
    assert "CrankshaftNodeDiagnosticPanel" not in writer_source


def run_all() -> None:
    test_canopy_records_show_sequence_order_and_written_status()
    test_map_panel_source_contains_second_section_visibility()
    test_diagnostic_panel_source_contains_canopy_selection_mode()
    test_ui_passes_canopy_state_to_panels_without_touching_writer()

    print("PASS: v8_ui_1_production_canopy_visibility_smoke")


if __name__ == "__main__":
    run_all()