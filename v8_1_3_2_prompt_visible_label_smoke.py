from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from crankshaft_agent_prompt_builder import (
    build_answer_synthesis_prompt,
    build_coherence_review_prompt,
    build_leaf_execution_prompt,
    build_seed_decomposition_prompt,
    validate_crankshaft_prompt_build_result,
)


@dataclass
class SyntheticNode:
    objective_node_id: str
    label: str
    description: str = ""
    depth: int = 0
    parent_objective_node_id: str = ""
    child_objective_node_ids: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


def _assert_clean_prompt_record(
    *,
    result: Any,
    raw_label: str,
    visible_label: str,
) -> None:
    record = result.prompt_record

    assert record.objective_label == raw_label
    assert record.prompt_visible_label == visible_label
    assert record.prompt_visible_label in result.prompt_text
    assert validate_crankshaft_prompt_build_result(result) == []


def test_leaf_prompt_visible_label_contract() -> None:
    node = SyntheticNode(
        objective_node_id="historical_betrayals",
        label="HISTORICAL_BETRAYALS",
        description="Develop the betrayals behind the school's secret.",
        depth=3,
        parent_objective_node_id="school_secret_history",
    )
    parent_node = SyntheticNode(
        objective_node_id="school_secret_history",
        label="SCHOOL_SECRET_AND_HISTORY",
        description="Develop the school mystery.",
        depth=2,
    )

    result = build_leaf_execution_prompt(
        node=node,
        parent_node=parent_node,
        task_description="Explain the betrayal that shaped the school.",
        parent_context="The parent needs concrete historical cause and effect.",
        artifact_type="event reasoning",
    )

    assert result.built
    assert "Your objective: Historical Betrayals" in result.prompt_text
    assert "Your parent objective: School Secret And History" in result.prompt_text
    assert "Your objective: HISTORICAL_BETRAYALS" not in result.prompt_text
    assert "Your parent objective: SCHOOL_SECRET_AND_HISTORY" not in result.prompt_text

    _assert_clean_prompt_record(
        result=result,
        raw_label="HISTORICAL_BETRAYALS",
        visible_label="Historical Betrayals",
    )


def test_answer_synthesis_prompt_visible_label_contract() -> None:
    node = SyntheticNode(
        objective_node_id="historical_betrayals",
        label="HISTORICAL_BETRAYALS",
        description="Synthesize the betrayal history.",
        depth=3,
        parent_objective_node_id="school_secret_history",
        child_objective_node_ids=["ancient_oath"],
    )
    parent_node = SyntheticNode(
        objective_node_id="school_secret_history",
        label="SCHOOL_SECRET_AND_HISTORY",
        description="Develop the school mystery.",
        depth=2,
    )

    synthesis_packet = {
        "v7_8_synthesis_packet": True,
        "query_node_key": "historical_betrayals",
        "children_commitments": [
            {
                "relationship": "child",
                "node_key": "ancient_oath",
                "node_label": "ANCIENT_OATH",
                "text": "The original oath was broken during a hidden trial.",
                "cycle": 1,
            },
        ],
        "sibling_commitments": [
            {
                "relationship": "sibling",
                "node_key": "magical_costs",
                "node_label": "MAGICAL_COSTS",
                "text": "Magic imposes memory costs when old oaths are invoked.",
                "cycle": 1,
            },
        ],
        "children_count": 1,
        "siblings_count": 1,
        "commitment_count": 2,
        "failure": False,
    }

    result = build_answer_synthesis_prompt(
        node=node,
        parent_node=parent_node,
        objective_interpretation="Unify betrayal history with child reasoning.",
        child_results=[
            {
                "node_label": "Ancient Oath",
                "summary": "The oath explains why the secret still matters.",
            },
        ],
        synthesis_packet=synthesis_packet,
        is_middle_node=True,
        domain_label="HISTORICAL_BETRAYALS",
    )

    assert result.built
    assert "Your objective: Historical Betrayals" in result.prompt_text
    assert "Your parent objective: School Secret And History" in result.prompt_text
    assert "Your objective: HISTORICAL_BETRAYALS" not in result.prompt_text
    assert "Your parent objective: SCHOOL_SECRET_AND_HISTORY" not in result.prompt_text
    assert "Child reasoning — Ancient Oath:" in result.prompt_text
    assert "Related reasoning — Magical Costs:" in result.prompt_text
    assert "[child: ANCIENT_OATH]" not in result.prompt_text
    assert "[related: MAGICAL_COSTS]" not in result.prompt_text

    _assert_clean_prompt_record(
        result=result,
        raw_label="HISTORICAL_BETRAYALS",
        visible_label="Historical Betrayals",
    )


def test_coherence_review_prompt_visible_label_contract() -> None:
    node = SyntheticNode(
        objective_node_id="historical_betrayals",
        label="HISTORICAL_BETRAYALS",
        description="Review betrayal-history coherence.",
        depth=3,
        parent_objective_node_id="school_secret_history",
    )
    parent_node = SyntheticNode(
        objective_node_id="school_secret_history",
        label="SCHOOL_SECRET_AND_HISTORY",
        description="Develop the school mystery.",
        depth=2,
    )

    result = build_coherence_review_prompt(
        node=node,
        parent_node=parent_node,
        parallel_results_by_child={
            "ancient_oath": "The oath was broken during a hidden trial.",
            "missing_record": "The archive erased the trial record.",
        },
        domain_label="HISTORICAL_BETRAYALS",
    )

    assert result.built
    assert "Objective under review: Historical Betrayals" in result.prompt_text
    assert "Parent objective: School Secret And History" in result.prompt_text
    assert "Objective under review: HISTORICAL_BETRAYALS" not in result.prompt_text

    _assert_clean_prompt_record(
        result=result,
        raw_label="HISTORICAL_BETRAYALS",
        visible_label="Historical Betrayals",
    )


def test_unsanitized_prompt_defaults_visible_label_to_raw_label() -> None:
    node = SyntheticNode(
        objective_node_id="seed_story",
        label="Hidden Magical School Short Story",
        description="Write a complete hidden magical school short story.",
        depth=1,
    )

    result = build_seed_decomposition_prompt(
        node=node,
        artifact_type="short story",
    )

    assert result.built
    assert result.prompt_record.objective_label == "Hidden Magical School Short Story"
    assert result.prompt_record.prompt_visible_label == "Hidden Magical School Short Story"
    assert validate_crankshaft_prompt_build_result(result) == []


def run_all() -> None:
    test_leaf_prompt_visible_label_contract()
    test_answer_synthesis_prompt_visible_label_contract()
    test_coherence_review_prompt_visible_label_contract()
    test_unsanitized_prompt_defaults_visible_label_to_raw_label()

    print("PASS: v8_1_3_2_prompt_visible_label_smoke")


if __name__ == "__main__":
    run_all()