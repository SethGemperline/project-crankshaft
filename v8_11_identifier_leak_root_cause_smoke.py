from __future__ import annotations

from contextlib import contextmanager
from typing import Any, Iterator

import crankshaft_canopy_writing_leaf as canopy_module

from crankshaft_canopy_assembly import (
    strip_internal_identifiers_for_export,
)
from crankshaft_canopy_tree import CanopyNode
from crankshaft_canopy_writing_leaf import (
    build_canopy_writing_prompt,
)
from crankshaft_core_facts import (
    CORE_FACTS_SENTINEL_KEY,
    CORE_FACTS_TYPE_TAG,
    build_core_facts_extraction_prompt,
)
from crankshaft_trunk_store import (
    Commitment,
    TrunkStore,
)


ROOT_NODE_KEY = "v8_11_reasoning_root"

REASONING_ANCHOR_TEXT = (
    "The artifact follows an installer completing a Wi-Fi "
    "installation inside an unfamiliar magical school."
)


@contextmanager
def _prompt_contract_probe(
) -> Iterator[dict[str, Any]]:
    """
    Supply the V8.13 production prerequisites while this
    smoke remains focused on identifier-leak prevention.
    """
    original_get_reasoning_anchor = (
        canopy_module.get_reasoning_anchor
    )
    original_get_active_canon_facts = (
        canopy_module.get_active_canon_facts
    )

    observed: dict[str, Any] = {
        "anchor_calls": 0,
        "canon_calls": 0,
        "root_node_keys": [],
    }

    def fake_get_reasoning_anchor(
        trunk_store: Any,
    ) -> Commitment:
        observed["anchor_calls"] += 1
        observed["anchor_store"] = trunk_store

        return Commitment(
            commitment_id=(
                "v8_11_private_reasoning_anchor"
            ),
            text=REASONING_ANCHOR_TEXT,
            node_key=(
                "__crankshaft_reasoning_anchor__"
            ),
            depth=0,
            cycle=0,
            type_tag="reasoning_anchor",
            global_sequence_index=None,
            superseded_by=None,
            embedding=None,
        )

    def fake_get_active_canon_facts(
        trunk_store: Any,
        root_node_key: str,
    ) -> list[Commitment]:
        observed["canon_calls"] += 1
        observed["canon_store"] = trunk_store
        observed["root_node_keys"].append(
            str(root_node_key)
        )

        # Empty established canon is valid. The tests in
        # this file concern identifier exposure, not canon
        # propagation or lineage.
        return []

    canopy_module.get_reasoning_anchor = (
        fake_get_reasoning_anchor
    )
    canopy_module.get_active_canon_facts = (
        fake_get_active_canon_facts
    )

    try:
        yield observed
    finally:
        canopy_module.get_reasoning_anchor = (
            original_get_reasoning_anchor
        )
        canopy_module.get_active_canon_facts = (
            original_get_active_canon_facts
        )


def _unit_vector() -> list[float]:
    vector = [0.0] * 768
    vector[0] = 1.0
    return vector


def _write_core_facts(
    store: TrunkStore,
) -> None:
    store.write_commitment(
        Commitment(
            commitment_id="v8_11_core_facts",
            text=(
                "- The artifact concerns a Wi-Fi installation.\n"
                "- The installer enters a magical school."
            ),
            node_key=CORE_FACTS_SENTINEL_KEY,
            depth=0,
            cycle=0,
            type_tag=CORE_FACTS_TYPE_TAG,
            embedding=None,
        )
    )


def _reasoning_commitment(
    *,
    index: int,
) -> Commitment:
    return Commitment(
        commitment_id=(
            f"v8_11_reasoning_commitment_{index}"
        ),
        text=(
            f"Established reasoning passage {index} "
            "for the artifact."
        ),
        node_key=(
            f"objective_node_abcdef12345{index}"
        ),
        depth=2,
        cycle=index,
        type_tag="reasoning",
        embedding=_unit_vector(),
    )


def _write_reasoning(
    store: TrunkStore,
    *,
    index: int,
) -> None:
    store.write_commitment(
        _reasoning_commitment(
            index=index,
        )
    )


def _write_prior_prose(
    store: TrunkStore,
    *,
    text: str,
    global_sequence_index: int,
) -> Commitment:
    commitment = Commitment(
        commitment_id=(
            "v8_11_prior_prose_"
            f"{global_sequence_index}"
        ),
        text=text,
        node_key=(
            "canopy_node_prior_section_"
            f"{global_sequence_index}"
        ),
        depth=1,
        cycle=10 + global_sequence_index,
        type_tag="canopy_prose",
        global_sequence_index=(
            global_sequence_index
        ),
        embedding=_unit_vector(),
    )
    store.write_commitment(commitment)
    return commitment


