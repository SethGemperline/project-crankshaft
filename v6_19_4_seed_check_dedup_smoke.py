from dataclasses import dataclass, field

from objective_agent_runtime_scanner import _scan_seed_check_candidate


@dataclass
class MockNode:
    objective_node_id: str
    label: str
    parent_objective_node_id: str = ""
    metadata: dict = field(default_factory=dict)


@dataclass
class MockTree:
    root_objective_node_id: str
    nodes_by_id: dict


@dataclass
class MockWorkflow:
    source_node_id: str
    source_node_label: str
    workflow_id: str = "mock_workflow"
    status: str = "ready"
    ready_to_answer_uphill: bool = True


@dataclass
class MockReadyAnswer:
    built: bool = True
    result_id: str = "ready_answer_story_outline"


def _make_tree():
    seed = MockNode(
        objective_node_id="seed",
        label="Seed",
        metadata={
            "v6_18_seed_node": True,
        },
    )
    story_outline = MockNode(
        objective_node_id="story_outline",
        label="Story Outline",
        parent_objective_node_id="seed",
    )

    return MockTree(
        root_objective_node_id="seed",
        nodes_by_id={
            "seed": seed,
            "story_outline": story_outline,
        },
    )


def _contribution(child_id: str, child_label: str, cycle: int) -> dict:
    return {
        "v5_73_child_contribution": True,
        "parent_node_id": "story_outline",
        "parent_node_label": "Story Outline",
        "contributing_child_node_id": child_id,
        "contributing_child_label": child_label,
        "contribution_cycle": cycle,
        "source_result_ref": "ready_uphill_answer_consumption_result",
        "contribution_synthesis_summary": f"{child_label} contributed in cycle {cycle}.",
    }


def test_v6_19_seed_check_dedup_blocks_same_cycle():
    tree = _make_tree()
    workflow = MockWorkflow(
        source_node_id="story_outline",
        source_node_label="Story Outline",
    )
    ready_answer = MockReadyAnswer()
    child_contribution_index = [
        _contribution("plot_structure", "PLOT_STRUCTURE", 0),
    ]

    first_step = _scan_seed_check_candidate(
        scan_id="scan_a",
        workflow=workflow,
        ready_answer_result=ready_answer,
        objective_tree=tree,
        child_contribution_index=child_contribution_index,
        live_candidate_material_by_decision_point={},
    )

    assert first_step is not None
    assert first_step.step_type == "seed_check"

    ready_answer_id = first_step.metadata["v6_18_ready_answer_id"]
    tree.nodes_by_id["seed"].metadata["v6_18_last_seed_check_ready_answer_id"] = (
        ready_answer_id
    )

    duplicate_step = _scan_seed_check_candidate(
        scan_id="scan_b",
        workflow=workflow,
        ready_answer_result=ready_answer,
        objective_tree=tree,
        child_contribution_index=child_contribution_index,
        live_candidate_material_by_decision_point={},
    )

    assert duplicate_step is None


def test_v6_19_seed_check_dedup_allows_new_contribution_cycle():
    tree = _make_tree()
    workflow = MockWorkflow(
        source_node_id="story_outline",
        source_node_label="Story Outline",
    )
    ready_answer = MockReadyAnswer()
    first_contributions = [
        _contribution("plot_structure", "PLOT_STRUCTURE", 0),
    ]

    first_step = _scan_seed_check_candidate(
        scan_id="scan_a",
        workflow=workflow,
        ready_answer_result=ready_answer,
        objective_tree=tree,
        child_contribution_index=first_contributions,
        live_candidate_material_by_decision_point={},
    )

    assert first_step is not None
    tree.nodes_by_id["seed"].metadata["v6_18_last_seed_check_ready_answer_id"] = (
        first_step.metadata["v6_18_ready_answer_id"]
    )

    second_contributions = [
        _contribution("plot_structure", "PLOT_STRUCTURE", 0),
        _contribution("character_development", "CHARACTER_DEVELOPMENT", 1),
    ]

    second_step = _scan_seed_check_candidate(
        scan_id="scan_c",
        workflow=workflow,
        ready_answer_result=ready_answer,
        objective_tree=tree,
        child_contribution_index=second_contributions,
        live_candidate_material_by_decision_point={},
    )

    assert second_step is not None
    assert second_step.metadata["v6_19_seed_dedup_guard"] == (
        "contribution_cycle_signature"
    )
    assert second_step.metadata["v6_18_ready_answer_id"] != (
        first_step.metadata["v6_18_ready_answer_id"]
    )
    assert "events:2" in second_step.metadata["v6_18_ready_answer_id"]


if __name__ == "__main__":
    test_v6_19_seed_check_dedup_blocks_same_cycle()
    print("PASS: test_v6_19_seed_check_dedup_blocks_same_cycle")

    test_v6_19_seed_check_dedup_allows_new_contribution_cycle()
    print("PASS: test_v6_19_seed_check_dedup_allows_new_contribution_cycle")