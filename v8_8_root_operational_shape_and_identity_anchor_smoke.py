from __future__ import annotations

from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from typing import Any

from crankshaft_agent_prompt_builder import (
    build_leaf_execution_prompt,
    build_seed_conductor_prompt,
    build_seed_decomposition_prompt,
)
from crankshaft_reasoning_anchor import (
    REASONING_ANCHOR_SENTINEL_KEY,
    REASONING_ANCHOR_TYPE_TAG,
    build_reasoning_anchor_extraction_prompt,
    get_reasoning_anchor,
    parse_reasoning_anchor_response,
    write_reasoning_anchor_commitment,
)
from crankshaft_trunk_store import TrunkStore


CAUSAL_OBJECTIVE = (
    "Write a comic short story about a nonmagical cable technician "
    "installing Hogwarts' first high-speed Wi-Fi network."
)

ANCHOR_RESPONSE = """OPERATIONAL SHAPE:
1. The technician arrives at the castle and meets the school representative.
2. They inspect the requested Wi-Fi locations and locate the service entrance.
3. The technician retrieves cable and equipment and plans the installation route.
4. Magical obstacles disrupt the cable run and equipment installation.
5. The technician and school staff solve the practical interference problems.
6. The technician tests the network and confirms that the installation works.
7. One unexplained connection remains as a small mystery hook.

IDENTITY ELEMENTS:
- The cable technician's name is Daniel Mercer.
- Daniel Mercer is nonmagical and initially believes this is an ordinary service call.
"""


def _node(
    node_id: str,
    label: str,
    *,
    description: str = "",
    depth: int = 0,
    parent_node_id: str = "",
    child_node_ids: list[str] | None = None,
    metadata: dict[str, Any] | None = None,
) -> SimpleNamespace:
    return SimpleNamespace(
        objective_node_id=node_id,
        label=label,
        description=description,
        depth=depth,
        parent_objective_node_id=parent_node_id,
        child_objective_node_ids=list(
            child_node_ids or []
        ),
        metadata=dict(metadata or {}),
    )


def _read_source(filename: str) -> str:
    path = Path(filename)

    assert path.exists(), (
        f"Missing required source file: {filename}"
    )

    return path.read_text(
        encoding="utf-8"
    )


def _source_slice(
    source: str,
    start_marker: str,
    end_marker: str,
) -> str:
    start_index = source.find(start_marker)

    assert start_index >= 0, (
        f"Missing source marker: {start_marker}"
    )

    end_index = source.find(
        end_marker,
        start_index + len(start_marker),
    )

    assert end_index >= 0, (
        f"Missing source end marker: {end_marker}"
    )

    return source[start_index:end_index]


def test_anchor_extraction_prompt_is_blind_and_operational() -> None:
    result = build_reasoning_anchor_extraction_prompt(
        artifact_objective=CAUSAL_OBJECTIVE,
    )

    assert not result.blocking_flags
    assert result.prompt_record[
        "read_mode"
    ] == "blind_objective_only"
    assert (
        result.prompt_record[
            "reads_trunk_commitments"
        ]
        is False
    )
    assert (
        result.prompt_record[
            "uses_similarity_search"
        ]
        is False
    )

    normalized_prompt = " ".join(
        result.prompt_text.split()
    )

    assert CAUSAL_OBJECTIVE in normalized_prompt
    assert (
        "What operational sequence does actually"
        in normalized_prompt
    )
    assert (
        "what concrete sequence of events, decisions, or steps"
        in normalized_prompt
    )
    assert "DECIDE it now" in normalized_prompt
    assert (
        "Do not return thematic categories"
        in normalized_prompt
    )
    assert "OPERATIONAL SHAPE:" in normalized_prompt
    assert "IDENTITY ELEMENTS:" in normalized_prompt


def test_anchor_parser_accepts_bounded_operational_shape() -> None:
    parsed = parse_reasoning_anchor_response(
        ANCHOR_RESPONSE
    )

    assert parsed.succeeded
    assert not parsed.blocking_flags
    assert len(parsed.operational_steps) == 7
    assert len(parsed.identity_elements) == 2
    assert parsed.identity_none_declared is False

    assert (
        parsed.operational_steps[0]
        == (
            "The technician arrives at the castle and "
            "meets the school representative."
        )
    )
    assert (
        parsed.identity_elements[0]
        == (
            "The cable technician's name is "
            "Daniel Mercer."
        )
    )
    assert "OPERATIONAL SHAPE:" in parsed.anchor_text
    assert "IDENTITY ELEMENTS:" in parsed.anchor_text
    assert "Daniel Mercer" in parsed.anchor_text


