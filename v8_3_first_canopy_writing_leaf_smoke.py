from __future__ import annotations

from pathlib import Path
from tempfile import TemporaryDirectory

from crankshaft_canopy_tree import CanopyTree, flatten_canopy_sequence
from crankshaft_core_facts import write_core_facts_commitment
from crankshaft_canopy_writing_leaf import (
    build_canopy_writing_prompt,
    find_next_writable_canopy_position,
    parse_canopy_writing_response,
    write_canopy_prose_commitment,
)
from crankshaft_trunk_store import Commitment, TrunkStore


def _basis_vector(index: int) -> list[float]:
    vector = [0.0 for _ in range(768)]
    vector[index] = 1.0
    return vector


def _fake_embed_text(text: str) -> list[float]:
    cleaned = str(text or "")

    if "section-one-output" in cleaned:
        return _basis_vector(21)

    if "section-two-output" in cleaned:
        return _basis_vector(22)

    return _basis_vector(7)


def _build_canopy() -> CanopyTree:
    tree = CanopyTree(tree_id="v8_3_synthetic_canopy")
    act_one = tree.add_node(
        node_id="act_1",
        label="Act I",
        unit_type="act",
        sequence_index=1,
    )
    tree.add_node(
        node_id="chapter_1",
        label="Chapter 1 — Arrival",
        unit_type="chapter",
        parent_id=act_one.node_id,
        sequence_index=1,
    )
    tree.add_node(
        node_id="chapter_2",
        label="Chapter 2 — First Test",
        unit_type="chapter",
        parent_id=act_one.node_id,
        sequence_index=2,
    )
    return tree


def _write_reasoning_commitments(store: TrunkStore) -> None:
    store.write_commitment(
        Commitment(
            commitment_id="reasoning_school_secret",
            text=(
                "The school hides its oldest corridor from students until "
                "trust is earned."
            ),
            node_key="worldbuilding",
            depth=2,
            cycle=1,
            type_tag="reasoning",
            embedding=_basis_vector(7),
        )
    )
    store.write_commitment(
        Commitment(
            commitment_id="reasoning_protagonist_wound",
            text=(
                "The protagonist fears being chosen only because of a "
                "family legacy."
            ),
            node_key="character",
            depth=2,
            cycle=2,
            type_tag="reasoning",
            embedding=_basis_vector(7),
        )
    )


def _write_core_facts(store: TrunkStore) -> None:
    result = write_core_facts_commitment(
        trunk_store=store,
        facts_text=(
            "- The finished artifact is a hidden-school fantasy story.\n"
            "- Mara is the central student protagonist.\n"
            "- Mara fears being valued only because of her family legacy.\n"
            "- The school hides its oldest corridor until trust is earned.\n"
            "- The story follows Mara confronting the school secret."
        ),
        cycle=3,
        commitment_id_factory=lambda: "core_facts_v8_3_smoke",
    )

    assert result.succeeded is True
    assert result.commitment is not None
    assert result.commitment.type_tag == "core_facts"
    assert result.commitment.embedding is None

def test_prompt_index_zero_has_no_fabricated_prior_and_reasoning_block() -> None:
    tree = _build_canopy()
    flattened = flatten_canopy_sequence(tree)

    with TemporaryDirectory() as temp_dir:
        store = TrunkStore(Path(temp_dir) / "v8_3_prompt_zero.db")
        _write_reasoning_commitments(store)
        _write_core_facts(store)

        prompt_result = build_canopy_writing_prompt(
            canopy_node=flattened[0],
            global_sequence_index=0,
            total_units=len(flattened),
            trunk_store=store,
            embed_callable=_fake_embed_text,
        )

        assert not prompt_result.blocking_flags
        assert prompt_result.prompt_record["immediate_prior_present"] is False
        assert "This is the first section. There is no prior section" in (
            prompt_result.prompt_text
        )
        assert "=== CORE FACTS (fixed for this entire artifact) ===" in (
            prompt_result.prompt_text
        )
        assert "Mara is the central student protagonist." in (
            prompt_result.prompt_text
        )
        assert prompt_result.prompt_record["core_facts_present"] is True
        assert (
            prompt_result.prompt_record["core_facts_commitment_id"]
            == "core_facts_v8_3_smoke"
        )
        assert "=== IMMEDIATE PRIOR SECTION (exact predecessor) ===" in (
            prompt_result.prompt_text
        )
        assert "=== RELEVANT ESTABLISHED REASONING (reference only) ===" in (
            prompt_result.prompt_text
        )
        assert "The school hides its oldest corridor" in prompt_result.prompt_text
        assert (
            "not a replacement for the immediate-prior continuity requirement"
            in prompt_result.prompt_text
        )

        store.close()


