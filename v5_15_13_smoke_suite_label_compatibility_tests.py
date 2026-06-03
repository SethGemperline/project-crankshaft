from __future__ import annotations

from test_label_compatibility import (
    CARD_RENDER_MARKERS,
    DEMO_ROOT_LABELS,
    NEW_DEMO_ROOT_LABEL,
    NEW_OPERATOR_MAP_TAB_LABEL,
    OLD_DEMO_ROOT_LABEL,
    OLD_OPERATOR_MAP_TAB_LABEL,
    OPERATOR_MAP_TAB_LABELS,
    assert_contains_any,
    assert_root_path_labels_compatible,
    contains_any,
)


# ============================================================
# PROJECT CRANKSHAFT V5.15.13
# SMOKE SUITE LABEL COMPATIBILITY CLEANUP TESTS
# ============================================================
#
# Purpose:
# - Establish compatibility helpers for old smoke tests after intentional
#   V5.15 UI label cleanup.
# - Support:
#     Write a Novel -> Story Outline
#     Selected-Path Map -> Objective Agent Map
#     old card renderer markers -> V5.15.10.3 renderer marker
#
# Boundary:
# - Test helper validation only.
# - No production behavior changes.
# - No ObjectiveTree mutation.
# - No UI mutation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.


def test_demo_root_labels_include_old_and_new() -> None:
    assert OLD_DEMO_ROOT_LABEL in DEMO_ROOT_LABELS
    assert NEW_DEMO_ROOT_LABEL in DEMO_ROOT_LABELS

    print("PASS: demo_root_labels_include_old_and_new")
    print()


def test_operator_map_labels_include_old_and_new() -> None:
    assert OLD_OPERATOR_MAP_TAB_LABEL in OPERATOR_MAP_TAB_LABELS
    assert NEW_OPERATOR_MAP_TAB_LABEL in OPERATOR_MAP_TAB_LABELS

    print("PASS: operator_map_labels_include_old_and_new")
    print()


def test_contains_any_accepts_old_or_new_root_label() -> None:
    assert contains_any("Root: Write a Novel", DEMO_ROOT_LABELS)
    assert contains_any("Root: Story Outline", DEMO_ROOT_LABELS)

    print("PASS: contains_any_accepts_old_or_new_root_label")
    print()


def test_assert_contains_any_accepts_old_or_new_map_label() -> None:
    assert_contains_any("Tab: Selected-Path Map", OPERATOR_MAP_TAB_LABELS)
    assert_contains_any("Tab: Objective Agent Map", OPERATOR_MAP_TAB_LABELS)

    print("PASS: assert_contains_any_accepts_old_or_new_map_label")
    print()


def test_root_path_label_compatibility_accepts_old_and_new_root() -> None:
    assert_root_path_labels_compatible(
        ["Write a Novel", "Character System"],
        "Character System",
    )
    assert_root_path_labels_compatible(
        ["Story Outline", "Character System"],
        "Character System",
    )

    print("PASS: root_path_label_compatibility_accepts_old_and_new_root")
    print()


def test_card_render_markers_accept_old_and_new_renderer_names() -> None:
    assert_contains_any(
        "V5.6.8 card surface polish",
        CARD_RENDER_MARKERS,
    )
    assert_contains_any(
        "V5.10.1 Center Map Workflow Ownership",
        CARD_RENDER_MARKERS,
    )
    assert_contains_any(
        "V5.15.10.3 stable card-map render surface",
        CARD_RENDER_MARKERS,
    )

    print("PASS: card_render_markers_accept_old_and_new_renderer_names")
    print()


if __name__ == "__main__":
    test_demo_root_labels_include_old_and_new()
    test_operator_map_labels_include_old_and_new()
    test_contains_any_accepts_old_or_new_root_label()
    test_assert_contains_any_accepts_old_or_new_map_label()
    test_root_path_label_compatibility_accepts_old_and_new_root()
    test_card_render_markers_accept_old_and_new_renderer_names()

    print("ALL V5.15.13 SMOKE SUITE LABEL COMPATIBILITY TESTS PASSED")