def test_anchor_parser_accepts_explicit_none_identity() -> None:
    parsed = parse_reasoning_anchor_response(
        """OPERATIONAL SHAPE:
1. Gather the required source material.
2. Organize it into the requested deliverable.
3. Verify the result against the objective.

IDENTITY ELEMENTS:
- NONE
"""
    )

    assert parsed.succeeded
    assert parsed.identity_elements == []
    assert parsed.identity_none_declared is True
    assert "IDENTITY ELEMENTS:\n- NONE" in (
        parsed.anchor_text
    )


def test_anchor_parser_fails_loudly_on_malformed_output() -> None:
    empty = parse_reasoning_anchor_response("")

    assert not empty.succeeded
    assert (
        "v8_8_empty_reasoning_anchor_response"
        in empty.blocking_flags
    )

    too_short = parse_reasoning_anchor_response(
        """OPERATIONAL SHAPE:
1. Explore the objective.

IDENTITY ELEMENTS:
- NONE
"""
    )

    assert not too_short.succeeded
    assert (
        "v8_8_operational_step_count_below_minimum"
        in too_short.blocking_flags
    )

    missing_identity = parse_reasoning_anchor_response(
        """OPERATIONAL SHAPE:
1. Gather the source material.
2. Produce the requested result.
"""
    )

    assert not missing_identity.succeeded
    assert (
        "v8_8_missing_identity_elements_section"
        in missing_identity.blocking_flags
    )


def test_anchor_storage_is_exact_key_nonembedded_and_superseding() -> None:
    with TemporaryDirectory() as temp_directory:
        db_path = (
            Path(temp_directory)
            / "v8_8_reasoning_anchor.db"
        )
        store = TrunkStore(db_path)

        try:
            first = write_reasoning_anchor_commitment(
                trunk_store=store,
                anchor_response_text=ANCHOR_RESPONSE,
                cycle=1,
                commitment_id_factory=(
                    lambda: "v8_8_anchor_first"
                ),
            )

            assert first.succeeded
            assert first.active_retrievable_after_write
            assert (
                first.commitment_id
                == "v8_8_anchor_first"
            )

            active = get_reasoning_anchor(store)

            assert active is not None
            assert (
                active.node_key
                == REASONING_ANCHOR_SENTINEL_KEY
            )
            assert (
                active.type_tag
                == REASONING_ANCHOR_TYPE_TAG
            )
            assert active.embedding is None
            assert active.global_sequence_index is None
            assert active.superseded_by is None
            assert "Daniel Mercer" in active.text

            second_response = ANCHOR_RESPONSE.replace(
                "Daniel Mercer",
                "Martin Bell",
            )
            second = write_reasoning_anchor_commitment(
                trunk_store=store,
                anchor_response_text=second_response,
                cycle=2,
                commitment_id_factory=(
                    lambda: "v8_8_anchor_second"
                ),
            )

            assert second.succeeded
            assert (
                second.superseded_commitment_ids
                == ["v8_8_anchor_first"]
            )

            exact_key_records = store.read_by_node_key(
                REASONING_ANCHOR_SENTINEL_KEY
            )
            active_records = [
                commitment
                for commitment in exact_key_records
                if commitment.superseded_by is None
            ]

            assert len(exact_key_records) == 2
            assert len(active_records) == 1
            assert (
                active_records[0].commitment_id
                == "v8_8_anchor_second"
            )
            assert "Martin Bell" in active_records[0].text
            assert active_records[0].embedding is None
            assert (
                active_records[0].global_sequence_index
                is None
            )

            first_record = next(
                commitment
                for commitment in exact_key_records
                if (
                    commitment.commitment_id
                    == "v8_8_anchor_first"
                )
            )

            assert (
                first_record.superseded_by
                == "v8_8_anchor_second"
            )
        finally:
            store.close()


def test_seed_decomposition_receives_operational_anchor() -> None:
    reasoning_root = _node(
        "reasoning_root",
        "The First Wi-Fi at Hogwarts",
        description=CAUSAL_OBJECTIVE,
        depth=0,
    )

    result = build_seed_decomposition_prompt(
        node=reasoning_root,
        artifact_type="comic short story",
        reasoning_anchor=ANCHOR_RESPONSE,
    )

    assert result.built
    assert not result.blocking_flags
    assert ANCHOR_RESPONSE in result.prompt_text
    assert (
        "fixed for this entire run"
        in result.prompt_text
    )
    assert (
        "Do not default to broad thematic categories"
        in result.prompt_text
    )
    assert (
        "events, decisions, steps, dependencies, or responsibilities"
        in result.prompt_text
    )

    metadata = result.prompt_record.metadata

    assert metadata[
        "v8_8_reasoning_anchor_present"
    ] is True
    assert metadata[
        "v8_8_seed_decomposition_operationally_shaped"
    ] is True
    assert metadata[
        "v8_8_seed_decomposition_identity_anchored"
    ] is True
    assert metadata[
        "v8_8_seed_decomposition_reads_trunk"
    ] is False
    assert metadata[
        "v8_8_seed_decomposition_uses_similarity_search"
    ] is False


