from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any, Iterator

import crankshaft_canopy_writing_leaf as canopy_module

from crankshaft_canopy_tree import CanopyTree, flatten_canopy_sequence
from crankshaft_canopy_writing_leaf import (
    build_canopy_writing_prompt,
    find_next_writable_canopy_position,
    parse_canopy_writing_response,
    write_canopy_prose_commitment,
)
from crankshaft_trunk_store import Commitment, TrunkStore


ROOT_NODE_KEY = "story_outline_root"
ANCHOR_COMMITMENT_ID = "reasoning_anchor_v8_3_smoke"
ROOT_CANON_COMMITMENT_ID = "root_canon_v8_3_smoke"

ANCHOR_TEXT = (
    "The story follows Mara entering a hidden school, confronting its oldest secret, "
    "and choosing her own identity rather than accepting an imposed family legacy."
)
ROOT_CANON_TEXT = "Mara is the central student protagonist."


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
                "The school hides its oldest corridor from students until trust is earned."
            ),
            node_key="worldbuilding",
            depth=2,
            cycle=1,
            type_tag="reasoning",
            global_sequence_index=None,
            superseded_by=None,
            embedding=_basis_vector(7),
        )
    )
    store.write_commitment(
        Commitment(
            commitment_id="reasoning_protagonist_wound",
            text=(
                "The protagonist fears being chosen only because of a family legacy."
            ),
            node_key="character",
            depth=2,
            cycle=2,
            type_tag="reasoning",
            global_sequence_index=None,
            superseded_by=None,
            embedding=_basis_vector(7),
        )
    )


def _reasoning_anchor() -> Commitment:
    return Commitment(
        commitment_id=ANCHOR_COMMITMENT_ID,
        text=ANCHOR_TEXT,
        node_key="__crankshaft_reasoning_anchor__",
        depth=0,
        cycle=3,
        type_tag="reasoning_anchor",
        global_sequence_index=None,
        superseded_by=None,
        embedding=None,
    )


def _root_canon_facts() -> list[Commitment]:
    return [
        Commitment(
            commitment_id=ROOT_CANON_COMMITMENT_ID,
            text=ROOT_CANON_TEXT,
            node_key=ROOT_NODE_KEY,
            depth=0,
            cycle=4,
            type_tag="canon_fact",
            global_sequence_index=None,
            superseded_by=None,
            embedding=None,
        )
    ]


@contextmanager
def _prompt_contract_probe() -> Iterator[dict[str, Any]]:
    """Supply V8.13 prompt prerequisites without duplicating storage proofs."""
    original_get_reasoning_anchor = canopy_module.get_reasoning_anchor
    original_get_active_canon_facts = canopy_module.get_active_canon_facts
    observed: dict[str, Any] = {
        "anchor_calls": 0,
        "canon_calls": 0,
        "canon_root_node_keys": [],
    }

    def fake_get_reasoning_anchor(trunk_store: Any) -> Commitment:
        observed["anchor_calls"] += 1
        observed["anchor_store"] = trunk_store
        return _reasoning_anchor()

    def fake_get_active_canon_facts(
        trunk_store: Any,
        root_node_key: str,
    ) -> list[Commitment]:
        observed["canon_calls"] += 1
        observed["canon_store"] = trunk_store
        observed["canon_root_node_keys"].append(str(root_node_key))
        return _root_canon_facts()

    canopy_module.get_reasoning_anchor = fake_get_reasoning_anchor
    canopy_module.get_active_canon_facts = fake_get_active_canon_facts

    try:
        yield observed
    finally:
        canopy_module.get_reasoning_anchor = original_get_reasoning_anchor
        canopy_module.get_active_canon_facts = original_get_active_canon_facts


