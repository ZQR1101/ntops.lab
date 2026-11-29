---
name: ninetoothed-compiler-development
description: Bootstrap, diagnose, and run a safe development workflow for the NineToothed compiler and ntops.lab. Use when starting on a new machine, preparing a GPU workspace, selecting tests for Triton/CUDA/TileLang capabilities, implementing SSA/Layout/Launch IR or passes, reviewing backend changes, or validating a NineToothed PR.
---

# NineToothed Compiler Development

Use this skill as the entry point for NineToothed work. Reuse the sibling compiler skills for the detailed design task instead of duplicating their guidance here.

## Start Here

1. Locate an existing workspace before creating one. Treat uncommitted changes as user-owned.
2. Run `scripts/doctor.py --workspace <path>` and record the repository, Python, toolchain, and backend capability summary.
3. If the repositories are absent, run `scripts/bootstrap_workspace.py --workspace <path>`. This clones only through SSH and creates a shared virtual environment.
4. Read the checked-out `CONTRIBUTING.md`; repository rules override this skill when they differ.
5. Inspect the current branch, upstream, diff, and recent commits before editing. Never assume a local branch matches its remote.
6. State the compiler layer being changed, its input/output contract, and the tests that prove the change.

For exact commands and dirty-worktree handling, read `references/development-workflow.md`.

## Route The Task

Use the smallest relevant sibling skill:

| Task | Skill |
| --- | --- |
| Define IR layers or dialect boundaries | `$compiler-ir-architecture` |
| Lower Python/frontend constructs to SSA | `$compiler-ssa-lowering` |
| Add or reorganize passes | `$compiler-pass-pipeline` |
| Emit target source | `$compiler-backend-emitter` |
| Add Triton, CUDA, TileLang, or another backend | `$compiler-multibackend-porting` |
| Implement JIT, AOT, build, cache, or runtime handles | `$compiler-runtime-materialization` |
| Design tests for optional backends and hardware capabilities | `$compiler-capability-testing` |
| Prove lowering is generic | `$compiler-lowering-audit` |
| Broaden operator coverage | `$compiler-operator-coverage` |
| Measure or recover performance | `$compiler-performance-tuning` |
| Produce an auditable report | `$compiler-validation-reporting` |

Read `references/compiler-architecture.md` before a structural compiler change.

## Preserve Compiler Boundaries

Maintain this conceptual path unless the checked-out code has a documented replacement:

```text
Python/application source
  -> frontend semantic analysis
  -> SSA compute IR + Layout IR + Launch IR
  -> hardware-independent passes
  -> backend-language passes
  -> hardware-platform specialization
  -> backend emitter
  -> materializer/runtime
```

Apply these rules:

- Lower syntax and semantics, not kernel names.
- Keep compute, layout, launch, scheduling, source emission, and runtime materialization distinct.
- Make unsupported constructs fail with a source location; do not fall back to handwritten source or a legacy generator.
- Put shared semantics in shared modules. Put target-language behavior in that backend. Put device-family specialization below the language layer.
- Require every schedule field or metadata field to have a real consumer in a pass, emitter, launch plan, cache key, or runtime.
- Keep pure lowering free of GPU-driver initialization.

## Test By Capability

Do not equate a missing dependency or unsupported device feature with a compiler failure. Use `$compiler-capability-testing` and classify the machine first.

Default to parallel tests for this project:

```bash
python -m pytest -n 16
```

Run serial tests only when the user explicitly requests them or when isolating a demonstrated concurrency failure. Do not repeatedly rerun a test whose failure is already known to come from a missing CUDA, TileLang, Triton, or notebook dependency.

Before declaring success, verify at least:

- Frontend and SSA correctness.
- Pass ordering and verifier behavior.
- Source generation for each claimed backend.
- Runtime correctness only on capabilities the machine actually provides.
- Cache, AOT/build, reload, and concurrency behavior when touched.
- Ruff, formatting, contribution checks, and `git diff --check`.

## Finish Cleanly

- Review `git diff --stat`, `git diff`, untracked files, and staged files separately.
- Do not include local reports, benchmark logs, caches, credentials, or temporary scripts in production repositories.
- Do not commit or push unless the user explicitly asks.
- When asked to prepare a commit, stage only the intended files and provide a concise imperative commit message that follows `CONTRIBUTING.md`.
- Report commands actually run, capability-based skips, failures, and residual risks.
