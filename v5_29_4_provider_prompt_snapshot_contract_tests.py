from __future__ import annotations

import inspect

from objective_agent_provider_modes import (
    make_deterministic_provider_mode_config,
    make_live_ollama_provider_mode_config,
    make_provider_disabled_mode_config,
)
from objective_agent_provider_prompt_snapshot import (
    OBJECTIVE_AGENT_PROVIDER_PROMPT_SNAPSHOT_STATUS_BLOCKED,
    OBJECTIVE_AGENT_PROVIDER_PROMPT_SNAPSHOT_STATUS_BUILT,
    OBJECTIVE_AGENT_PROVIDER_PROMPT_SNAPSHOT_VERSION,
    build_provider_prompt_snapshot,
    estimate_prompt_tokens_roughly,
    format_provider_prompt_snapshot,
    make_provider_prompt_ref,
    objective_agent_provider_prompt_snapshot_boundary_summary,
    validate_provider_prompt_snapshot,
)
from objective_agent_provider_result import (
    OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC,
    OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED,
    OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA,
)


# ============================================================
# PROJECT CRANKSHAFT V5.29.4
# PROVIDER PROMPT SNAPSHOT CONTRACT TESTS
# ============================================================
#
# What this test proves:
# - V5.29.4 defines inspectable prompt snapshots before provider calls.
# - Prompt snapshots include node id, label, depth, and path.
# - Prompt snapshots include provider mode metadata, budget hints,
#   expected output shape, trace refs, and rough token estimates.
#
# Boundary:
# - No live Ollama/provider call.
# - No runtime step execution.
# - No loop/scanner/planner integration.
# - No trusted state mutation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree mutation.
# - No recursive execution.
# - No Judgment routing/control.
# - No organic growth.


def test_provider_prompt_snapshot_contract_exists() -> None:
    import objective_agent_provider_prompt_snapshot

    source = inspect.getsource(objective_agent_provider_prompt_snapshot)

    assert (
        OBJECTIVE_AGENT_PROVIDER_PROMPT_SNAPSHOT_VERSION
        == "v5_29_4_provider_prompt_snapshot"
    )

    assert "class ObjectiveAgentProviderPromptRef" in source
    assert "class ObjectiveAgentProviderPromptSnapshot" in source
    assert "class ObjectiveAgentProviderPromptSnapshotValidation" in source
    assert "def estimate_prompt_tokens_roughly" in source
    assert "def make_provider_prompt_ref" in source
    assert "def build_provider_prompt_snapshot" in source
    assert "def validate_provider_prompt_snapshot" in source
    assert "def objective_agent_provider_prompt_snapshot_boundary_summary" in source

    print("PASS: provider_prompt_snapshot_contract_exists")
    print()


def test_provider_prompt_snapshot_boundary_summary_states_contract_only_rules() -> None:
    summary = objective_agent_provider_prompt_snapshot_boundary_summary()
    text = "\n".join(summary)

    assert "inspectable provider prompt snapshot contract" in text
    assert "prompt text that would be sent to a provider" in text
    assert "ObjectiveTree node id, label, depth, and path" in text
    assert "provider mode metadata" in text
    assert "provider name" in text
    assert "model name" in text
    assert "source refs" in text
    assert "target refs" in text
    assert "workflow refs" in text
    assert "artifact refs" in text
    assert "expected output shape" in text
    assert "validation contract ref" in text
    assert "budget hints" in text
    assert "rough prompt token estimate" in text
    assert "trace refs" in text
    assert "before any provider call" in text
    assert "does not call live Ollama/provider" in text
    assert "does not execute runtime steps" in text
    assert "does not scan, plan, or run the runtime loop" in text
    assert "does not mutate ObjectiveAgent state" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not route or control Artificial Judgment" in text
    assert "does not enable organic growth" in text
    assert "does not make provider output trusted state" in text

    print("PASS: provider_prompt_snapshot_boundary_summary_states_contract_only_rules")
    print()


