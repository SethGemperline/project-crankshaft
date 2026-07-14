from __future__ import annotations

from pathlib import Path
from tempfile import TemporaryDirectory

from crankshaft_canopy_tree import (
    CanopyTree,
    flatten_canopy_sequence,
)
from crankshaft_canopy_writing_leaf import (
    build_canopy_writing_prompt,
    write_canopy_prose_commitment,
)
from crankshaft_core_facts import (
    CORE_FACTS_SENTINEL_KEY,
    CORE_FACTS_TYPE_TAG,
    build_core_facts_extraction_prompt,
    detect_internal_identifier_leak,
    get_core_facts,
    parse_core_facts_response,
    write_core_facts_commitment,
)
from crankshaft_trunk_store import Commitment, TrunkStore


def _basis_vector(index: int) -> list[float]:
    vector = [0.0 for _ in range(768)]
    vector[index] = 1.0
    return vector


def _fake_embed_text(text: str) -> list[float]:
    cleaned = str(text or "")

    if "Mara entered" in cleaned:
        return _basis_vector(21)

    if "canopy_node_deadbeef" in cleaned:
        return _basis_vector(22)

    return _basis_vector(7)


def _build_canopy() -> CanopyTree:
    tree = CanopyTree(
        tree_id="v8_6_synthetic_canopy"
    )
    act = tree.add_node(
        node_id="act_1",
        label="Arrival",
        unit_type="act",
        sequence_index=1,
    )
    tree.add_node(
        node_id="section_0",
        label="Crossing the Hidden Threshold",
        unit_type="section",
        parent_id=act.node_id,
        sequence_index=1,
    )
    tree.add_node(
        node_id="section_1",
        label="First Magical Lesson",
        unit_type="section",
        parent_id=act.node_id,
        sequence_index=2,
    )
    return tree


def _write_reasoning_commitments(
    store: TrunkStore,
) -> None:
    store.write_commitment(
        Commitment(
            commitment_id="reasoning_objective",
            text=(
                "The artifact is a short fantasy story about a young "
                "student's first year at a hidden magical school."
            ),
            node_key="objective_reasoning",
            depth=1,
            cycle=1,
            type_tag="reasoning",
            embedding=_basis_vector(7),
        )
    )
    store.write_commitment(
        Commitment(
            commitment_id="reasoning_character",
            text=(
                "Mara is twelve years old, uses she/her pronouns, and "
                "has never studied magic before arriving at the school."
            ),
            node_key="character_reasoning",
            depth=2,
            cycle=2,
            type_tag="reasoning",
            embedding=_basis_vector(7),
        )
    )
    store.write_commitment(
        Commitment(
            commitment_id="reasoning_school",
            text=(
                "The hidden school is called Aetheris Academy and "
                "teaches magic through memory-shaped objects."
            ),
            node_key="setting_reasoning",
            depth=2,
            cycle=3,
            type_tag="reasoning",
            embedding=_basis_vector(7),
        )
    )


def _core_facts_text() -> str:
    return (
        "- The finished artifact is a short fantasy story about a "
        "young student's first year at a hidden magical school.\n"
        "- Mara is the central protagonist.\n"
        "- Mara is twelve years old and uses she/her pronouns.\n"
        "- Mara has never studied magic before entering the school.\n"
        "- The hidden school is called Aetheris Academy.\n"
        "- Aetheris Academy teaches magic through memory-shaped objects."
    )


def test_extraction_prompt_reads_broad_reasoning_and_objective(
) -> None:
    with TemporaryDirectory() as temp_dir:
        store = TrunkStore(
            Path(temp_dir) / "v8_6_extraction_prompt.db"
        )

        try:
            _write_reasoning_commitments(store)

            result = build_core_facts_extraction_prompt(
                artifact_objective=(
                    "Create a short fantasy story about a young student's "
                    "first year at a hidden magical school."
                ),
                commitments=store.read_all(),
            )

            assert not result.blocking_flags
            assert result.prompt_record[
                "uses_similarity_search"
            ] is False
            assert result.prompt_record[
                "reasoning_commitment_count"
            ] == 3
            assert (
                "The original objective was: Create a short fantasy story"
                in result.prompt_text
            )
            assert (
                "Mara is twelve years old"
                in result.prompt_text
            )
            assert (
                "Aetheris Academy"
                in result.prompt_text
            )
            assert (
                "aim for 5-8"
                in result.prompt_text
            )
            assert (
                "Include only concrete,"
                in result.prompt_text
            )
            assert (
                "checkable facts"
                in result.prompt_text
            )
        finally:
            store.close()


