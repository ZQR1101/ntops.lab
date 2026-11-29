# NineToothed Development Workflow

## Repository Set

Use SSH repository URLs:

```text
git@github.com:infinitensor/ninetoothed
git@github.com:infinitensor/ntops.lab
git@github.com:infinitensor/ninetoothed.skill
```

Never put a private key in a repository, skill, shell history, report, or generated configuration. Use the machine's SSH agent or a user-managed `~/.ssh/config` entry.

## New Machine

From the installed skill directory:

```bash
python scripts/bootstrap_workspace.py --workspace ~/ntbackend
~/ntbackend/.venv/bin/python scripts/doctor.py --workspace ~/ntbackend --probe-runtime
```

If the workspace intentionally uses another environment, pass it explicitly with `--python /path/to/venv/bin/python`.

The bootstrap script is idempotent and conservative:

- It clones missing repositories through SSH.
- It does not overwrite an existing repository.
- It creates one workspace virtual environment.
- It installs NineToothed editable with development requirements.
- It installs `pytest-xdist` for the default parallel test workflow.
- It installs ntops.lab editable when requested.
- It configures the repository-provided Git hooks when present.
- It does not install CUDA, a GPU driver, or TileLang automatically.

Use `--skip-install` for source-only inspection. Use `--dry-run` to review commands first.

## Existing Workspace Audit

Before any edit, inspect:

```bash
git status --short --branch
git remote -v
git log -5 --oneline --decorate
git diff --stat
git diff --cached --stat
```

Then establish:

1. The requested base branch or PR head.
2. Whether the local branch has an upstream and whether it is ahead/behind.
3. Which changes already existed before this task.
4. Whether a clean worktree or a separate `git worktree` is needed.

Do not reset, checkout over, delete, or reformat unrelated user changes. If a remote update is needed, preserve the current diff first and use fast-forward or rebase only when the user requested that operation.

## Branch And Commit Rules

Follow the checked-out `CONTRIBUTING.md`. Current NineToothed conventions include:

- Branch names use lowercase kebab-case, at most 50 characters.
- Do not add assistant names to branch names.
- Commit messages and PR titles begin with a capital letter, use imperative mood, and have no trailing punctuation.
- Keep each commit coherent and reviewable.

## Implementation Loop

1. Read the source path and its callers before proposing a new abstraction.
2. Identify the compiler layer and ownership boundary.
3. Add or update the smallest test that proves the missing semantic contract.
4. Implement without legacy fallback, kernel-name dispatch, or backend source passthrough.
5. Run targeted tests during iteration.
6. Run the parallel validation tier appropriate for the machine.
7. Inspect generated SSA, source, launch ABI, and pass trace when changing lowering.
8. Compare performance only after correctness is stable.

For performance regressions, use A/B/A measurements on the same device and process conditions. Separate compilation time from steady-state runtime, warm up first, synchronize correctly, and retain the exact commit, shape, dtype, backend, and toolchain versions.

## Pre-Submission Checklist

```bash
ruff format --check
ruff check
python scripts/check_contributing_style.py
git diff --check
python -m pytest -n 16
```

Use the repository's current commands if they differ. Run a serial suite only when explicitly requested.

Before staging, remove generated reports and caches from the intended diff. Before committing, verify author identity with `git config user.name` and `git config user.email`.