def test_provider_prompt_snapshot_records_node_depth_path_and_prompt_metadata() -> None:
    config = make_deterministic_provider_mode_config(
        config_id="v5_29_4_deterministic_prompt_config",
        provider_name="deterministic_fixture",
        model_name="fixture_model",
        max_output_chars=2500,
    )

    source_ref = make_provider_prompt_ref(
        ref_type="objective_node",
        ref_id="story_outline_node",
        label="Story Outline",
        role="parent_source",
    )

    target_ref = make_provider_prompt_ref(
        ref_type="objective_node",
        ref_id="character_system_node",
        label="Character System",
        role="answering_node",
    )

    workflow_ref = make_provider_prompt_ref(
        ref_type="workflow",
        ref_id="workflow_character_system",
        label="Character System Workflow",
        role="bidirectional_workflow",
    )

    prompt_text = (
        "You are answering as Character System. "
        "Summarize how the protagonist, antagonist, and supporting cast fit the story outline."
    )

    snapshot = build_provider_prompt_snapshot(
        snapshot_id="v5_29_4_character_system_prompt_snapshot",
        prompt_text=prompt_text,
        prompt_purpose="Build a provider-shaped child/system answer.",
        provider_mode_config=config,
        objective_tree_id="objective_tree_novel_demo",
        node_id="character_system_node",
        node_label="Character System",
        node_depth=2,
        node_path=[
            "root_novel",
            "story_outline_node",
            "character_system_node",
        ],
        node_path_labels=[
            "Novel Project",
            "Story Outline",
            "Character System",
        ],
        source_refs=[source_ref],
        target_refs=[target_ref],
        workflow_refs=[workflow_ref],
        artifact_refs=[
            make_provider_prompt_ref(
                ref_type="artifact",
                ref_id="child_answer_summary",
                label="Child Answer Summary",
                role="input_context",
            )
        ],
        context_summary="Child character answers have been consumed locally.",
        constraints_summary="Stay within Character System scope.",
        expected_output_shape="Plain text answer packet summary.",
        validation_contract_ref="v5_29_provider_output_validation_future",
        trace_id="trace_v5_29_4_character_system",
        runtime_step_id="runtime_step_answer_uphill",
        loop_id="loop_provider_prompt_snapshot",
        created_at="2026-06-06T19:00:00+00:00",
        metadata={"test": "provider_prompt_snapshot"},
    )

    validation = validate_provider_prompt_snapshot(snapshot)

    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert snapshot.version == OBJECTIVE_AGENT_PROVIDER_PROMPT_SNAPSHOT_VERSION
    assert snapshot.built is True
    assert snapshot.status == OBJECTIVE_AGENT_PROVIDER_PROMPT_SNAPSHOT_STATUS_BUILT
    assert snapshot.snapshot_id == "v5_29_4_character_system_prompt_snapshot"

    assert snapshot.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC
    assert snapshot.provider_name == "deterministic_fixture"
    assert snapshot.model_name == "fixture_model"
    assert snapshot.provider_mode_config_id == "v5_29_4_deterministic_prompt_config"

    assert snapshot.objective_tree_id == "objective_tree_novel_demo"
    assert snapshot.node_id == "character_system_node"
    assert snapshot.node_label == "Character System"
    assert snapshot.node_depth == 2
    assert snapshot.node_path == [
        "root_novel",
        "story_outline_node",
        "character_system_node",
    ]
    assert snapshot.node_path_labels == [
        "Novel Project",
        "Story Outline",
        "Character System",
    ]

    assert len(snapshot.source_refs) == 1
    assert len(snapshot.target_refs) == 1
    assert len(snapshot.workflow_refs) == 1
    assert len(snapshot.artifact_refs) == 1

    assert snapshot.context_summary == "Child character answers have been consumed locally."
    assert snapshot.constraints_summary == "Stay within Character System scope."
    assert snapshot.expected_output_shape == "Plain text answer packet summary."
    assert snapshot.validation_contract_ref == "v5_29_provider_output_validation_future"

    assert snapshot.max_output_chars == 2500
    assert snapshot.timeout_ms == 0
    assert snapshot.max_provider_calls_per_step == 0
    assert snapshot.max_provider_calls_per_loop == 0

    assert snapshot.prompt_char_count == len(prompt_text)
    assert snapshot.context_char_count == len(snapshot.context_summary)
    assert snapshot.prompt_token_estimate == estimate_prompt_tokens_roughly(prompt_text)
    assert snapshot.prompt_token_estimate > 0

    assert snapshot.trace_id == "trace_v5_29_4_character_system"
    assert snapshot.runtime_step_id == "runtime_step_answer_uphill"
    assert snapshot.loop_id == "loop_provider_prompt_snapshot"

    assert snapshot.records_provider_prompt is True
    assert snapshot.records_node_depth_and_path is True
    assert snapshot.records_provider_mode_metadata is True
    assert snapshot.records_budget_hints is True
    assert snapshot.records_trace_refs is True
    assert snapshot.inspectable_before_provider_call is True

    assert snapshot.calls_live_provider is False
    assert snapshot.executes_runtime_step is False
    assert snapshot.scans_runtime_state is False
    assert snapshot.plans_runtime_step is False
    assert snapshot.runs_runtime_loop is False
    assert snapshot.mutates_trusted_state is False
    assert snapshot.creates_runtime_tasks is False
    assert snapshot.mutates_runtime_topology is False
    assert snapshot.mutates_objective_tree_structure is False
    assert snapshot.recursive_execution_started is False
    assert snapshot.routes_or_controls_judgment is False
    assert snapshot.organic_growth_enabled is False

    print("PASS: provider_prompt_snapshot_records_node_depth_path_and_prompt_metadata")
    print(format_provider_prompt_snapshot(snapshot))
    print()