def test_parse_accepts_bounded_list_and_rejects_malformed_output(
) -> None:
    valid = parse_core_facts_response(
        _core_facts_text()
    )

    assert valid.succeeded is True
    assert len(valid.facts) == 6
    assert valid.facts_text.startswith(
        "- The finished artifact"
    )
    assert (
        "- Mara is the central protagonist."
        in valid.facts_text
    )

    empty = parse_core_facts_response("   ")

    assert empty.succeeded is False
    assert (
        "v8_6_empty_core_facts_response"
        in empty.blocking_flags
    )

    malformed = parse_core_facts_response(
        "Magic matters."
    )

    assert malformed.succeeded is False
    assert (
        "v8_6_core_facts_count_below_minimum"
        in malformed.blocking_flags
    )

    too_many = parse_core_facts_response(
        "\n".join(
            f"- Concrete fact {index}"
            for index in range(1, 10)
        )
    )

    assert too_many.succeeded is False
    assert (
        "v8_6_core_facts_count_above_maximum"
        in too_many.blocking_flags
    )


def test_core_facts_store_without_embedding_and_supersede_prior(
) -> None:
    with TemporaryDirectory() as temp_dir:
        store = TrunkStore(
            Path(temp_dir) / "v8_6_supersession.db"
        )

        first = write_core_facts_commitment(
            trunk_store=store,
            facts_text=_core_facts_text(),
            cycle=10,
            commitment_id_factory=(
                lambda: "core_facts_first"
            ),
        )

        assert first.succeeded is True
        assert first.commitment is not None
        assert (
            first.commitment.node_key
            == CORE_FACTS_SENTINEL_KEY
        )
        assert (
            first.commitment.type_tag
            == CORE_FACTS_TYPE_TAG
        )
        assert first.commitment.embedding is None
        assert first.superseded_commitment_ids == []

        standing_first = get_core_facts(store)

        assert standing_first is not None
        assert (
            standing_first.commitment_id
            == "core_facts_first"
        )

        replacement_text = (
            "- The artifact remains a first-year hidden-school story.\n"
            "- Mara remains the central protagonist.\n"
            "- Mara is twelve years old and uses she/her pronouns.\n"
            "- Mara begins with no magical education.\n"
            "- The school is named Aetheris Academy.\n"
            "- Memory-shaped objects are the school's teaching medium."
        )
        second = write_core_facts_commitment(
            trunk_store=store,
            facts_text=replacement_text,
            cycle=11,
            commitment_id_factory=(
                lambda: "core_facts_second"
            ),
        )

        assert second.succeeded is True
        assert second.superseded_commitment_ids == [
            "core_facts_first"
        ]

        all_core_facts = store.read_by_node_key(
            CORE_FACTS_SENTINEL_KEY
        )

        assert len(all_core_facts) == 2

        first_record = next(
            commitment
            for commitment in all_core_facts
            if (
                commitment.commitment_id
                == "core_facts_first"
            )
        )
        second_record = next(
            commitment
            for commitment in all_core_facts
            if (
                commitment.commitment_id
                == "core_facts_second"
            )
        )

        assert (
            first_record.superseded_by
            == "core_facts_second"
        )
        assert second_record.superseded_by is None
        assert second_record.embedding is None

        standing_second = get_core_facts(store)

        assert standing_second is not None
        assert (
            standing_second.commitment_id
            == "core_facts_second"
        )

        store.close()


