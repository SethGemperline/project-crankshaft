from __future__ import annotations

from tempfile import TemporaryDirectory
from typing import Any

from crankshaft_canon_facts import (
    CANON_RESOLUTION_FORM_CARRY,
    CANON_RESOLUTION_FORM_FACT,
    CANON_RESOLUTION_FORM_RESOLVE,
    get_active_canon_facts,
    require_canon_fact_lineage,
    write_origin_canon_fact,
    write_reconciled_canon_fact,
)
from crankshaft_trunk_store import TrunkStore


def _write_origin(
    trunk_store: TrunkStore,
    *,
    node_key: str,
    fact_text: str,
    cycle: int,
    commitment_id: str,
):
    result = write_origin_canon_fact(
        trunk_store,
        node_key=node_key,
        fact_text=fact_text,
        depth=3,
        cycle=cycle,
        commitment_id_factory=lambda: commitment_id,
    )

    assert result.succeeded
    assert result.written
    assert not result.skipped_duplicate
    assert result.commitment is not None
    assert result.lineage is not None

    return result.commitment


def _commitments_by_id(
    trunk_store: TrunkStore,
    node_key: str,
) -> dict[str, Any]:
    return {
        commitment.commitment_id: commitment
        for commitment in trunk_store.read_by_node_key(
            node_key
        )
    }


def test_carry_and_idempotence(
    trunk_store: TrunkStore,
) -> None:
    parent_key = "canon_parent_carry"
    child_key = "canon_child_carry"

    source = _write_origin(
        trunk_store,
        node_key=child_key,
        fact_text=(
            "Jack arrives in a blue service van."
        ),
        cycle=1,
        commitment_id="carry_source",
    )
    unrelated = _write_origin(
        trunk_store,
        node_key=child_key,
        fact_text=(
            "Jack carries a coil of cable."
        ),
        cycle=1,
        commitment_id="carry_unrelated",
    )

    record = {
        "record_index": 1,
        "resolution_form": "CARRY",
        # This text must be ignored for CARRY.
        "fact_text": "MODEL TEXT MUST NOT BE USED.",
        "winning_alias": "F1",
        "source_aliases": ["F1"],
        "superseded_aliases": ["F1"],
        "accounted_aliases": ["F1"],
    }

    result = write_reconciled_canon_fact(
        trunk_store,
        parent_node_key=parent_key,
        parent_depth=2,
        cycle=4,
        reconciliation_record=record,
        alias_to_commitment_id={
            "F1": source.commitment_id,
        },
        scope_node_keys=[
            parent_key,
            child_key,
        ],
        commitment_id_factory=lambda: "carry_parent_fact",
    )

    assert result.succeeded
    assert result.written
    assert not result.skipped_idempotent
    assert result.resolution_form == (
        CANON_RESOLUTION_FORM_CARRY
    )
    assert result.commitment is not None
    assert result.lineage is not None

    # CARRY copies the stored source text byte-for-byte.
    assert result.commitment.text == source.text
    assert (
        result.commitment.text
        != record["fact_text"]
    )
    assert result.commitment.node_key == parent_key
    assert result.commitment.depth == 2
    assert result.commitment.cycle == 4
    assert result.commitment.embedding is None

    assert result.source_commitment_ids == [
        source.commitment_id
    ]
    assert result.superseded_commitment_ids == [
        source.commitment_id
    ]

    lineage = require_canon_fact_lineage(
        trunk_store,
        result.commitment_id,
    )

    assert (
        lineage.resolution_form
        == CANON_RESOLUTION_FORM_CARRY
    )
    assert lineage.source_commitment_ids == [
        source.commitment_id
    ]
    assert lineage.superseded_commitment_ids == [
        source.commitment_id
    ]
    assert lineage.node_key == parent_key
    assert lineage.cycle == 4

    child_commitments = _commitments_by_id(
        trunk_store,
        child_key,
    )

    assert (
        child_commitments[
            source.commitment_id
        ].superseded_by
        == result.commitment_id
    )

    # Targeted supersession leaves unrelated canon active.
    assert (
        child_commitments[
            unrelated.commitment_id
        ].superseded_by
        is None
    )
    assert [
        fact.commitment_id
        for fact in get_active_canon_facts(
            trunk_store,
            child_key,
        )
    ] == [unrelated.commitment_id]

    parent_active = get_active_canon_facts(
        trunk_store,
        parent_key,
    )
    assert len(parent_active) == 1
    assert (
        parent_active[0].commitment_id
        == result.commitment_id
    )

    # Repeating the same reconciliation must not attempt to
    # supersede the already-superseded source again.
    repeated = write_reconciled_canon_fact(
        trunk_store,
        parent_node_key=parent_key,
        parent_depth=2,
        cycle=5,
        reconciliation_record=record,
        alias_to_commitment_id={
            "F1": source.commitment_id,
        },
        scope_node_keys=[
            parent_key,
            child_key,
        ],
        commitment_id_factory=lambda: (
            "carry_duplicate_must_not_write"
        ),
    )

    assert repeated.succeeded
    assert not repeated.written
    assert repeated.skipped_idempotent
    assert (
        repeated.existing_commitment_id
        == result.commitment_id
    )
    assert (
        repeated.commitment_id
        == result.commitment_id
    )
    assert (
        "v8_13_reconciliation_idempotent_skip"
        in repeated.warning_flags
    )

    parent_after_repeat = get_active_canon_facts(
        trunk_store,
        parent_key,
    )
    assert len(parent_after_repeat) == 1


