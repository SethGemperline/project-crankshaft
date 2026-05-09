from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_decomposer import (
    build_objective_decomposition_proposal,
    validate_decomposition_proposal_model,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V4.11.16
# PROPOSAL SOURCE / HISTORY CLARITY TESTS
# ============================================================
#
# Purpose:
# - Prove proposal source/status is surfaced near the top of proposal review.
# - Prove proposal source banner reports AI/fallback/repair state.
# - Prove compact source/history events are recorded.
#
# Boundary:
# - UI visibility only.
# - No proposal-generation behavior change.
# - No ParentOrchestrationUnit creation.
# - No RuntimeTask creation.
# - No ObjectiveTree or RuntimeTopology mutation.


class FakeAIResult:
    used_fallback = False
    fallback_reason = ""

    def __init__(self):
        self.repair_report = SimpleNamespace(
            filled_missing_fields=[],
            removed_unknown_dependency_refs=[],
            removed_self_dependency_refs=[],
            removed_duplicate_dependency_refs=[],
            removed_cycle_edges=[],
            stale_demo_leakage_terms=[],
        )

    def is_usable(self):
        return True


def build_sample_proposal():
    return build_objective_decomposition_proposal(
        objective_label="Design a tiny mobile museum exhibit for extinct snack foods",
        objective_description="Create a compact exhibit concept package.",
        artifact_target="Tiny exhibit concept package",
        constraints="Low budget, small footprint, educational but funny.",
        notes="V4.11.16 proposal source clarity test.",
    )


def make_shell_stub():
    proposal = build_sample_proposal()
    validation = validate_decomposition_proposal_model(proposal)

    return SimpleNamespace(
        latest_decomposition_proposal=proposal,
        latest_decomposition_proposal_validation=validation,
        latest_ai_decomposition_adapter_result=FakeAIResult(),
        latest_decomposition_proposal_source="ai_adapter",
        latest_decomposition_proposal_source_message="AI decomposition proposal generated.",
        decomposition_proposal_source_history=[],
    )


def test_proposal_review_window_has_source_status_banner_near_top() -> None:
    source = inspect.getsource(CrankshaftUIShell.open_decomposition_proposal_window)

    assert "Proposal Source / Status" in source
    assert "decomposition_proposal_source_text" in source
    assert "Editable Proposed Children" in source

    source_index = source.index("Proposal Source / Status")
    editor_index = source.index("Editable Proposed Children")

    assert source_index < editor_index

    print("PASS: proposal_review_window_has_source_status_banner_near_top")
    print()


def test_refresh_updates_source_banner_text_widget() -> None:
    source = inspect.getsource(CrankshaftUIShell.refresh_decomposition_proposal_window)

    assert "decomposition_proposal_source_text" in source
    assert "_format_decomposition_proposal_source_banner" in source

    print("PASS: refresh_updates_source_banner_text_widget")
    print()


def test_source_banner_formats_ai_adapter_status_and_history() -> None:
    shell = make_shell_stub()

    CrankshaftUIShell._record_decomposition_proposal_source_history(
        shell,
        event="generated",
        proposal=shell.latest_decomposition_proposal,
        validation=shell.latest_decomposition_proposal_validation,
        note="AI decomposition proposal generated.",
    )

    text = CrankshaftUIShell._format_decomposition_proposal_source_banner(shell)

    assert "PROPOSAL SOURCE SNAPSHOT" in text
    assert "Source: ai_adapter" in text
    assert "AI decomposition proposal generated." in text
    assert "AI Usable: True" in text
    assert "AI Used Fallback: False" in text
    assert "AI Repaired: False" in text
    assert "Stale Leakage: none" in text
    assert "RECENT PROPOSAL EVENTS" in text
    assert "generated" in text

    print("PASS: source_banner_formats_ai_adapter_status_and_history")
    print()


def test_source_history_records_lifecycle_events() -> None:
    shell = make_shell_stub()

    CrankshaftUIShell._record_decomposition_proposal_source_history(
        shell,
        event="generated",
        proposal=shell.latest_decomposition_proposal,
        validation=shell.latest_decomposition_proposal_validation,
        note="generated test note",
    )

    CrankshaftUIShell._record_decomposition_proposal_source_history(
        shell,
        event="edited",
        proposal=shell.latest_decomposition_proposal,
        validation=shell.latest_decomposition_proposal_validation,
        note="edited test note",
    )

    assert len(shell.decomposition_proposal_source_history) == 2

    first = shell.decomposition_proposal_source_history[0]
    second = shell.decomposition_proposal_source_history[1]

    assert first["event"] == "generated"
    assert first["source"] == "ai_adapter"
    assert first["valid"] == "True"
    assert "generated test note" in first["note"]

    assert second["event"] == "edited"
    assert second["source"] == "ai_adapter"
    assert second["valid"] == "True"
    assert "edited test note" in second["note"]

    print("PASS: source_history_records_lifecycle_events")
    print()


def test_detail_status_still_includes_full_source_status() -> None:
    source = inspect.getsource(
        CrankshaftUIShell._format_decomposition_proposal_window_content
    )

    assert "_format_decomposition_proposal_source_status" in source
    assert "PROPOSAL STATUS" in source

    print("PASS: detail_status_still_includes_full_source_status")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.11.16 PROPOSAL SOURCE / HISTORY CLARITY TESTS")
    print("=" * 80)
    print()

    test_proposal_review_window_has_source_status_banner_near_top()
    test_refresh_updates_source_banner_text_widget()
    test_source_banner_formats_ai_adapter_status_and_history()
    test_source_history_records_lifecycle_events()
    test_detail_status_still_includes_full_source_status()

    print("=" * 80)
    print("ALL V4.11.16 PROPOSAL SOURCE / HISTORY CLARITY TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()