def test_seed_conductor_weigh_receives_identical_anchor() -> None:
    branch = _node(
        "branch_installation",
        "Installation Process",
        description=(
            "Own the physical installation sequence."
        ),
        depth=1,
        parent_node_id="reasoning_root",
    )
    reasoning_root = _node(
        "reasoning_root",
        "The First Wi-Fi at Hogwarts",
        description=CAUSAL_OBJECTIVE,
        depth=0,
        child_node_ids=["branch_installation"],
    )
    seed = _node(
        "seed_node",
        "Seed",
        depth=0,
    )
    tree = SimpleNamespace(
        nodes_by_id={
            "reasoning_root": reasoning_root,
            "branch_installation": branch,
        }
    )

    result = build_seed_conductor_prompt(
        seed_node=seed,
        story_outline_node=reasoning_root,
        child_nodes=[branch],
        child_contribution_index=[],
        seed_check_count=3,
        artifact_type="comic short story",
        objective_tree=tree,
        reasoning_anchor=ANCHOR_RESPONSE,
    )

    assert result.built
    assert not result.blocking_flags
    assert ANCHOR_RESPONSE in result.prompt_text
    assert (
        "When weighing MATURE, "
        "SUBDIVIDE_EXISTING_CHILD, or WIDEN"
        in result.prompt_text
    )
    assert (
        "has drifted into exploration"
        in result.prompt_text
    )
    assert (
        "Do not invent or alter identity elements"
        in result.prompt_text
    )

    metadata = result.prompt_record.metadata

    assert metadata[
        "v8_8_reasoning_anchor_present"
    ] is True
    assert metadata[
        "v8_8_seed_weigh_anchor_checked"
    ] is True
    assert metadata[
        "v8_8_seed_anchor_reads_broad_trunk"
    ] is False
    assert metadata[
        "v8_8_seed_anchor_uses_similarity_search"
    ] is False


def test_leaf_prompt_receives_anchor_as_hard_constraint() -> None:
    parent = _node(
        "branch_installation",
        "Installation Process",
        depth=1,
    )
    leaf = _node(
        "leaf_arrival",
        "Technician Arrival",
        description=(
            "Establish the ordinary service-call viewpoint."
        ),
        depth=2,
        parent_node_id="branch_installation",
    )
    packet = {
        "v7_5_retrieval_packet": True,
        "retrieved_commitments": [],
        "v8_8_reasoning_anchor_required": True,
        "v8_8_reasoning_anchor_present": True,
        "v8_8_reasoning_anchor_text": (
            ANCHOR_RESPONSE
        ),
        "v8_8_reasoning_anchor_commitment_id": (
            "v8_8_anchor_first"
        ),
        "v8_8_reasoning_anchor_packet": {
            "available": True,
            "anchor_text": ANCHOR_RESPONSE,
            "commitment_id": (
                "v8_8_anchor_first"
            ),
            "blocking_flags": [],
        },
    }

    result = build_leaf_execution_prompt(
        node=leaf,
        parent_node=parent,
        task_description=(
            "Reason through the technician's arrival "
            "and first practical inspection."
        ),
        parent_context=(
            "The job begins as an ordinary cable "
            "installation."
        ),
        artifact_type="reasoning contribution",
        retrieval_packet=packet,
    )

    assert result.built
    assert not result.blocking_flags
    assert ANCHOR_RESPONSE in result.prompt_text
    assert (
        "This applies to every leaf, not just this one."
        in result.prompt_text
    )
    assert (
        "Do not invent, rename, or alter an identity element"
        in result.prompt_text
    )
    assert (
        "rather than exploring interesting tangents"
        in result.prompt_text
    )

    metadata = result.prompt_record.metadata

    assert metadata[
        "v8_8_reasoning_anchor_required"
    ] is True
    assert metadata[
        "v8_8_reasoning_anchor_present"
    ] is True
    assert metadata[
        "v8_8_leaf_anchor_checked"
    ] is True
    assert metadata[
        "v8_8_leaf_anchor_hard_constraint"
    ] is True
    assert metadata[
        "v8_8_leaf_anchor_reads_broad_trunk"
    ] is False
    assert metadata[
        "v8_8_leaf_anchor_uses_similarity_search"
    ] is False


