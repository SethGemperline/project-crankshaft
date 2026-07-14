from __future__ import annotations

from pathlib import Path
from tempfile import TemporaryDirectory

from crankshaft_canopy_assembly import (
    IncompleteCanopyError,
    assemble_canopy_artifact,
)
from crankshaft_canopy_tree import (
    CanopyTree,
    flatten_canopy_sequence,
)
from crankshaft_canopy_writing_leaf import (
    find_next_writable_canopy_position,
    write_all_remaining_canopy_sections,
    write_canopy_prose_commitment,
)
from crankshaft_trunk_store import TrunkStore


def _basis_vector(index: int) -> list[float]:
    vector = [0.0 for _ in range(768)]
    vector[index] = 1.0
    return vector


def _fake_embed_text(text: str) -> list[float]:
    index = (
        sum(
            ord(character)
            for character in str(text or "")
        )
        % 768
    )
    return _basis_vector(index)


def _build_canopy() -> CanopyTree:
    tree = CanopyTree(
        tree_id="v8_4_synthetic_canopy"
    )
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
        node_id="section_0",
        label="Opening",
        unit_type="section",
        parent_id=act_one.node_id,
        sequence_index=1,
    )
    tree.add_node(
        node_id="section_1",
        label="Crossing",
        unit_type="section",
        parent_id=act_one.node_id,
        sequence_index=2,
    )
    tree.add_node(
        node_id="section_2",
        label="Revelation",
        unit_type="section",
        parent_id=act_two.node_id,
        sequence_index=1,
    )
    tree.add_node(
        node_id="section_3",
        label="Aftermath",
        unit_type="section",
        parent_id=act_two.node_id,
        sequence_index=2,
    )
    return tree


def _make_single_write_callable(
    *,
    tree: CanopyTree,
    store: TrunkStore,
    attempted_positions: list[int],
    fail_at: int | None = None,
):
    def write_next() -> dict:
        next_position = (
            find_next_writable_canopy_position(
                canopy_tree=tree,
                trunk_store=store,
            )
        )
        assert next_position.found is True
        assert next_position.canopy_node is not None

        position = (
            next_position.global_sequence_index
        )
        attempted_positions.append(position)

        if fail_at is not None and position == fail_at:
            return {
                "v8_3_canopy_writing_leaf": True,
                "succeeded": False,
                "global_sequence_index": position,
                "blocking_flags": [
                    "forced_v8_4_failure"
                ],
                "warning_flags": [],
            }

        prose = f"section-{position}-output"
        commit_result = (
            write_canopy_prose_commitment(
                trunk_store=store,
                canopy_tree=tree,
                canopy_node=(
                    next_position.canopy_node
                ),
                global_sequence_index=position,
                prose_text=prose,
                cycle=100 + position,
                embed_callable=_fake_embed_text,
                commitment_id_factory=(
                    lambda: f"canopy_prose_{position}"
                ),
            )
        )
        assert commit_result.succeeded is True

        return {
            "v8_3_canopy_writing_leaf": True,
            "succeeded": True,
            "global_sequence_index": position,
            "canopy_node_id": (
                next_position.canopy_node.node_id
            ),
            "canopy_node_label": (
                next_position.canopy_node.label
            ),
            "total_units": next_position.total_units,
            "text_chars": len(prose),
            "blocking_flags": [],
            "warning_flags": [],
            "commit_result": (
                commit_result.to_dict()
            ),
        }

    return write_next


def test_write_all_completes_in_true_sequence_order(
) -> None:
    tree = _build_canopy()

    with TemporaryDirectory() as temp_dir:
        store = TrunkStore(
            Path(temp_dir) / "v8_4_complete.db"
        )
        attempted_positions: list[int] = []
        progress_positions: list[int] = []

        result = (
            write_all_remaining_canopy_sections(
                canopy_tree=tree,
                trunk_store=store,
                write_next_callable=(
                    _make_single_write_callable(
                        tree=tree,
                        store=store,
                        attempted_positions=(
                            attempted_positions
                        ),
                    )
                ),
                progress_callback=(
                    lambda payload: (
                        progress_positions.append(
                            int(
                                payload[
                                    "global_sequence_index"
                                ]
                            )
                        )
                    )
                ),
            )
        )

        assert result["completed"] is True
        assert result["written_count"] == 4
        assert attempted_positions == [0, 1, 2, 3]
        assert progress_positions == [0, 1, 2, 3]
        assert [
            int(item["global_sequence_index"])
            for item in result["written"]
        ] == [0, 1, 2, 3]

        complete = (
            find_next_writable_canopy_position(
                canopy_tree=tree,
                trunk_store=store,
            )
        )
        assert complete.complete is True
        store.close()


def test_write_all_stops_loudly_and_preserves_prior_sections(
) -> None:
    tree = _build_canopy()

    with TemporaryDirectory() as temp_dir:
        store = TrunkStore(
            Path(temp_dir) / "v8_4_failure.db"
        )
        attempted_positions: list[int] = []

        result = (
            write_all_remaining_canopy_sections(
                canopy_tree=tree,
                trunk_store=store,
                write_next_callable=(
                    _make_single_write_callable(
                        tree=tree,
                        store=store,
                        attempted_positions=(
                            attempted_positions
                        ),
                        fail_at=2,
                    )
                ),
            )
        )

        assert result["completed"] is False
        assert result["written_count"] == 2
        assert attempted_positions == [0, 1, 2]
        assert (
            result["failed_at"][
                "global_sequence_index"
            ]
            == 2
        )
        assert (
            "forced_v8_4_failure"
            in result["blocking_flags"]
        )
        assert (
            store.get_immediate_prior_commitment(
                1
            ).commitment_id
            == "canopy_prose_0"
        )
        assert (
            store.get_immediate_prior_commitment(
                2
            ).commitment_id
            == "canopy_prose_1"
        )
        assert (
            store.get_immediate_prior_commitment(
                3
            )
            is None
        )
        store.close()


