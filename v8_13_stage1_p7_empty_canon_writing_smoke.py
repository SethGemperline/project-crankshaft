from __future__ import annotations

from pathlib import Path
from tempfile import TemporaryDirectory

from crankshaft_canopy_tree import (
    CanopyTree,
    flatten_canopy_sequence,
)
from crankshaft_canopy_writing_leaf import (
    build_canopy_writing_prompt,
    parse_canopy_writing_response,
    write_canopy_prose_commitment,
)
from crankshaft_canon_facts import (
    get_active_canon_facts,
)
from crankshaft_reasoning_anchor import (
    get_reasoning_anchor,
)
from crankshaft_trunk_store import (
    Commitment,
    TrunkStore,
)


ROOT_NODE_KEY = "story_outline_root"

REASONING_ANCHOR_NODE_KEY = (
    "__crankshaft_reasoning_anchor__"
)
REASONING_ANCHOR_TYPE_TAG = "reasoning_anchor"

REASONING_ANCHOR_TEXT = """OPERATIONAL SEQUENCE:
1. Jack arrives at the castle to install its first Wi-Fi system.
2. He surveys the building and identifies where the equipment must go.
3. He runs cable through the castle while confronting magical interference.
4. He installs and tests the network.
5. The installation reaches a comic but complete resolution.

IDENTITY DECISIONS:
- The cable technician is named Jack.
- Jack is a nonmagical professional cable installer."""

CANON_ABSENCE_MARKER = (
    "[no established canon facts]"
)

KNOWN_ARM_B_PROMPT_CONFOUND = (
    "The Established Canon preamble describes active, "
    "authoritative facts even though Arm B supplies zero "
    "canon facts. Production is deliberately unchanged, "
    "and this condition must be considered when grading "
    "Arm B."
)


def _basis_vector(index: int) -> list[float]:
    vector = [
        0.0
        for _ in range(768)
    ]
    vector[int(index) % 768] = 1.0
    return vector


def _fake_embed_text(text: str) -> list[float]:
    clean_text = str(text or "")
    vector_index = (
        sum(ord(character) for character in clean_text)
        % 768
    )
    return _basis_vector(vector_index)


def _build_single_section_canopy(
) -> tuple[CanopyTree, object]:
    tree = CanopyTree(
        tree_id="v8_13_stage1_p7_canopy"
    )

    part = tree.add_node(
        node_id="p7_part_1",
        label="Part One",
        unit_type="part",
        sequence_index=1,
    )

    tree.add_node(
        node_id="p7_section_1",
        label="Arrival at the Castle",
        unit_type="opening",
        parent_id=part.node_id,
        sequence_index=1,
    )

    leaves = flatten_canopy_sequence(tree)

    assert len(leaves) == 1

    return tree, leaves[0]


def _write_reasoning_anchor(
    store: TrunkStore,
) -> Commitment:
    commitment = Commitment(
        commitment_id=(
            "v8_13_stage1_p7_reasoning_anchor"
        ),
        text=REASONING_ANCHOR_TEXT,
        node_key=REASONING_ANCHOR_NODE_KEY,
        depth=0,
        cycle=1,
        type_tag=REASONING_ANCHOR_TYPE_TAG,
        global_sequence_index=None,
        superseded_by=None,
        embedding=None,
    )

    store.write_commitment(commitment)

    active_anchor = get_reasoning_anchor(store)

    assert active_anchor is not None
    assert (
        active_anchor.commitment_id
        == commitment.commitment_id
    )
    assert (
        active_anchor.text
        == REASONING_ANCHOR_TEXT
    )
    assert (
        active_anchor.type_tag
        == REASONING_ANCHOR_TYPE_TAG
    )
    assert active_anchor.embedding is None
    assert (
        active_anchor.global_sequence_index
        is None
    )

    return active_anchor


def _extract_prompt_block(
    *,
    prompt_text: str,
    start_marker: str,
    end_marker: str,
) -> str:
    assert start_marker in prompt_text
    assert end_marker in prompt_text

    return (
        prompt_text
        .split(start_marker, 1)[1]
        .split(end_marker, 1)[0]
        .strip()
    )