def test_prompt_index_zero_has_no_fabricated_prior_and_reasoning_block() -> None:
    tree = _build_canopy()
    flattened = flatten_canopy_sequence(tree)

    with TemporaryDirectory() as temp_dir:
        store = TrunkStore(Path(temp_dir) / "v8_3_prompt_zero.db")

        try:
            _write_reasoning_commitments(store)

            with _prompt_contract_probe() as observed:
                prompt_result = build_canopy_writing_prompt(
                    canopy_node=flattened[0],
                    global_sequence_index=0,
                    total_units=len(flattened),
                    trunk_store=store,
                    embed_callable=_fake_embed_text,
                    root_node_key=ROOT_NODE_KEY,
                )

            assert not prompt_result.blocking_flags
            assert observed["anchor_calls"] == 1
            assert observed["canon_calls"] == 1
            assert observed["anchor_store"] is store
            assert observed["canon_store"] is store
            assert observed["canon_root_node_keys"] == [ROOT_NODE_KEY]

            assert prompt_result.prompt_record["immediate_prior_present"] is False
            assert (
                "This is the first section. There is no prior section"
                in prompt_result.prompt_text
            )
            assert (
                "=== REASONING ANCHOR (fixed for this entire run) ==="
                in prompt_result.prompt_text
            )
            assert ANCHOR_TEXT in prompt_result.prompt_text
            assert (
                "=== ESTABLISHED CANON (reconciled throughout reasoning) ==="
                in prompt_result.prompt_text
            )
            assert ROOT_CANON_TEXT in prompt_result.prompt_text
            assert "=== CORE FACTS" not in prompt_result.prompt_text
            assert (
                prompt_result.prompt_record["v8_13_core_facts_authoritative"]
                is False
            )
            assert prompt_result.prompt_record["v8_6_core_facts_injected"] is False
            assert (
                "=== IMMEDIATE PRIOR SECTION (exact predecessor) ==="
                in prompt_result.prompt_text
            )
            assert (
                "=== RELEVANT ESTABLISHED REASONING (reference only) ==="
                in prompt_result.prompt_text
            )
            assert "The school hides its oldest corridor" in prompt_result.prompt_text
            assert (
                "not a replacement for the fixed Reasoning Anchor, Established Canon, "
                "or immediate-prior continuity requirement"
                in prompt_result.prompt_text
            )
            assert prompt_result.prompt_record["v8_13_root_node_key"] == ROOT_NODE_KEY
            assert prompt_result.prompt_record["v8_13_canon_fact_count"] == 1
            assert (
                prompt_result.prompt_record["v8_13_canon_retrieval_mode"]
                == "root_node_key_exact_match"
            )

            # Storage identifiers remain audit-only.
            assert ANCHOR_COMMITMENT_ID not in prompt_result.prompt_text
            assert ROOT_CANON_COMMITMENT_ID not in prompt_result.prompt_text
        finally:
            store.close()


def test_parse_and_commit_first_then_second_section_chains_prior() -> None:
    tree = _build_canopy()
    flattened = flatten_canopy_sequence(tree)

    with TemporaryDirectory() as temp_dir:
        store = TrunkStore(Path(temp_dir) / "v8_3_chain.db")

        try:
            _write_reasoning_commitments(store)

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

            with _prompt_contract_probe():
                prompt_result = build_canopy_writing_prompt(
                    canopy_node=flattened[1],
                    global_sequence_index=1,
                    total_units=len(flattened),
                    trunk_store=store,
                    embed_callable=_fake_embed_text,
                    root_node_key=ROOT_NODE_KEY,
                )

            assert not prompt_result.blocking_flags
            assert prompt_result.prompt_record["immediate_prior_present"] is True
            assert (
                prompt_result.prompt_record["immediate_prior_commitment_id"]
                == "canopy_prose_0"
            )
            assert (
                "section-one-output: Mara crossed the hidden threshold"
                in prompt_result.prompt_text
            )
            assert (
                "You must continue directly from this exact predecessor"
                in prompt_result.prompt_text
            )
            assert ANCHOR_TEXT in prompt_result.prompt_text
            assert ROOT_CANON_TEXT in prompt_result.prompt_text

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
            assert second_commit.commitment is not None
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
        finally:
            store.close()


def test_empty_response_writes_nothing() -> None:
    tree = _build_canopy()
    flattened = flatten_canopy_sequence(tree)

    with TemporaryDirectory() as temp_dir:
        store = TrunkStore(Path(temp_dir) / "v8_3_empty.db")

        try:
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
        finally:
            store.close()


def test_ui_manual_trigger_source_is_present_without_loop() -> None:
    source = Path("crankshaft_ui.py").read_text(encoding="utf-8")

    assert "Write Next Canopy Section" in source
    assert "Extract Core Facts (Optional Report)" in source
    assert "handle_write_next_canopy_section_requested" in source
    assert "_start_v8_3_canopy_writing_worker" in source
    assert "_run_v8_3_canopy_writing_provider_call" in source
    assert "latest_v8_3_canopy_writing_result" in source
    assert "v8_3_canopy_writing_results" in source
    assert "_v8_1_trunk_state_hash_for_store" in source
    assert "self._v6_18_reasoning_root_node_id()" in source
    assert '"uses_root_canon_exact_lookup": True' in source
    assert '"core_facts_authoritative": False' in source

    worker_start = source.index("def _run_v8_3_canopy_writing_provider_call")
    worker_end = source.index("def _start_v8_3_canopy_writing_worker")
    worker_source = source[worker_start:worker_end]
    worker_source_compact = "".join(worker_source.split())

    assert "_v8_1_trunk_state_hash()" not in worker_source
    assert (
        "_v8_1_trunk_state_hash_for_store(local_trunk_store)"
        in worker_source_compact
    )
    assert (
        "root_node_key=(self._v6_18_reasoning_root_node_id())"
        in worker_source_compact
    )


def test_canopy_writing_leaf_module_preserves_boundaries() -> None:
    source = Path("crankshaft_canopy_writing_leaf.py").read_text(encoding="utf-8")

    assert "from objective_tree import" not in source
    assert "import objective_tree" not in source
    assert "get_immediate_prior_commitment" in source
    assert "search_by_vector" in source
    assert "get_reasoning_anchor" in source
    assert "get_active_canon_facts" in source
    assert "root_node_key" in source
    assert "get_core_facts" not in source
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