def test_resolve_verbatim_winner(
    trunk_store: TrunkStore,
) -> None:
    parent_key = "canon_parent_resolve"
    child_a_key = "canon_child_resolve_a"
    child_b_key = "canon_child_resolve_b"

    winner = _write_origin(
        trunk_store,
        node_key=child_a_key,
        fact_text=(
            "The castle has no existing internet connection."
        ),
        cycle=2,
        commitment_id="resolve_winner",
    )
    loser = _write_origin(
        trunk_store,
        node_key=child_b_key,
        fact_text=(
            "The castle already has a working internet connection."
        ),
        cycle=2,
        commitment_id="resolve_loser",
    )
    unrelated = _write_origin(
        trunk_store,
        node_key=child_b_key,
        fact_text=(
            "The network room is beneath the library."
        ),
        cycle=2,
        commitment_id="resolve_unrelated",
    )

    record = {
        "record_index": 1,
        "resolution_form": "RESOLVE",
        # RESOLVE must also ignore model-written replacement text.
        "fact_text": "A rewritten compromise.",
        "winning_alias": "F1",
        "source_aliases": ["F1"],
        "superseded_aliases": [
            "F1",
            "F2",
        ],
        "accounted_aliases": [
            "F1",
            "F2",
        ],
    }

    result = write_reconciled_canon_fact(
        trunk_store,
        parent_node_key=parent_key,
        parent_depth=2,
        cycle=6,
        reconciliation_record=record,
        alias_to_commitment_id={
            "F1": winner.commitment_id,
            "F2": loser.commitment_id,
        },
        scope_node_keys=[
            parent_key,
            child_a_key,
            child_b_key,
        ],
        commitment_id_factory=lambda: (
            "resolve_parent_fact"
        ),
    )

    assert result.succeeded
    assert result.written
    assert not result.skipped_idempotent
    assert result.resolution_form == (
        CANON_RESOLUTION_FORM_RESOLVE
    )
    assert result.commitment is not None

    # The winning candidate survives verbatim.
    assert result.commitment.text == winner.text
    assert (
        result.commitment.text
        != record["fact_text"]
    )

    lineage = require_canon_fact_lineage(
        trunk_store,
        result.commitment_id,
    )

    assert (
        lineage.resolution_form
        == CANON_RESOLUTION_FORM_RESOLVE
    )
    assert lineage.source_commitment_ids == [
        winner.commitment_id
    ]
    assert lineage.superseded_commitment_ids == [
        winner.commitment_id,
        loser.commitment_id,
    ]

    child_a_commitments = _commitments_by_id(
        trunk_store,
        child_a_key,
    )
    child_b_commitments = _commitments_by_id(
        trunk_store,
        child_b_key,
    )

    assert (
        child_a_commitments[
            winner.commitment_id
        ].superseded_by
        == result.commitment_id
    )
    assert (
        child_b_commitments[
            loser.commitment_id
        ].superseded_by
        == result.commitment_id
    )
    assert (
        child_b_commitments[
            unrelated.commitment_id
        ].superseded_by
        is None
    )

    assert [
        fact.commitment_id
        for fact in get_active_canon_facts(
            trunk_store,
            child_b_key,
        )
    ] == [unrelated.commitment_id]