def _build_writing_prompt(
    store: TrunkStore,
    *,
    top_k: int,
    global_sequence_index: int = 0,
    total_units: int = 3,
):
    node_id = (
        "canopy_node_abcdef"
        f"{global_sequence_index + 123456:06d}"
    )

    with _prompt_contract_probe() as observed:
        result = build_canopy_writing_prompt(
            canopy_node=CanopyNode(
                node_id=node_id,
                label=(
                    "The installer section "
                    f"{global_sequence_index + 1}"
                ),
                unit_type="scene",
                sequence_index=(
                    global_sequence_index + 1
                ),
            ),
            global_sequence_index=(
                global_sequence_index
            ),
            total_units=total_units,
            trunk_store=store,
            embed_callable=(
                lambda _text: _unit_vector()
            ),
            top_k=top_k,
            search_top_k=top_k,
            root_node_key=ROOT_NODE_KEY,
        )

    assert observed["anchor_calls"] == 1
    assert observed["canon_calls"] == 1
    assert observed["anchor_store"] is store
    assert observed["canon_store"] is store
    assert observed["root_node_keys"] == [
        ROOT_NODE_KEY
    ]

    return node_id, result


def test_canopy_node_id_removed_from_model_prompt() -> None:
    store = TrunkStore(":memory:")
    _write_core_facts(store)
    _write_reasoning(
        store,
        index=1,
    )

    node_id, result = _build_writing_prompt(
        store,
        top_k=1,
    )

    assert not result.blocking_flags
    assert node_id not in result.prompt_text
    assert "canopy_node_id:" not in result.prompt_text
    assert (
        result.prompt_record["canopy_node_id"]
        == node_id
    )

    store.close()


def test_reasoning_metadata_removed_from_writing_prompt() -> None:
    store = TrunkStore(":memory:")
    _write_core_facts(store)

    for index in range(1, 4):
        _write_reasoning(
            store,
            index=index,
        )

    _node_id, result = _build_writing_prompt(
        store,
        top_k=3,
    )

    assert not result.blocking_flags
    assert len(result.relevant_commitments) == 3

    assert "commitment_id:" not in result.prompt_text
    assert "node_key:" not in result.prompt_text
    assert "type_tag:" not in result.prompt_text
    assert "score:" not in result.prompt_text

    for index in range(1, 4):
        assert (
            f"[RELEVANT_REASONING {index}]"
            in result.prompt_text
        )
        assert (
            f"Established reasoning passage {index}"
            in result.prompt_text
        )

    for record in result.relevant_commitments:
        assert record["commitment_id"]
        assert record["node_key"]
        assert record["type_tag"] == "reasoning"
        assert isinstance(
            record["score"],
            float,
        )
        assert record["text"]

    store.close()


def test_reasoning_metadata_removed_from_core_facts_prompt() -> None:
    commitments = [
        _reasoning_commitment(
            index=1,
        ),
        _reasoning_commitment(
            index=2,
        ),
    ]

    result = build_core_facts_extraction_prompt(
        artifact_objective=(
            "Write a comic story about the first "
            "Wi-Fi installation at a magical school."
        ),
        commitments=commitments,
    )

    assert not result.blocking_flags

    for commitment in commitments:
        assert (
            commitment.commitment_id
            not in result.prompt_text
        )
        assert (
            commitment.node_key
            not in result.prompt_text
        )
        assert commitment.text in result.prompt_text

    assert "commitment_id:" not in result.prompt_text
    assert "node_key:" not in result.prompt_text
    assert "cycle:" not in result.prompt_text
    assert "\ntext:\n" not in result.prompt_text

    assert (
        result.prompt_record[
            "reasoning_commitment_ids"
        ]
        == [
            commitment.commitment_id
            for commitment in commitments
        ]
    )
    assert (
        result.prompt_record[
            "reasoning_node_keys"
        ]
        == [
            commitment.node_key
            for commitment in commitments
        ]
    )


def test_prior_prompt_view_strips_identifier_without_mutating_store() -> None:
    store = TrunkStore(":memory:")
    _write_core_facts(store)
    _write_reasoning(
        store,
        index=1,
    )

    leaked_identifier = "canopy_node_abcdef123456"
    original_prior_text = (
        "The installer followed "
        f"{leaked_identifier} into the corridor."
    )

    prior_commitment = _write_prior_prose(
        store,
        text=original_prior_text,
        global_sequence_index=0,
    )

    _node_id, result = _build_writing_prompt(
        store,
        top_k=1,
        global_sequence_index=1,
    )

    assert not result.blocking_flags
    assert leaked_identifier not in result.prompt_text
    assert (
        "The installer followed into the corridor."
        in result.prompt_text
    )
    assert (
        "v8_11_prior_block_identifier_stripped:"
        f"{leaked_identifier}"
        in result.warning_flags
    )

    stored_prior = (
        store.get_immediate_prior_commitment(1)
    )

    assert stored_prior is not None
    assert (
        stored_prior.commitment_id
        == prior_commitment.commitment_id
    )
    assert stored_prior.text == original_prior_text
    assert leaked_identifier in stored_prior.text

    store.close()


