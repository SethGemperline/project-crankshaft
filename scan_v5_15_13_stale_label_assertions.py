from __future__ import annotations

from pathlib import Path


# ============================================================
# PROJECT CRANKSHAFT V5.15.13
# SMART STALE SMOKE LABEL ASSERTION SCANNER
# ============================================================
#
# Purpose:
# - Find old smoke-test assertions broken by intentional V5.15 UI language cleanup.
# - Avoid re-flagging assertions already patched to allow new wording.
#
# Boundary:
# - Scanner only.
# - Does not edit files.
# - Does not change production behavior.


ROOT = Path(".").resolve()

OLD_NEW_PAIRS = [
    ("Write a Novel", "Story Outline"),
    ("Selected-Path Map", "Objective Agent Map"),
    ("V5.6.8 card surface polish", "V5.15.10.3 stable card-map render surface"),
    ("V5.10.1 Center Map Workflow Ownership", "V5.15.10.3 stable card-map render surface"),
]

TEST_FILE_GLOBS = [
    "v*_tests.py",
    "*smoke_tests.py",
]


def iter_test_files() -> list[Path]:
    files: set[Path] = set()

    for glob in TEST_FILE_GLOBS:
        files.update(ROOT.glob(glob))

    return sorted(files)


def block_around(lines: list[str], index: int, radius: int = 5) -> str:
    start = max(0, index - radius)
    end = min(len(lines), index + radius + 1)

    return "\n".join(lines[start:end])


def is_relevant_line(line: str) -> bool:
    stripped = line.strip()

    if not stripped:
        return False

    if stripped.startswith("#"):
        return False

    return (
        stripped.startswith("assert ")
        or "assert " in stripped
        or " = find_node_by_label(" in stripped
        or "== \"Write a Novel\"" in stripped
        or "== \"Demo Template: Write a Novel\"" in stripped
    )

def is_already_compatible(block: str, old: str, new: str) -> bool:
    if old not in block:
        return False

    # Already explicitly allows the new wording.
    if new in block:
        return True

    # Already uses the compatibility helper.
    helper_names = [
        "DEMO_ROOT_LABELS",
        "OPERATOR_MAP_TAB_LABELS",
        "CARD_RENDER_MARKERS",
        "assert_contains_any",
        "contains_any",
        "assert_root_path_labels_compatible",
    ]

    return any(name in block for name in helper_names)


def main() -> None:
    likely_unpatched: list[tuple[Path, int, str, str, str]] = []
    already_compatible: list[tuple[Path, int, str, str]] = []

    files = iter_test_files()

    for path in files:
        if path.name == Path(__file__).name:
            continue

        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except UnicodeDecodeError:
            lines = path.read_text(errors="replace").splitlines()

        for index, line in enumerate(lines):
            for old, new in OLD_NEW_PAIRS:
                if old not in line:
                    continue

                block = block_around(lines, index)

            if not is_relevant_line(line):
                continue

                if is_already_compatible(block, old, new):
                    already_compatible.append(
                        (path, index + 1, old, line.rstrip())
                    )
                else:
                    likely_unpatched.append(
                        (path, index + 1, old, new, line.rstrip())
                    )

    print("V5.15.13 SMART STALE LABEL ASSERTION SCAN")
    print("==========================================")
    print(f"Files scanned: {len(files)}")
    print(f"Likely unpatched hits: {len(likely_unpatched)}")
    print(f"Already-compatible hits ignored: {len(already_compatible)}")
    print()

    if likely_unpatched:
        print("LIKELY UNPATCHED")
        print("================")

        current_file = None

        for path, line_number, old, new, line in likely_unpatched:
            if path != current_file:
                current_file = path
                print()
                print(f"FILE: {path}")
                print("-" * (6 + len(str(path))))

            print(f"  L{line_number}: {old!r} should allow {new!r}")
            print(f"    {line}")

    else:
        print("No likely-unpatched stale label assertions found.")

    print()
    print("Notes:")
    print("------")
    print("- Already-compatible assertions may still contain old labels.")
    print("- That is okay if the same assertion/block also allows the new label.")
    print("- Use smoke_all.py after this scanner to catch anything this heuristic misses.")


if __name__ == "__main__":
    main()