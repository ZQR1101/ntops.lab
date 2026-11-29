#!/usr/bin/env python3
"""Create a conservative NineToothed development workspace."""

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path


REPOSITORIES = {
    "ninetoothed": "git@github.com:infinitensor/ninetoothed",
    "ntops.lab": "git@github.com:infinitensor/ntops.lab",
}

DEVELOPMENT_PACKAGES = ("pytest-xdist",)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--workspace",
        type=Path,
        default=Path.home() / "ntbackend",
        help="workspace directory (default: ~/ntbackend)",
    )
    parser.add_argument(
        "--python",
        default=sys.executable,
        help="Python used to create the virtual environment",
    )
    parser.add_argument(
        "--ninetoothed-ref",
        default="master",
        help="branch or tag to clone for NineToothed",
    )
    parser.add_argument(
        "--ntops-ref",
        default="master",
        help="branch or tag to clone for ntops.lab",
    )
    parser.add_argument(
        "--without-ntops-lab",
        action="store_true",
        help="do not clone or install ntops.lab",
    )
    parser.add_argument(
        "--skip-install",
        action="store_true",
        help="clone and create the venv without installing packages",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="print actions without changing the filesystem",
    )

    return parser.parse_args()


def display_command(command: list[str]) -> str:
    return " ".join(subprocess.list2cmdline([part]) for part in command)


def run(command: list[str], *, cwd: Path | None = None, dry_run: bool) -> None:
    location = f" (cwd={cwd})" if cwd else ""
    print(f"+ {display_command(command)}{location}")

    if dry_run:
        return

    subprocess.run(command, cwd=cwd, check=True)


def require_program(program: str) -> None:
    if shutil.which(program) is None:
        raise SystemExit(f"Required program is not available: {program}")


def ensure_repository(
    workspace: Path,
    name: str,
    ref: str,
    *,
    dry_run: bool,
) -> Path:
    destination = workspace / name

    if destination.exists():
        if not (destination / ".git").exists():
            raise SystemExit(f"Refusing to overwrite non-Git path: {destination}")

        print(f"= Keep existing repository: {destination}")

        return destination

    run(
        [
            "git",
            "clone",
            "--branch",
            ref,
            "--origin",
            "origin",
            REPOSITORIES[name],
            str(destination),
        ],
        dry_run=dry_run,
    )

    return destination


def venv_python(venv: Path) -> Path:
    if os.name == "nt":
        return venv / "Scripts" / "python.exe"

    return venv / "bin" / "python"


def create_venv(venv: Path, python: str, *, dry_run: bool) -> Path:
    executable = venv_python(venv)

    if executable.exists() or dry_run and venv.exists():
        print(f"= Keep existing virtual environment: {venv}")

        return executable

    run([python, "-m", "venv", str(venv)], dry_run=dry_run)

    return executable


def install_packages(
    python: Path,
    ninetoothed: Path,
    ntops_lab: Path | None,
    *,
    dry_run: bool,
) -> None:
    run([str(python), "-m", "pip", "install", "--upgrade", "pip"], dry_run=dry_run)
    run(
        [str(python), "-m", "pip", "install", "-e", f"{ninetoothed}[all]"],
        dry_run=dry_run,
    )

    requirements = ninetoothed / "requirements.txt"

    if requirements.exists() or dry_run:
        run(
            [str(python), "-m", "pip", "install", "-r", str(requirements)],
            dry_run=dry_run,
        )

    run(
        [str(python), "-m", "pip", "install", *DEVELOPMENT_PACKAGES],
        dry_run=dry_run,
    )

    if ntops_lab is not None:
        run(
            [str(python), "-m", "pip", "install", "-e", f"{ntops_lab}[dev]"],
            dry_run=dry_run,
        )


def configure_hooks(repository: Path, *, dry_run: bool) -> None:
    hooks = repository / ".githooks"

    if hooks.is_dir() or dry_run:
        run(
            ["git", "config", "core.hooksPath", ".githooks"],
            cwd=repository,
            dry_run=dry_run,
        )


def main() -> int:
    args = parse_args()
    workspace = args.workspace.expanduser().resolve()

    require_program("git")

    if not args.dry_run:
        workspace.mkdir(parents=True, exist_ok=True)

    ninetoothed = ensure_repository(
        workspace,
        "ninetoothed",
        args.ninetoothed_ref,
        dry_run=args.dry_run,
    )
    ntops_lab = None

    if not args.without_ntops_lab:
        ntops_lab = ensure_repository(
            workspace,
            "ntops.lab",
            args.ntops_ref,
            dry_run=args.dry_run,
        )

    python = create_venv(
        workspace / ".venv",
        args.python,
        dry_run=args.dry_run,
    )

    if not args.skip_install:
        install_packages(
            python,
            ninetoothed,
            ntops_lab,
            dry_run=args.dry_run,
        )

    configure_hooks(ninetoothed, dry_run=args.dry_run)
    print("\nWorkspace prepared without changing any existing branch.")
    print(f"NineToothed: {ninetoothed}")
    print(f"Python: {python}")
    print("Run doctor.py next to classify backend capabilities.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