def test_rerun_after_partial_failure_writes_only_remaining_positions(
) -> None:
    tree = _build_canopy()

    with TemporaryDirectory() as temp_dir:
        store = TrunkStore(
            Path(temp_dir) / "v8_4_resume.db"
        )
        first_attempts: list[int] = []
        first_result = (
            write_all_remaining_canopy_sections(
                canopy_tree=tree,
                trunk_store=store,
                write_next_callable=(
                    _make_single_write_callable(
                        tree=tree,
                        store=store,
                        attempted_positions=(
                            first_attempts
                        ),
                        fail_at=2,
                    )
                ),
            )
        )
        assert first_result["completed"] is False
        assert first_attempts == [0, 1, 2]

        second_attempts: list[int] = []
        second_result = (
            write_all_remaining_canopy_sections(
                canopy_tree=tree,
                trunk_store=store,
                write_next_callable=(
                    _make_single_write_callable(
                        tree=tree,
                        store=store,
                        attempted_positions=(
                            second_attempts
                        ),
                    )
                ),
            )
        )

        assert second_result["completed"] is True
        assert second_result["written_count"] == 2
        assert second_attempts == [2, 3]
        assert store.count() == 4
        store.close()


def test_deterministic_assembly_is_exact_and_ordered(
) -> None:
    tree = _build_canopy()
    leaves = flatten_canopy_sequence(tree)

    with TemporaryDirectory() as temp_dir:
        store = TrunkStore(
            Path(temp_dir) / "v8_4_assembly.db"
        )

        for position, leaf in enumerate(leaves):
            result = (
                write_canopy_prose_commitment(
                    trunk_store=store,
                    canopy_tree=tree,
                    canopy_node=leaf,
                    global_sequence_index=(
                        position
                    ),
                    prose_text=(
                        f"raw-text-{position}"
                    ),
                    cycle=position,
                    embed_callable=(
                        _fake_embed_text
                    ),
                    commitment_id_factory=(
                        lambda position=position: (
                            f"assembly_commitment_"
                            f"{position}"
                        )
                    ),
                )
            )
            assert result.succeeded is True

        artifact = assemble_canopy_artifact(
            store,
            tree,
        )
        expected = (
            "## Opening\n\nraw-text-0\n\n"
            "## Crossing\n\nraw-text-1\n\n"
            "## Revelation\n\nraw-text-2\n\n"
            "## Aftermath\n\nraw-text-3"
        )
        assert artifact == expected
        store.close()


def test_incomplete_assembly_raises_instead_of_skipping(
) -> None:
    tree = _build_canopy()
    leaf = flatten_canopy_sequence(tree)[0]

    with TemporaryDirectory() as temp_dir:
        store = TrunkStore(
            Path(temp_dir) / "v8_4_incomplete.db"
        )
        result = (
            write_canopy_prose_commitment(
                trunk_store=store,
                canopy_tree=tree,
                canopy_node=leaf,
                global_sequence_index=0,
                prose_text=(
                    "only-the-first-section"
                ),
                cycle=1,
                embed_callable=_fake_embed_text,
                commitment_id_factory=(
                    lambda: "only_first"
                ),
            )
        )
        assert result.succeeded is True

        try:
            assemble_canopy_artifact(
                store,
                tree,
            )
        except IncompleteCanopyError as exc:
            assert (
                "Crossing has no written commitment"
                in str(exc)
            )
        else:
            raise AssertionError(
                "Incomplete assembly did not raise."
            )

        store.close()


def test_assembly_module_has_no_provider_or_embedding_path(
) -> None:
    source = Path(
        "crankshaft_canopy_assembly.py"
    ).read_text(encoding="utf-8")

    assert "call_provider_bridge" not in source
    assert "embed_text" not in source
    assert "search_by_vector" not in source
    assert "write_commitment" not in source
    assert "flatten_canopy_sequence" in source
    assert "## {leaf.label}" in source


def test_ui_source_wires_write_all_progress_and_gated_export(
) -> None:
    source = Path(
        "crankshaft_ui.py"
    ).read_text(encoding="utf-8")

    assert "Write All Remaining Sections" in source
    assert "Export Assembled Artifact" in source
    assert "CrankshaftCanopyWriteAllWorker" in source
    assert "_handle_v8_4_write_all_progress" in source
    assert (
        "write_all_remaining_canopy_sections("
        in source
    )
    assert "assemble_canopy_artifact(" in source
    assert (
        "export_action.setEnabled("
        in source
    )
    assert (
        "canopy_ready"
        in source
    )
    assert "Switch to Production" in source
    assert "Run Sprout Structure Proposal" in source


def run_all() -> None:
    test_write_all_completes_in_true_sequence_order()
    test_write_all_stops_loudly_and_preserves_prior_sections()
    test_rerun_after_partial_failure_writes_only_remaining_positions()
    test_deterministic_assembly_is_exact_and_ordered()
    test_incomplete_assembly_raises_instead_of_skipping()
    test_assembly_module_has_no_provider_or_embedding_path()
    test_ui_source_wires_write_all_progress_and_gated_export()

    print(
        "PASS: "
        "v8_4_sequential_canopy_completion_and_assembly_smoke"
    )


if __name__ == "__main__":
    run_all()