def test_fact_new_wording_and_idempotence(
    trunk_store: TrunkStore,
) -> None:
    parent_key = "canon_parent_fact"
    child_a_key = "canon_child_fact_a"
    child_b_key = "canon_child_fact_b"

    source = _write_origin(
        trunk_store,
        node_key=child_a_key,
        fact_text=(
            "Only the headmistress has a key to the network room."
        ),
        cycle=3,
        commitment_id="fact_source",
    )
    replaced = _write_origin(
        trunk_store,
        node_key=child_b_key,
        fact_text=(
            "The groundskeeper may enter the network room freely."
        ),
        cycle=3,
        commitment_id="fact_replaced",
    )

    reconciled_text = (
        "The headmistress alone may authorize entry "
        "to the network room."
    )
    record = {
        "record_index": 1,
        "resolution_form": "FACT",
        "fact_text": reconciled_text,
        "winning_alias": "",
        "source_aliases": ["F1"],
        "superseded_aliases": [
            "F1",
            "F2",
        ],
        "accounted_aliases": [
            "F1",
            "F2",
        ],
    }

    result = write_reconciled_canon_fact(
        trunk_store,
        parent_node_key=parent_key,
        parent_depth=1,
        cycle=7,
        reconciliation_record=record,
        alias_to_commitment_id={
            "F1": source.commitment_id,
            "F2": replaced.commitment_id,
        },
        scope_node_keys=[
            parent_key,
            child_a_key,
            child_b_key,
        ],
        commitment_id_factory=lambda: (
            "fact_parent_reconciliation"
        ),
    )

    assert result.succeeded
    assert result.written
    assert not result.skipped_idempotent
    assert result.resolution_form == (
        CANON_RESOLUTION_FORM_FACT
    )
    assert result.commitment is not None
    assert result.commitment.text == reconciled_text
    assert result.commitment.node_key == parent_key
    assert result.commitment.depth == 1
    assert result.commitment.cycle == 7

    lineage = require_canon_fact_lineage(
        trunk_store,
        result.commitment_id,
    )

    assert (
        lineage.resolution_form
        == CANON_RESOLUTION_FORM_FACT
    )
    assert lineage.source_commitment_ids == [
        source.commitment_id
    ]
    assert lineage.superseded_commitment_ids == [
        source.commitment_id,
        replaced.commitment_id,
    ]

    repeated = write_reconciled_canon_fact(
        trunk_store,
        parent_node_key=parent_key,
        parent_depth=1,
        cycle=8,
        reconciliation_record=record,
        alias_to_commitment_id={
            "F1": source.commitment_id,
            "F2": replaced.commitment_id,
        },
        scope_node_keys=[
            parent_key,
            child_a_key,
            child_b_key,
        ],
        commitment_id_factory=lambda: (
            "fact_duplicate_must_not_write"
        ),
    )

    assert repeated.succeeded
    assert not repeated.written
    assert repeated.skipped_idempotent
    assert (
        repeated.existing_commitment_id
        == result.commitment_id
    )
    assert len(
        get_active_canon_facts(
            trunk_store,
            parent_key,
        )
    ) == 1


def test_fail_loud_without_mutation(
    trunk_store: TrunkStore,
) -> None:
    parent_key = "canon_parent_invalid"
    child_key = "canon_child_invalid"

    source = _write_origin(
        trunk_store,
        node_key=child_key,
        fact_text=(
            "Jack parks beside the castle gate."
        ),
        cycle=4,
        commitment_id="invalid_source",
    )

    before_parent = list(
        trunk_store.read_by_node_key(
            parent_key
        )
    )
    before_child = _commitments_by_id(
        trunk_store,
        child_key,
    )

    unknown_alias_result = (
        write_reconciled_canon_fact(
            trunk_store,
            parent_node_key=parent_key,
            parent_depth=2,
            cycle=9,
            reconciliation_record={
                "resolution_form": "CARRY",
                "fact_text": "",
                "winning_alias": "F9",
                "source_aliases": ["F9"],
                "superseded_aliases": ["F9"],
            },
            alias_to_commitment_id={
                "F1": source.commitment_id,
            },
            scope_node_keys=[
                parent_key,
                child_key,
            ],
            commitment_id_factory=lambda: (
                "invalid_unknown_alias"
            ),
        )
    )

    assert not unknown_alias_result.succeeded
    assert not unknown_alias_result.written
    assert not unknown_alias_result.skipped_idempotent
    assert any(
        "v8_13_reconciliation_unknown_alias:F9"
        in blocker
        for blocker
        in unknown_alias_result.blocking_flags
    )

    out_of_scope_result = (
        write_reconciled_canon_fact(
            trunk_store,
            parent_node_key=parent_key,
            parent_depth=2,
            cycle=9,
            reconciliation_record={
                "resolution_form": "CARRY",
                "fact_text": "",
                "winning_alias": "F1",
                "source_aliases": ["F1"],
                "superseded_aliases": ["F1"],
            },
            alias_to_commitment_id={
                "F1": source.commitment_id,
            },
            scope_node_keys=[
                parent_key,
                # Deliberately omit child_key.
            ],
            commitment_id_factory=lambda: (
                "invalid_out_of_scope"
            ),
        )
    )

    assert not out_of_scope_result.succeeded
    assert not out_of_scope_result.written
    assert any(
        "outside scope"
        in blocker
        for blocker
        in out_of_scope_result.blocking_flags
    )

    after_parent = list(
        trunk_store.read_by_node_key(
            parent_key
        )
    )
    after_child = _commitments_by_id(
        trunk_store,
        child_key,
    )

    assert after_parent == before_parent
    assert (
        after_child[
            source.commitment_id
        ].superseded_by
        == before_child[
            source.commitment_id
        ].superseded_by
        is None
    )


def run_smoke() -> None:
    with TemporaryDirectory() as temp_dir:
        trunk_store = TrunkStore(
            f"{temp_dir}/v8_13_3_reconciliation.sqlite3"
        )

        try:
            test_carry_and_idempotence(
                trunk_store
            )
            test_resolve_verbatim_winner(
                trunk_store
            )
            test_fact_new_wording_and_idempotence(
                trunk_store
            )
            test_fail_loud_without_mutation(
                trunk_store
            )
        finally:
            trunk_store.close()

    print(
        "PASS: V8.13.3 reconciliation writer smoke"
    )


if __name__ == "__main__":
    run_smoke()