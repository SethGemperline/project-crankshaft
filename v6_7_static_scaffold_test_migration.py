from __future__ import annotations

from pathlib import Path
import re


MODULE = "objective_tree_demo_templates"
OLD_NAME = "build_default_novel_objective_tree_static"
STATIC_NAME = "build_default_novel_objective_tree_static"


def repair_text(text: str) -> str:
    # Fix duplicated import prefix:
    # from objective_tree_demo_templates import from objective_tree_demo_templates import X
    text = re.sub(
        rf"from {MODULE} import\s+from {MODULE} import\s+",
        f"from {MODULE} import ",
        text,
    )

    # Collapse accidental double-static names.
    text = text.replace(
        "build_default_novel_objective_tree_static",
        STATIC_NAME,
    )

    # Fix typo/mangled names seen in Problems panel.
    text = text.replace(
        "build_default_novel_objective_tree_static",
        STATIC_NAME,
    )
    text = text.replace(
        "build_default_novel_objective_tree_static",
        STATIC_NAME,
    )

    # Fix bare broken import line.
    text = re.sub(
        rf"^from {MODULE} import\s*$",
        f"from {MODULE} import {STATIC_NAME}",
        text,
        flags=re.MULTILINE,
    )

    # Fix trailing comma import line.
    text = re.sub(
        rf"^from {MODULE} import {STATIC_NAME},\s*$",
        f"from {MODULE} import {STATIC_NAME}",
        text,
        flags=re.MULTILINE,
    )

    # Migrate remaining old builder references in v5/v6 regression tests.
    text = re.sub(
        rf"\b{OLD_NAME}\b(?!_static)",
        STATIC_NAME,
        text,
    )

    return text


def main() -> None:
    changed: list[str] = []

    paths = sorted(
        list(Path(".").glob("v5_*.py"))
        + list(Path(".").glob("v6_*.py"))
    )

    for path in paths:
        if path.name == Path(__file__).name:
            continue

        text = path.read_text(encoding="utf-8")
        new_text = repair_text(text)

        if new_text != text:
            path.write_text(new_text, encoding="utf-8")
            changed.append(path.name)

    print("V6.7 static scaffold migration repair v2 complete.")
    print(f"Changed files: {len(changed)}")

    for name in changed:
        print(f"- {name}")


if __name__ == "__main__":
    main()