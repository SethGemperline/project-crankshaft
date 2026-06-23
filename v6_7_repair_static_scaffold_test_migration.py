from __future__ import annotations

from pathlib import Path
import re


STATIC_NAME = "build_default_novel_objective_tree_static"
OLD_NAME = "build_default_novel_objective_tree"


def repair_text(text: str) -> str:
    # Collapse accidental double-static names.
    text = text.replace(
        "build_default_novel_objective_tree_static_static",
        STATIC_NAME,
    )

    # Fix common accidental typos seen during broad migration.
    text = text.replace("fiuild_default_novel_objective_tree_static", STATIC_NAME)
    text = text.replace("fiuild_default_novel_objective_tree", STATIC_NAME)

    # Fix broken bare import line:
    # from objective_tree_demo_templates import
    text = re.sub(
        r"^from objective_tree_demo_templates import\s*$",
        f"from objective_tree_demo_templates import {STATIC_NAME}",
        text,
        flags=re.MULTILINE,
    )

    # Fix invalid single-line trailing comma import:
    # from objective_tree_demo_templates import build_default_novel_objective_tree_static,
    text = re.sub(
        rf"^from objective_tree_demo_templates import {STATIC_NAME},\s*$",
        f"from objective_tree_demo_templates import {STATIC_NAME}",
        text,
        flags=re.MULTILINE,
    )

    # Fix any remaining old builder references in migrated v5/v6 regression tests.
    text = re.sub(
        rf"\b{OLD_NAME}\b(?!_static)",
        STATIC_NAME,
        text,
    )

    return text


def main() -> None:
    changed: list[str] = []

    for path in sorted(list(Path(".").glob("v5_*.py")) + list(Path(".").glob("v6_*.py"))):
        if path.name == Path(__file__).name:
            continue

        text = path.read_text(encoding="utf-8")
        new_text = repair_text(text)

        if new_text != text:
            path.write_text(new_text, encoding="utf-8")
            changed.append(path.name)

    print("V6.7 static scaffold migration repair complete.")
    print(f"Changed files: {len(changed)}")
    for name in changed:
        print(f"- {name}")


if __name__ == "__main__":
    main()