def test_malformed_extraction_writes_nothing(
) -> None:
    with TemporaryDirectory() as temp_dir:
        store = TrunkStore(
            Path(temp_dir) / "v8_6_malformed.db"
        )
        before_count = store.count()

        result = write_core_facts_commitment(
            trunk_store=store,
            facts_text="Only one vague statement.",
            cycle=1,
        )

        assert result.succeeded is False
        assert (
            "v8_6_core_facts_count_below_minimum"
            in result.blocking_flags
        )
        assert store.count() == before_count
        assert get_core_facts(store) is None

        store.close()


def test_writing_prompt_blocks_without_core_facts(
) -> None:
    tree = _build_canopy()
    leaf = flatten_canopy_sequence(tree)[0]

    with TemporaryDirectory() as temp_dir:
        store = TrunkStore(
            Path(temp_dir) / "v8_6_missing_anchor.db"
        )
        _write_reasoning_commitments(store)

        result = build_canopy_writing_prompt(
            canopy_node=leaf,
            global_sequence_index=0,
            total_units=2,
            trunk_store=store,
            embed_callable=_fake_embed_text,
        )

        assert result.blocking_flags
        assert (
            "v8_6_missing_core_facts_commitment"
            in result.blocking_flags
        )
        assert (
            result.prompt_record["core_facts_present"]
            is False
        )

        store.close()


def test_identical_core_facts_block_is_injected_across_leaves(
) -> None:
    tree = _build_canopy()
    leaves = flatten_canopy_sequence(tree)

    with TemporaryDirectory() as temp_dir:
        store = TrunkStore(
            Path(temp_dir) / "v8_6_identical_block.db"
        )
        _write_reasoning_commitments(store)

        core_facts_result = (
            write_core_facts_commitment(
                trunk_store=store,
                facts_text=_core_facts_text(),
                cycle=4,
                commitment_id_factory=(
                    lambda: "standing_core_facts"
                ),
            )
        )
        assert core_facts_result.succeeded is True

        first_prompt = build_canopy_writing_prompt(
            canopy_node=leaves[0],
            global_sequence_index=0,
            total_units=len(leaves),
            trunk_store=store,
            embed_callable=_fake_embed_text,
        )

        assert not first_prompt.blocking_flags

        first_write = write_canopy_prose_commitment(
            trunk_store=store,
            canopy_tree=tree,
            canopy_node=leaves[0],
            global_sequence_index=0,
            prose_text=(
                "Mara entered Aetheris Academy for "
                "her first magical lesson."
            ),
            cycle=20,
            embed_callable=_fake_embed_text,
            commitment_id_factory=(
                lambda: "canopy_prose_first"
            ),
        )

        assert first_write.succeeded is True

        second_prompt = build_canopy_writing_prompt(
            canopy_node=leaves[1],
            global_sequence_index=1,
            total_units=len(leaves),
            trunk_store=store,
            embed_callable=_fake_embed_text,
        )

        assert not second_prompt.blocking_flags
        assert (
            first_prompt.prompt_record[
                "core_facts_commitment_id"
            ]
            == "standing_core_facts"
        )
        assert (
            second_prompt.prompt_record[
                "core_facts_commitment_id"
            ]
            == "standing_core_facts"
        )
        assert (
            first_prompt.prompt_record[
                "core_facts_text"
            ]
            == second_prompt.prompt_record[
                "core_facts_text"
            ]
        )
        assert (
            "=== CORE FACTS (fixed for this entire artifact) ==="
            in first_prompt.prompt_text
        )
        assert (
            "=== IMMEDIATE PRIOR SECTION (exact predecessor) ==="
            in first_prompt.prompt_text
        )
        assert (
            "=== RELEVANT ESTABLISHED REASONING (reference only) ==="
            in first_prompt.prompt_text
        )
        assert (
            first_prompt.prompt_record[
                "context_block_count"
            ]
            == 3
        )
        assert (
            second_prompt.prompt_record[
                "context_block_count"
            ]
            == 3
        )

        store.close()


