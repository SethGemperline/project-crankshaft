from __future__ import annotations

from pathlib import Path

from crankshaft_run_capture import (
    CRANKSHAFT_RUN_CAPTURE_KIND,
    CRANKSHAFT_RUN_CAPTURE_VERSION,
    save_crankshaft_run_capture_json,
)
from crankshaft_step_carryforward import CRANKSHAFT_STEP_CARRYFORWARD_VERSION
from crankshaft_ui import CrankshaftLiveStepWorker
from smoke_all import SMOKE_TESTS


# ============================================================
# PROJECT CRANKSHAFT V5.47.7
# SMOKE INTEGRATION AND SIGNOFF TESTS
# ============================================================
#
# V5.47 freeze boundary:
# - Live candidate carryforward exists.
# - Live seam continuation is tested.
# - Live provider call threading is tested.
# - Run capture packet exists.
# - Save run capture UI path exists.
# - Live continuity validation exists.
# - No new runtime behavior is introduced here.


REQUIRED_V5_47_TEST_FILES = [
    "v5_47_1_live_candidate_carryforward_tests.py",
    "v5_47_2_live_seam_continuation_tests.py",
    "v5_47_3_threaded_provider_call_tests.py",
    "v5_47_4_run_capture_module_tests.py",
    "v5_47_5_save_run_capture_ui_tests.py",
    "v5_47_6_live_continuity_validation_tests.py",
    "v5_47_7_smoke_integration_and_signoff_tests.py",
]


def _smoke_filenames() -> set[str]:
    return {filename for _label, filename in SMOKE_TESTS}


def test_v5_47_7_required_v5_47_test_files_exist() -> None:
    missing = [
        filename
        for filename in REQUIRED_V5_47_TEST_FILES
        if not Path(filename).exists()
    ]

    assert missing == []


def test_v5_47_7_required_v5_47_tests_are_in_smoke_all() -> None:
    smoke_filenames = _smoke_filenames()

    missing = [
        filename
        for filename in REQUIRED_V5_47_TEST_FILES
        if filename not in smoke_filenames
    ]

    assert missing == []


def test_v5_47_7_runtime_capture_and_carryforward_modules_import_cleanly() -> None:
    assert CRANKSHAFT_RUN_CAPTURE_VERSION == "v5_47_4_run_capture_module"
    assert CRANKSHAFT_RUN_CAPTURE_KIND == "crankshaft_run_capture"
    assert callable(save_crankshaft_run_capture_json)

    assert CRANKSHAFT_STEP_CARRYFORWARD_VERSION == "v5_43_1_step_carryforward"


def test_v5_47_7_threaded_worker_surface_remains_available() -> None:
    assert CrankshaftLiveStepWorker is not None
    assert hasattr(CrankshaftLiveStepWorker, "run")


def test_v5_47_7_smoke_labels_are_unique() -> None:
    labels = [label for label, _filename in SMOKE_TESTS]
    filenames = [filename for _label, filename in SMOKE_TESTS]

    assert len(labels) == len(set(labels))
    assert len(filenames) == len(set(filenames))


def run_all_tests() -> None:
    test_v5_47_7_required_v5_47_test_files_exist()
    test_v5_47_7_required_v5_47_tests_are_in_smoke_all()
    test_v5_47_7_runtime_capture_and_carryforward_modules_import_cleanly()
    test_v5_47_7_threaded_worker_surface_remains_available()
    test_v5_47_7_smoke_labels_are_unique()


if __name__ == "__main__":
    run_all_tests()
    print("PASS: v5_47_7_smoke_integration_and_signoff_tests")