def test_provider_prompt_snapshot_uses_disabled_mode_by_default() -> None:
    snapshot = build_provider_prompt_snapshot(
        snapshot_id="v5_29_4_disabled_default_snapshot",
        prompt_text="This prompt is inspectable but provider-disabled by default.",
        objective_tree_id="tree",
        node_id="node",
        node_label="Node",
        node_depth=0,
        node_path=["node"],
        node_path_labels=["Node"],
    )

    validation = validate_provider_prompt_snapshot(snapshot)

    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert snapshot.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED
    assert snapshot.provider_mode_config_id == "provider_disabled_mode_config"
    assert snapshot.provider_name == ""
    assert snapshot.model_name == ""
    assert snapshot.max_output_chars == 0
    assert snapshot.timeout_ms == 0
    assert snapshot.max_provider_calls_per_step == 0
    assert snapshot.max_provider_calls_per_loop == 0
    assert snapshot.calls_live_provider is False

    print("PASS: provider_prompt_snapshot_uses_disabled_mode_by_default")
    print()


def test_provider_prompt_snapshot_records_live_config_without_calling_provider() -> None:
    config = make_live_ollama_provider_mode_config(
        config_id="v5_29_4_live_ollama_prompt_config",
        model_name="llama_fixture",
        max_provider_calls_per_step=1,
        max_provider_calls_per_loop=1,
        timeout_ms=15000,
        max_output_chars=1200,
        explicit_live_opt_in=True,
    )

    snapshot = build_provider_prompt_snapshot(
        snapshot_id="v5_29_4_live_ollama_snapshot",
        prompt_text="This prompt could later be sent to Ollama, but this snapshot does not call it.",
        provider_mode_config=config,
        objective_tree_id="tree",
        node_id="node",
        node_label="Node",
        node_depth=1,
        node_path=["root", "node"],
        node_path_labels=["Root", "Node"],
        trace_id="trace_live_config_only",
    )

    validation = validate_provider_prompt_snapshot(snapshot)

    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert snapshot.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA
    assert snapshot.provider_name == "ollama"
    assert snapshot.model_name == "llama_fixture"
    assert snapshot.max_provider_calls_per_step == 1
    assert snapshot.max_provider_calls_per_loop == 1
    assert snapshot.timeout_ms == 15000
    assert snapshot.max_output_chars == 1200
    assert snapshot.trace_id == "trace_live_config_only"

    assert snapshot.calls_live_provider is False
    assert snapshot.inspectable_before_provider_call is True

    print("PASS: provider_prompt_snapshot_records_live_config_without_calling_provider")
    print()