def test_identifier_detection_flags_exact_matches_without_editing(
) -> None:
    prose = (
        "Mara crossed canopy_node_deadbeef and then inspected "
        "objective_node_a1b2c3. "
        "The record read commitment_id: abcdef123456."
    )
    matches = detect_internal_identifier_leak(prose)

    assert "canopy_node_deadbeef" in matches
    assert "objective_node_a1b2c3" in matches
    assert (
        "commitment_id: abcdef123456"
        in matches
    )

    tree = _build_canopy()
    leaf = flatten_canopy_sequence(tree)[0]

    with TemporaryDirectory() as temp_dir:
        store = TrunkStore(
            Path(temp_dir) / "v8_6_leakage.db"
        )

        result = write_canopy_prose_commitment(
            trunk_store=store,
            canopy_tree=tree,
            canopy_node=leaf,
            global_sequence_index=0,
            prose_text=prose,
            cycle=30,
            embed_callable=_fake_embed_text,
            commitment_id_factory=(
                lambda: "leakage_commitment"
            ),
        )

        assert result.succeeded is True
        assert (
            result.internal_identifier_leak_detected
            is True
        )
        assert (
            result.internal_identifier_matches
            == matches
        )
        assert result.commitment is not None
        assert result.commitment.text == prose
        assert any(
            flag
            == (
                "v8_6_internal_identifier_leak_detected:"
                "canopy_node_deadbeef"
            )
            for flag in result.warning_flags
        )

        stored = store.read_by_node_key(
            leaf.node_id
        )

        assert len(stored) == 1
        assert stored[0].text == prose

        store.close()


def test_legitimate_non_english_content_does_not_false_positive(
) -> None:
    legitimate_text = (
        "Mara greeted Professor Xiǎolóng and read the inscription "
        "Bibliothèque d'Aetheris before entering class."
    )

    assert (
        detect_internal_identifier_leak(
            legitimate_text
        )
        == []
    )


def test_core_facts_retrieval_has_no_similarity_path(
) -> None:
    source = Path(
        "crankshaft_core_facts.py"
    ).read_text(encoding="utf-8")

    retrieval_start = source.index(
        "def get_core_facts("
    )
    retrieval_end = source.index(
        "def write_core_facts_commitment("
    )
    retrieval_source = source[
        retrieval_start:retrieval_end
    ]

    assert "read_by_node_key" in retrieval_source
    assert "search_by_vector" not in retrieval_source
    assert "cosine_similarity" not in retrieval_source
    assert "embedding=None" in source


def test_ui_source_contains_manual_core_facts_checkpoint(
) -> None:
    source = Path(
        "crankshaft_ui.py"
    ).read_text(encoding="utf-8")

    assert "Extract Core Facts" in source
    assert (
        "handle_extract_core_facts_requested"
        in source
    )
    assert (
        "_run_v8_6_core_facts_provider_call"
        in source
    )
    assert (
        "_sync_v8_4_canopy_action_states"
        in source
    )
    assert (
        "latest_v8_6_core_facts_result"
        in source
    )
    assert (
        "core_facts_ready_for_current_canopy"
        in source
    )
    assert "Run Sprout Structure Proposal" in source
    assert "Write All Remaining Sections" in source


def run_all() -> None:
    test_extraction_prompt_reads_broad_reasoning_and_objective()
    test_parse_accepts_bounded_list_and_rejects_malformed_output()
    test_core_facts_store_without_embedding_and_supersede_prior()
    test_malformed_extraction_writes_nothing()
    test_writing_prompt_blocks_without_core_facts()
    test_identical_core_facts_block_is_injected_across_leaves()
    test_identifier_detection_flags_exact_matches_without_editing()
    test_legitimate_non_english_content_does_not_false_positive()
    test_core_facts_retrieval_has_no_similarity_path()
    test_ui_source_contains_manual_core_facts_checkpoint()

    print(
        "PASS: "
        "v8_6_deterministic_core_facts_and_leakage_detection_smoke"
    )


if __name__ == "__main__":
    run_all()