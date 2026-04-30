from __future__ import annotations

from objective_integrity import (
    build_objective_integrity_snapshot,
    format_objective_integrity_snapshot,
)
from microcycle import build_demo_microcycle


# ============================================================
# PROJECT CRANKSHAFT V3.4
# OBJECTIVE INTEGRITY SMOKE TESTS
# ============================================================
#
# Purpose:
# - Prove objective references are consistent through the current runtime.
# - Prove default objective path is inspectable.
# - Prove operator-defined objective path replaces stale/default objective refs.
# - Prove reports, packets, triad, nodes, and judgment engine field point
#   at the active local objective.
#
# Boundary:
# - These tests do not decompose objectives.
# - These tests do not create parent triads.
# - These tests do not change Completion.
# - These tests do not change Judgment behavior.


def assert_snapshot_shape(snapshot, *, label: str) -> None:
    assert snapshot.snapshot_label, f"{label}: missing snapshot_label"
    assert snapshot.job_id, f"{label}: missing job_id"
    assert snapshot.triad_ref, f"{label}: missing triad_ref"
    assert snapshot.triad_id, f"{label}: missing triad_id"
    assert snapshot.active_cycle_id, f"{label}: missing active_cycle_id"

    assert snapshot.root_objective.field_id, f"{label}: missing root objective field_id"
    assert snapshot.local_objective.field_id, f"{label}: missing local objective field_id"

    assert snapshot.engine_objective_field.source_objective_ref == (
        snapshot.local_objective.field_id
    ), f"{label}: engine field source should match local objective"

    assert len(snapshot.engine_objective_field.points) == 3, (
        f"{label}: expected 3 engine objective points"
    )

    assert isinstance(snapshot.checks, list), f"{label}: checks should be list"
    assert isinstance(snapshot.warning_flags, list), (
        f"{label}: warning_flags should be list"
    )


def assert_snapshot_consistent(snapshot, *, label: str) -> None:
    assert snapshot.is_consistent, (
        f"{label}: expected consistent snapshot, warnings={snapshot.warning_flags}"
    )

    failed = [
        check
        for check in snapshot.checks
        if not check.passed
    ]

    assert not failed, (
        f"{label}: expected no failed objective checks, got "
        f"{[check.check_name for check in failed]}"
    )


def test_default_objective_integrity_before_runtime() -> None:
    cycle = build_demo_microcycle()

    snapshot = build_objective_integrity_snapshot(cycle)

    assert_snapshot_shape(snapshot, label="default_before_runtime")
    assert_snapshot_consistent(snapshot, label="default_before_runtime")

    assert snapshot.report_count == 0
    assert snapshot.packet_count == 0

    print("PASS: default_objective_integrity_before_runtime")
    print(format_objective_integrity_snapshot(snapshot))
    print()


def test_default_objective_integrity_after_one_cycle() -> None:
    cycle = build_demo_microcycle()

    cycle.run_until_pause_or_complete()

    snapshot = build_objective_integrity_snapshot(cycle)

    assert_snapshot_shape(snapshot, label="default_after_one_cycle")
    assert_snapshot_consistent(snapshot, label="default_after_one_cycle")

    assert snapshot.report_count >= 3
    assert snapshot.packet_count >= 3

    print("PASS: default_objective_integrity_after_one_cycle")
    print(format_objective_integrity_snapshot(snapshot))
    print()


def test_operator_defined_objective_replaces_default_refs() -> None:
    cycle = build_demo_microcycle()

    new_cycle_id = cycle.start_new_job(
        objective_label="Design a Prototype Dungeon Room",
        objective_description=(
            "Create a concise design brief for one playable dungeon room "
            "with layout, encounter logic, reward logic, and player-facing purpose."
        ),
        artifact_target="Dungeon room design brief",
        constraints=(
            "Keep it prototype-sized. Include enemy placement, exploration beat, "
            "reward beat, and one risk."
        ),
    )

    snapshot = build_objective_integrity_snapshot(cycle)

    assert_snapshot_shape(snapshot, label="operator_defined_before_runtime")
    assert_snapshot_consistent(snapshot, label="operator_defined_before_runtime")

    assert snapshot.active_cycle_id == new_cycle_id
    assert snapshot.root_objective.label == "Design a Prototype Dungeon Room"
    assert snapshot.local_objective.label == "Dungeon room design brief"
    assert snapshot.local_objective.parent_field_id == snapshot.root_objective.field_id

    assert "Project Crankshaft One-Page Concept Brief" not in snapshot.root_objective.label
    assert "Crankshaft Concept Brief Draft" not in snapshot.local_objective.label

    print("PASS: operator_defined_objective_replaces_default_refs")
    print(format_objective_integrity_snapshot(snapshot))
    print()


def test_operator_defined_objective_after_one_cycle() -> None:
    cycle = build_demo_microcycle()

    cycle.start_new_job(
        objective_label="Create a Potion Shop NPC Interaction",
        objective_description=(
            "Write a compact RPG interaction design for a potion shop NPC, "
            "including greeting, shop behavior, optional rumor, and player choice."
        ),
        artifact_target="Potion shop NPC interaction brief",
        constraints="Keep the interaction short, usable, and implementation-oriented.",
    )

    cycle.run_until_pause_or_complete()

    snapshot = build_objective_integrity_snapshot(cycle)

    assert_snapshot_shape(snapshot, label="operator_defined_after_one_cycle")
    assert_snapshot_consistent(snapshot, label="operator_defined_after_one_cycle")

    local_ref = snapshot.local_objective.field_id

    for check in snapshot.checks:
        if (
            check.check_name.startswith("node_objective_ref_matches_local")
            or check.check_name.startswith("report_objective_ref_matches_local")
            or check.check_name.startswith("packet_objective_ref_matches_local")
            or check.check_name == "triad_objective_ref_matches_local"
            or check.check_name == "engine_objective_source_matches_local"
        ):
            assert check.expected_ref == local_ref
            assert check.actual_ref == local_ref

    print("PASS: operator_defined_objective_after_one_cycle")
    print(format_objective_integrity_snapshot(snapshot))
    print()


def test_detects_objective_reference_mismatch() -> None:
    cycle = build_demo_microcycle()

    # Simulate a bug: one node still points at a stale objective.
    cycle.nodes[0].objective_ref = "stale_objective_ref"

    snapshot = build_objective_integrity_snapshot(cycle)

    assert_snapshot_shape(snapshot, label="detects_mismatch")
    assert not snapshot.is_consistent
    assert "objective_reference_mismatch" in snapshot.warning_flags

    failed_check_names = [
        check.check_name
        for check in snapshot.checks
        if not check.passed
    ]

    assert any(
        name.startswith("node_objective_ref_matches_local:node_a")
        for name in failed_check_names
    )

    print("PASS: detects_objective_reference_mismatch")
    print(format_objective_integrity_snapshot(snapshot))
    print()


def main() -> None:
    print("=" * 72)
    print("PROJECT CRANKSHAFT V3.4 OBJECTIVE INTEGRITY SMOKE TESTS")
    print("=" * 72)

    test_default_objective_integrity_before_runtime()
    test_default_objective_integrity_after_one_cycle()
    test_operator_defined_objective_replaces_default_refs()
    test_operator_defined_objective_after_one_cycle()
    test_detects_objective_reference_mismatch()

    print("=" * 72)
    print("ALL V3.4 OBJECTIVE INTEGRITY SMOKE TESTS PASSED")
    print("=" * 72)


if __name__ == "__main__":
    main()