def test_empty_canon_writing_path() -> None:
    tree, leaf = _build_single_section_canopy()

    with TemporaryDirectory() as temp_dir:
        store = TrunkStore(
            Path(temp_dir)
            / "v8_13_stage1_p7.db"
        )

        active_anchor = _write_reasoning_anchor(
            store
        )

        # ------------------------------------------------------------
        # P7 starting condition:
        # Reasoning Anchor exists, but the reasoning root owns
        # zero active canon facts.
        # ------------------------------------------------------------
        active_root_canon_before = (
            get_active_canon_facts(
                store,
                ROOT_NODE_KEY,
            )
        )

        assert active_root_canon_before == []

        prompt_result = build_canopy_writing_prompt(
            canopy_node=leaf,
            global_sequence_index=0,
            total_units=1,
            trunk_store=store,
            embed_callable=_fake_embed_text,
            root_node_key=ROOT_NODE_KEY,
        )

        assert not prompt_result.blocking_flags, (
            prompt_result.blocking_flags
        )

        prompt_record = dict(
            prompt_result.prompt_record
        )

        # ------------------------------------------------------------
        # Reasoning Anchor remains present and unchanged.
        # ------------------------------------------------------------
        assert (
            prompt_record[
                "v8_8_reasoning_anchor_injected"
            ]
            is True
        )
        assert (
            prompt_record[
                "v8_8_reasoning_anchor_present"
            ]
            is True
        )
        assert (
            prompt_record[
                "v8_8_reasoning_anchor_commitment_id"
            ]
            == active_anchor.commitment_id
        )
        assert (
            prompt_record[
                "v8_8_reasoning_anchor_text"
            ]
            == REASONING_ANCHOR_TEXT
        )
        assert (
            prompt_record[
                "v8_8_reasoning_anchor_retrieval_mode"
            ]
            == "fixed_node_key_exact_match"
        )
        assert (
            prompt_record[
                "v8_8_reasoning_anchor_uses_similarity_search"
            ]
            is False
        )
        assert (
            REASONING_ANCHOR_TEXT
            in prompt_result.prompt_text
        )

        # ------------------------------------------------------------
        # Empty canon is a valid data state:
        # zero facts, zero fact IDs, and only the diagnostic marker.
        # ------------------------------------------------------------
        assert (
            prompt_record[
                "v8_13_established_canon_injected"
            ]
            is True
        )
        assert (
            prompt_record[
                "v8_13_root_node_key"
            ]
            == ROOT_NODE_KEY
        )
        assert (
            prompt_record[
                "v8_13_canon_fact_count"
            ]
            == 0
        )
        assert (
            prompt_record[
                "v8_13_canon_fact_commitment_ids"
            ]
            == []
        )
        assert (
            prompt_record[
                "v8_13_canon_fact_text"
            ]
            == CANON_ABSENCE_MARKER
        )
        assert (
            prompt_record[
                "v8_13_canon_uses_similarity_search"
            ]
            is False
        )
        assert (
            prompt_record[
                "v8_13_canon_uses_embeddings"
            ]
            is False
        )
        assert (
            prompt_record[
                "v8_13_canon_active_only"
            ]
            is True
        )

        canon_block = _extract_prompt_block(
            prompt_text=prompt_result.prompt_text,
            start_marker=(
                "=== ESTABLISHED CANON "
                "(reconciled throughout reasoning) ==="
            ),
            end_marker=(
                "=== END ESTABLISHED CANON ==="
            ),
        )

        assert (
            CANON_ABSENCE_MARKER
            in canon_block
        )
        assert (
            canon_block.count(
                CANON_ABSENCE_MARKER
            )
            == 1
        )

        # No bullet-form canon facts appear in the block.
        canon_block_lines = [
            line.strip()
            for line in canon_block.splitlines()
            if line.strip()
        ]
        assert not any(
            line.startswith("- ")
            for line in canon_block_lines
        )

        # ------------------------------------------------------------
        # Preserve and explicitly prove the known Arm B confound:
        # the existing authoritative-facts preamble remains present
        # above the zero-fact marker. No production correction occurs.
        # ------------------------------------------------------------
        assert (
            "These are the active, authoritative "
            "facts promoted to the"
            in canon_block
        )
        assert (
            "They apply to every section."
            in canon_block
        )

        # ------------------------------------------------------------
        # Provider-free normal writing proof:
        # parse ordinary prose, commit it, and retrieve it as the
        # immediate predecessor of the next position.
        # ------------------------------------------------------------
        prose_response = (
            "Jack parked his service van beneath the "
            "castle towers and stared at the moving "
            "staircases with the uneasy certainty that "
            "this installation was not covered in the "
            "training manual."
        )

        parse_result = (
            parse_canopy_writing_response(
                prose_response
            )
        )

        assert parse_result.succeeded is True
        assert not parse_result.blocking_flags
        assert (
            parse_result.prose_text
            == prose_response
        )

        commit_result = (
            write_canopy_prose_commitment(
                trunk_store=store,
                canopy_tree=tree,
                canopy_node=leaf,
                global_sequence_index=0,
                prose_text=parse_result.prose_text,
                cycle=2,
                embed_callable=_fake_embed_text,
                commitment_id_factory=(
                    lambda: (
                        "v8_13_stage1_p7_canopy_prose"
                    )
                ),
            )
        )

        assert commit_result.succeeded is True, (
            commit_result.blocking_flags
        )
        assert not commit_result.blocking_flags
        assert (
            commit_result.commitment_id
            == "v8_13_stage1_p7_canopy_prose"
        )
        assert (
            commit_result.immediate_prior_retrievable_after_write
            is True
        )

        stored_prose = (
            store.get_immediate_prior_commitment(1)
        )

        assert stored_prose is not None
        assert (
            stored_prose.commitment_id
            == commit_result.commitment_id
        )
        assert stored_prose.text == prose_response

        # Writing prose must not manufacture root canon.
        active_root_canon_after = (
            get_active_canon_facts(
                store,
                ROOT_NODE_KEY,
            )
        )

        assert active_root_canon_after == []

        # Anchor also remains unchanged after writing.
        active_anchor_after = (
            get_reasoning_anchor(store)
        )

        assert active_anchor_after is not None
        assert (
            active_anchor_after.commitment_id
            == active_anchor.commitment_id
        )
        assert (
            active_anchor_after.text
            == REASONING_ANCHOR_TEXT
        )

        store.close()


def main() -> None:
    test_empty_canon_writing_path()

    print(
        "NOTE: "
        + KNOWN_ARM_B_PROMPT_CONFOUND
    )
    print(
        "PASS: V8.13 Stage 1 P7 "
        "empty-canon writing-path smoke"
    )


if __name__ == "__main__":
    main()