def test_leaf_prompt_blocks_when_required_anchor_is_missing() -> None:
    parent = _node(
        "branch_installation",
        "Installation Process",
        depth=1,
    )
    leaf = _node(
        "leaf_arrival",
        "Technician Arrival",
        depth=2,
        parent_node_id="branch_installation",
    )
    packet = {
        "v7_5_retrieval_packet": True,
        "retrieved_commitments": [],
        "v8_8_reasoning_anchor_required": True,
        "v8_8_reasoning_anchor_present": False,
        "v8_8_reasoning_anchor_text": "",
        "v8_8_reasoning_anchor_packet": {
            "available": False,
            "anchor_text": "",
            "commitment_id": "",
            "blocking_flags": [
                "v8_8_active_reasoning_anchor_missing"
            ],
        },
    }

    result = build_leaf_execution_prompt(
        node=leaf,
        parent_node=parent,
        task_description=(
            "Reason through the technician's arrival."
        ),
        parent_context="Service call begins.",
        retrieval_packet=packet,
    )

    assert not result.built
    assert result.blocking_flags
    assert (
        "v8_8_active_reasoning_anchor_missing"
        in result.blocking_flags
    )


def test_ui_wiring_is_exact_key_bounded_and_visible() -> None:
    source = _read_source(
        "crankshaft_ui.py"
    )

    exact_key_reader = _source_slice(
        source,
        "    def _v8_8_reasoning_anchor_packet(",
        "    def _build_v7_5_retrieval_packet(",
    )

    assert "get_reasoning_anchor(" in exact_key_reader
    assert "search_by_vector(" not in exact_key_reader
    assert ".read_all(" not in exact_key_reader
    assert (
        '"fixed_node_key_exact_match"'
        in exact_key_reader
    )
    assert (
        '"reads_broad_trunk": False'
        in exact_key_reader
    )
    assert (
        '"uses_similarity_search": False'
        in exact_key_reader
    )

    germination = _source_slice(
        source,
        "    def _run_seed_decomposition_provider_call(",
        "    def _start_seed_decomposition_worker_if_needed(",
    )

    assert (
        "build_reasoning_anchor_extraction_prompt("
        in germination
    )
    assert (
        "write_reasoning_anchor_commitment("
        in germination
    )
    assert "get_reasoning_anchor(" in germination
    assert (
        "build_seed_decomposition_prompt("
        in germination
    )
    assert "reasoning_anchor=anchor_text" in germination
    assert (
        "v8_8_germination_blocked_before_seed_call"
        in germination
    )
    assert germination.find(
        "build_reasoning_anchor_extraction_prompt("
    ) < germination.find(
        "build_seed_decomposition_prompt("
    )

    assert (
        "reasoning_anchor_packet = ("
        in source
    )
    assert (
        "reasoning_anchor=reasoning_anchor_text"
        in source
    )
    assert (
        '"v8_8_seed_provider_call_suppressed": True'
        in source
    )

    assert (
        '"v8_8_reasoning_anchor_required": True'
        in source
    )
    assert (
        '"v8_8_similarity_retrieval_remains_separate": True'
        in source
    )

    assert (
        "self.v8_8_reasoning_anchor_decision_records"
        in source
    )
    assert (
        "def _v8_8_reasoning_anchor_status_report("
        in source
    )
    assert (
        '"seed_weigh_reference_count"'
        in source
    )
    assert (
        '"leaf_execution_reference_count"'
        in source
    )
    assert (
        '"decision_points_missing_anchor_count"'
        in source
    )
    assert (
        '"v8_8_reasoning_anchor_status_report": ('
        in source
    )


def test_reasoning_anchor_module_is_universal() -> None:
    source = _read_source(
        "crankshaft_reasoning_anchor.py"
    )

    assert "Hogwarts" not in source
    assert "Wi-Fi" not in source
    assert "short story" not in source
    assert "per-deliverable-type" not in source

    assert REASONING_ANCHOR_SENTINEL_KEY in source
    assert REASONING_ANCHOR_TYPE_TAG in source
    assert "embedding=None" in source
    assert "global_sequence_index=None" in source


def main() -> None:
    test_anchor_extraction_prompt_is_blind_and_operational()
    test_anchor_parser_accepts_bounded_operational_shape()
    test_anchor_parser_accepts_explicit_none_identity()
    test_anchor_parser_fails_loudly_on_malformed_output()
    test_anchor_storage_is_exact_key_nonembedded_and_superseding()
    test_seed_decomposition_receives_operational_anchor()
    test_seed_conductor_weigh_receives_identical_anchor()
    test_leaf_prompt_receives_anchor_as_hard_constraint()
    test_leaf_prompt_blocks_when_required_anchor_is_missing()
    test_ui_wiring_is_exact_key_bounded_and_visible()
    test_reasoning_anchor_module_is_universal()

    print(
        "PASS: "
        "v8_8_root_operational_shape_and_identity_anchor_smoke"
    )


if __name__ == "__main__":
    main()