#!/usr/bin/env python3
"""Install every skill in ninetoothed.skill into a Codex home directory."""

import argparse
import os
import shutil
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source",
        type=Path,
        default=Path(__file__).resolve().parents[2],
        help="ninetoothed.skill repository root",
    )
    parser.add_argument(
        "--codex-home",
        type=Path,
        default=Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")),
        help="Codex home directory",
    )
    parser.add_argument(
        "--mode",
        choices=("copy", "symlink"),
        default="copy",
        help="installation mode (default: copy)",
    )

    return parser.parse_args()


def discover_skills(source: Path) -> list[Path]:
    return sorted(
        path
        for path in source.iterdir()
        if path.is_dir() and (path / "SKILL.md").is_file()
    )


def install(source: Path, destination: Path, mode: str) -> str:
    if destination.exists() or destination.is_symlink():
        return "exists"

    if mode == "symlink":
        destination.symlink_to(source, target_is_directory=True)
    else:
        shutil.copytree(
            source,
            destination,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"),
        )

    return "installed"


def main() -> int:
    args = parse_args()
    source = args.source.expanduser().resolve()
    skills_root = args.codex_home.expanduser().resolve() / "skills"

    if not source.is_dir():
        raise SystemExit(f"Skill repository does not exist: {source}")

    skills = discover_skills(source)

    if not skills:
        raise SystemExit(f"No skill directories found in: {source}")

    skills_root.mkdir(parents=True, exist_ok=True)

    for skill in skills:
        destination = skills_root / skill.name
        state = install(skill, destination, args.mode)
        print(f"{state:9} {skill.name} -> {destination}")

    print("\nExisting skills were left unchanged. Restart Codex if needed.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
