from __future__ import annotations

import inspect

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.10.2.1
# EXPAND CENTER MAP SURFACE TESTS
# ============================================================
#
# Purpose:
# - Hide legacy left rail and main mode strip from default operator path.
# - Expand the center card-map/operator surface.
# - Preserve legacy functions/code behind fallback access.
#
# Boundary:
# - UI layout/default visibility only.
# - Does not delete legacy tools.
# - Does not mutate ObjectiveTree.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not execute work.


def test_build_ui_hides_legacy_mode_strip_by_default() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_ui)

    assert "V5.10.2.1 hides the legacy Main UI Mode strip" in source
    assert "show_legacy_mode_strip = False" in source
    assert "if show_legacy_mode_strip:" in source
    assert "self._build_mode_strip()" in source

    print("PASS: build_ui_hides_legacy_mode_strip_by_default")
    print()


def test_build_main_body_hides_left_rail_by_default() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_main_body)

    assert "V5.10.2.1 Expand Center Map by Hiding Legacy Rails" in source
    assert "show_legacy_left_rail = False" in source
    assert "if show_legacy_left_rail:" in source
    assert "self._build_left_rail(main_frame)" in source

    print("PASS: build_main_body_hides_left_rail_by_default")
    print()


def test_center_map_receives_expanded_layout_weight() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_main_body)

    assert "main_frame.columnconfigure(0, weight=0, minsize=0)" in source
    assert "main_frame.columnconfigure(1, weight=7, minsize=940)" in source
    assert "main_frame.columnconfigure(2, weight=3, minsize=460)" in source

    print("PASS: center_map_receives_expanded_layout_weight")
    print()


def test_legacy_build_functions_remain_available() -> None:
    full_source = inspect.getsource(CrankshaftUIShell)

    assert "def _build_mode_strip" in full_source
    assert "def _build_left_rail" in full_source
    assert "def open_legacy_runtime_tools_window" in full_source

    print("PASS: legacy_build_functions_remain_available")
    print()


def main() -> None:
    test_build_ui_hides_legacy_mode_strip_by_default()
    test_build_main_body_hides_left_rail_by_default()
    test_center_map_receives_expanded_layout_weight()
    test_legacy_build_functions_remain_available()

    print("=" * 80)
    print("ALL V5.10.2.1 EXPAND CENTER MAP SURFACE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()