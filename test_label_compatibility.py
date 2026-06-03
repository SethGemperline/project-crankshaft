from __future__ import annotations


# ============================================================
# PROJECT CRANKSHAFT V5.15.13
# SMOKE SUITE LABEL COMPATIBILITY HELPERS
# ============================================================
#
# Purpose:
# - Keep old smoke tests compatible with intentional V5.15 UI language cleanup.
# - Avoid treating deliberate label changes as behavior regressions.
#
# Boundary:
# - Test helper only.
# - No production behavior.
# - No ObjectiveTree mutation.
# - No UI mutation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.


OLD_DEMO_ROOT_LABEL = "Write a Novel"
NEW_DEMO_ROOT_LABEL = "Story Outline"

DEMO_ROOT_LABELS = (
    OLD_DEMO_ROOT_LABEL,
    NEW_DEMO_ROOT_LABEL,
)

OLD_OPERATOR_MAP_TAB_LABEL = "Selected-Path Map"
NEW_OPERATOR_MAP_TAB_LABEL = "Objective Agent Map"

OPERATOR_MAP_TAB_LABELS = (
    OLD_OPERATOR_MAP_TAB_LABEL,
    NEW_OPERATOR_MAP_TAB_LABEL,
)

OLD_V5_6_CARD_RENDER_MARKER = "V5.6.8 card surface polish"
OLD_V5_10_CENTER_RENDER_MARKER = "V5.10.1 Center Map Workflow Ownership"
NEW_V5_15_CARD_RENDER_MARKER = "V5.15.10.3 stable card-map render surface"

CARD_RENDER_MARKERS = (
    OLD_V5_6_CARD_RENDER_MARKER,
    OLD_V5_10_CENTER_RENDER_MARKER,
    NEW_V5_15_CARD_RENDER_MARKER,
)


def contains_any(text: str, options: tuple[str, ...]) -> bool:
    return any(option in text for option in options)


def assert_contains_any(text: str, options: tuple[str, ...]) -> None:
    assert contains_any(text, options), (
        f"Expected one of {options!r} in text, but none were found."
    )


def expected_root_path_variants(*rest: str) -> tuple[list[str], ...]:
    return tuple(
        [root_label, *rest]
        for root_label in DEMO_ROOT_LABELS
    )


def assert_root_path_labels_compatible(
    actual_path_labels: list[str],
    *expected_after_root: str,
) -> None:
    assert actual_path_labels in expected_root_path_variants(
        *expected_after_root
    ), (
        f"Unexpected path labels: {actual_path_labels!r}; expected root-compatible "
        f"path ending in {expected_after_root!r}."
    )