def test_parse_and_commit_first_then_second_section_chains_prior() -> None:
    tree = _build_canopy()
    flattened = flatten_canopy_sequence(tree)

    with TemporaryDirectory() as temp_dir:
        store = TrunkStore(Path(temp_dir) / "v8_3_chain.db")
        _write_reasoning_commitments(store)
        _write_core_facts(store)

        next_target = find_next_writable_canopy_position(
            canopy_tree=tree,
            trunk_store=store,
        )
        assert next_target.found is True
        assert next_target.global_sequence_index == 0
        assert next_target.canopy_node.node_id == "chapter_1"

        first_parse = parse_canopy_writing_response(
            "section-one-output: Mara crossed the hidden threshold and "
            "heard the walls answer."
        )
        assert first_parse.succeeded is True

        first_commit = write_canopy_prose_commitment(
            trunk_store=store,
            canopy_tree=tree,
            canopy_node=next_target.canopy_node,
            global_sequence_index=next_target.global_sequence_index,
            prose_text=first_parse.prose_text,
            cycle=10,
            embed_callable=_fake_embed_text,
            commitment_id_factory=lambda: "canopy_prose_0",
        )
        assert first_commit.succeeded is True
        assert first_commit.commitment is not None
        assert first_commit.commitment.type_tag == "canopy_prose"
        assert first_commit.commitment.global_sequence_index == 0
        assert first_commit.commitment.embedding is not None
        assert first_commit.immediate_prior_retrievable_after_write is True

        next_target = find_next_writable_canopy_position(
            canopy_tree=tree,
            trunk_store=store,
        )
        assert next_target.found is True
        assert next_target.global_sequence_index == 1
        assert next_target.canopy_node.node_id == "chapter_2"

        prompt_result = build_canopy_writing_prompt(
            canopy_node=flattened[1],
            global_sequence_index=1,
            total_units=len(flattened),
            trunk_store=store,
            embed_callable=_fake_embed_text,
        )
        assert not prompt_result.blocking_flags
        assert prompt_result.prompt_record["immediate_prior_present"] is True
        assert (
            prompt_result.prompt_record["immediate_prior_commitment_id"]
            == "canopy_prose_0"
        )
        assert "section-one-output: Mara crossed the hidden threshold" in (
            prompt_result.prompt_text
        )
        assert "You must continue directly from this exact predecessor" in (
            prompt_result.prompt_text
        )

        second_parse = parse_canopy_writing_response(
            "section-two-output: The answer followed Mara into the classroom "
            "before any teacher spoke."
        )
        assert second_parse.succeeded is True

        second_commit = write_canopy_prose_commitment(
            trunk_store=store,
            canopy_tree=tree,
            canopy_node=next_target.canopy_node,
            global_sequence_index=next_target.global_sequence_index,
            prose_text=second_parse.prose_text,
            cycle=11,
            embed_callable=_fake_embed_text,
            commitment_id_factory=lambda: "canopy_prose_1",
        )
        assert second_commit.succeeded is True
        assert second_commit.commitment.global_sequence_index == 1
        assert second_commit.immediate_prior_retrievable_after_write is True

        prior_to_position_two = store.get_immediate_prior_commitment(2)
        assert prior_to_position_two is not None
        assert prior_to_position_two.commitment_id == "canopy_prose_1"
        assert prior_to_position_two.text == second_parse.prose_text

        complete = find_next_writable_canopy_position(
            canopy_tree=tree,
            trunk_store=store,
        )
        assert complete.complete is True
        assert complete.found is False

        store.close()


def test_empty_response_writes_nothing() -> None:
    tree = _build_canopy()
    flattened = flatten_canopy_sequence(tree)

    with TemporaryDirectory() as temp_dir:
        store = TrunkStore(Path(temp_dir) / "v8_3_empty.db")
        before_count = store.count()
        parse_result = parse_canopy_writing_response("   ")

        assert parse_result.succeeded is False
        assert "v8_3_empty_canopy_prose_response" in parse_result.blocking_flags

        commit_result = write_canopy_prose_commitment(
            trunk_store=store,
            canopy_tree=tree,
            canopy_node=flattened[0],
            global_sequence_index=0,
            prose_text=parse_result.prose_text,
            cycle=1,
            embed_callable=_fake_embed_text,
        )

        assert commit_result.succeeded is False
        assert store.count() == before_count

        store.close()


def test_ui_manual_trigger_source_is_present_without_loop() -> None:
    source = Path("crankshaft_ui.py").read_text(encoding="utf-8")

    assert "Write Next Canopy Section" in source
    assert "handle_write_next_canopy_section_requested" in source
    assert "_start_v8_3_canopy_writing_worker" in source
    assert "_run_v8_3_canopy_writing_provider_call" in source
    assert "latest_v8_3_canopy_writing_result" in source
    assert "v8_3_canopy_writing_results" in source
    assert "_v8_1_trunk_state_hash_for_store" in source

    worker_start = source.index("def _run_v8_3_canopy_writing_provider_call")
    worker_end = source.index("def _start_v8_3_canopy_writing_worker")
    worker_source = source[worker_start:worker_end]
    worker_source_compact = "".join(worker_source.split())

    assert "_v8_1_trunk_state_hash()" not in worker_source
    assert (
        "_v8_1_trunk_state_hash_for_store(local_trunk_store)"
        in worker_source_compact
    )


def test_canopy_writing_leaf_module_preserves_boundaries() -> None:
    source = Path("crankshaft_canopy_writing_leaf.py").read_text(
        encoding="utf-8"
    )

    assert "from objective_tree import" not in source
    assert "import objective_tree" not in source
    assert "get_immediate_prior_commitment" in source
    assert "search_by_vector" in source
    assert "type_tag=CANOPY_PROSE_TYPE_TAG" in source
    assert "global_sequence_index=int(" in source
    assert "global_sequence_index" in source


def run_all() -> None:
    test_prompt_index_zero_has_no_fabricated_prior_and_reasoning_block()
    test_parse_and_commit_first_then_second_section_chains_prior()
    test_empty_response_writes_nothing()
    test_ui_manual_trigger_source_is_present_without_loop()
    test_canopy_writing_leaf_module_preserves_boundaries()

    print("PASS: v8_3_first_canopy_writing_leaf_smoke")


if __name__ == "__main__":
    run_all()