def test_provider_prompt_snapshot_blocks_missing_required_fields() -> None:
    snapshot = build_provider_prompt_snapshot(
        snapshot_id="",
        prompt_text="",
        provider_mode_config=make_provider_disabled_mode_config(),
        node_id="",
        node_label="",
    )

    validation = validate_provider_prompt_snapshot(snapshot)

    assert snapshot.built is False
    assert snapshot.status == OBJECTIVE_AGENT_PROVIDER_PROMPT_SNAPSHOT_STATUS_BLOCKED
    assert validation.is_valid is False

    assert "missing_provider_prompt_snapshot_id" in validation.blocking_flags
    assert "missing_provider_prompt_text" in validation.blocking_flags
    assert "missing_provider_prompt_node_id" in validation.blocking_flags
    assert "missing_provider_prompt_node_label" in validation.blocking_flags

    print("PASS: provider_prompt_snapshot_blocks_missing_required_fields")
    print()


def test_provider_prompt_snapshot_warns_but_does_not_block_missing_path() -> None:
    snapshot = build_provider_prompt_snapshot(
        snapshot_id="v5_29_4_missing_path_warning",
        prompt_text="Prompt with missing path should warn but remain inspectable.",
        provider_mode_config=make_provider_disabled_mode_config(),
        objective_tree_id="tree",
        node_id="node",
        node_label="Node",
        node_depth=0,
    )

    validation = validate_provider_prompt_snapshot(snapshot)

    assert snapshot.built is True
    assert validation.is_valid is True
    assert "provider_prompt_snapshot_missing_node_path" in validation.warning_flags
    assert "provider_prompt_snapshot_missing_node_path_labels" in validation.warning_flags

    print("PASS: provider_prompt_snapshot_warns_but_does_not_block_missing_path")
    print()


def test_provider_prompt_snapshot_serializes_to_plain_dict() -> None:
    snapshot = build_provider_prompt_snapshot(
        snapshot_id="v5_29_4_serialization_snapshot",
        prompt_text="Serializable prompt snapshot.",
        provider_mode_config=make_deterministic_provider_mode_config(
            config_id="v5_29_4_serialization_config"
        ),
        objective_tree_id="tree",
        node_id="node",
        node_label="Node",
        node_depth=1,
        node_path=["root", "node"],
        node_path_labels=["Root", "Node"],
        source_refs=[
            make_provider_prompt_ref(
                ref_type="objective_node",
                ref_id="root",
                label="Root",
                role="source",
            )
        ],
        metadata={"serializable": True},
    )

    payload = snapshot.to_dict()

    assert payload["version"] == OBJECTIVE_AGENT_PROVIDER_PROMPT_SNAPSHOT_VERSION
    assert payload["snapshot_id"] == "v5_29_4_serialization_snapshot"
    assert payload["provider_mode"] == OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC
    assert payload["node_depth"] == 1
    assert payload["node_path_labels"] == ["Root", "Node"]
    assert payload["source_refs"][0]["ref_id"] == "root"
    assert payload["metadata"]["serializable"] is True
    assert payload["calls_live_provider"] is False
    assert payload["organic_growth_enabled"] is False

    print("PASS: provider_prompt_snapshot_serializes_to_plain_dict")
    print()


if __name__ == "__main__":
    test_provider_prompt_snapshot_contract_exists()
    test_provider_prompt_snapshot_boundary_summary_states_contract_only_rules()
    test_provider_prompt_snapshot_records_node_depth_path_and_prompt_metadata()
    test_provider_prompt_snapshot_uses_disabled_mode_by_default()
    test_provider_prompt_snapshot_records_live_config_without_calling_provider()
    test_provider_prompt_snapshot_blocks_missing_required_fields()
    test_provider_prompt_snapshot_warns_but_does_not_block_missing_path()
    test_provider_prompt_snapshot_serializes_to_plain_dict()