def test_identifier_stripping_repairs_whitespace() -> None:
    leaked_identifier = "canopy_node_abcdef123456"
    source_text = (
        f"as {leaked_identifier} said , it held"
    )

    cleaned_text, matches = (
        strip_internal_identifiers_for_export(
            source_text
        )
    )

    assert cleaned_text == "as said, it held"
    assert matches == [
        leaked_identifier,
    ]


def test_clean_text_remains_byte_identical() -> None:
    source_text = (
        "  Preserve  these   spaces , exactly.\r\n"
        "\tAnd preserve this indentation too."
    )

    cleaned_text, matches = (
        strip_internal_identifiers_for_export(
            source_text
        )
    )

    assert cleaned_text == source_text
    assert matches == []


def test_whitespace_repair_is_limited_to_changed_lines() -> None:
    leaked_identifier = "canopy_node_abcdef123456"
    source_text = (
        "  as "
        f"{leaked_identifier}"
        " said , it held\n"
        "Untouched  spacing , remains exactly."
    )

    cleaned_text, matches = (
        strip_internal_identifiers_for_export(
            source_text
        )
    )

    assert cleaned_text == (
        "  as said, it held\n"
        "Untouched  spacing , remains exactly."
    )
    assert matches == [
        leaked_identifier,
    ]


def test_section_numbering_and_final_signal() -> None:
    first_store = TrunkStore(":memory:")
    _write_core_facts(first_store)
    _write_reasoning(
        first_store,
        index=1,
    )

    _node_id, first_result = (
        _build_writing_prompt(
            first_store,
            top_k=1,
            global_sequence_index=0,
            total_units=3,
        )
    )

    assert not first_result.blocking_flags
    assert "— section 1 of 3" in first_result.prompt_text
    assert (
        "This is the final section of the artifact."
        not in first_result.prompt_text
    )
    assert (
        first_result.prompt_record[
            "final_section_signal_injected"
        ]
        is False
    )

    first_store.close()

    middle_store = TrunkStore(":memory:")
    _write_core_facts(middle_store)
    _write_reasoning(
        middle_store,
        index=1,
    )
    _write_prior_prose(
        middle_store,
        text="The first section ends in the corridor.",
        global_sequence_index=0,
    )

    _node_id, middle_result = (
        _build_writing_prompt(
            middle_store,
            top_k=1,
            global_sequence_index=1,
            total_units=3,
        )
    )

    assert not middle_result.blocking_flags
    assert "— section 2 of 3" in middle_result.prompt_text
    assert (
        "This is the final section of the artifact."
        not in middle_result.prompt_text
    )
    assert (
        middle_result.prompt_record[
            "final_section_signal_injected"
        ]
        is False
    )

    middle_store.close()

    final_store = TrunkStore(":memory:")
    _write_core_facts(final_store)
    _write_reasoning(
        final_store,
        index=1,
    )
    _write_prior_prose(
        final_store,
        text="The second section reaches the climax.",
        global_sequence_index=1,
    )

    _node_id, final_result = (
        _build_writing_prompt(
            final_store,
            top_k=1,
            global_sequence_index=2,
            total_units=3,
        )
    )

    assert not final_result.blocking_flags
    assert "— section 3 of 3" in final_result.prompt_text
    assert (
        "This is the final section of the artifact."
        in final_result.prompt_text
    )
    assert (
        "Bring it to its\n"
        "intended conclusion."
        in final_result.prompt_text
    )
    assert (
        "Do not introduce new threads or set up\n"
        "further sections."
        in final_result.prompt_text
    )
    assert (
        final_result.prompt_record[
            "final_section_signal_injected"
        ]
        is True
    )

    final_store.close()


def run_all() -> None:
    test_canopy_node_id_removed_from_model_prompt()
    test_reasoning_metadata_removed_from_writing_prompt()
    test_reasoning_metadata_removed_from_core_facts_prompt()
    test_prior_prompt_view_strips_identifier_without_mutating_store()
    test_identifier_stripping_repairs_whitespace()
    test_clean_text_remains_byte_identical()
    test_whitespace_repair_is_limited_to_changed_lines()
    test_section_numbering_and_final_signal()

    print(
        "PASS: "
        "v8_11_identifier_leak_root_cause_smoke "
        "B1/B2/B3/B4/B5/B6 complete"
    )


if __name__ == "__main__":
    run_all()