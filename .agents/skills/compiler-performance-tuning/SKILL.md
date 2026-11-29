---
name: compiler-performance-tuning
description: Benchmark and improve compiler-generated kernel performance through IR optimizations, schedule choices, target-language and hardware-platform passes, and fair baseline comparison. Use when the user asks for 性能对比, optimization pass performance, flash attention performance, generated kernel tuning, regression recovery, or backend performance reports.
---

# Compiler Performance Tuning

Use this skill after generated code is correct and the lowering path is known to be generic.

## Tuning Workflow

1. Freeze correctness tests, shapes, dtypes, launch conditions, and representative inputs.
2. Capture generated IR, source, launch plan, cache identity, and pass trace for the baseline.
3. Reproduce the regression or gap with isolated A/B/A runs on the same idle device.
4. Locate the first compiler layer where the generated program diverges: compute IR, layout/indexing, schedule, language lowering, hardware specialization, emitter, or runtime.
5. Make the smallest production change that restores the desired lowered form.
6. Re-run correctness before measuring all declared performance points.
7. Report speedups, regressions, variance, and residual gaps without selecting only favorable shapes.

## Optimization Areas

- Index expression CSE.
- Affine index canonicalization and reuse of stable symbolic expressions.
- Dead code elimination.
- Constant folding and algebraic simplification.
- Loop-invariant code motion.
- Layout/view composition and predicate simplification.
- Loop tiling and loop reordering.
- Vectorization.
- Memory coalescing.
- Shared/local memory staging.
- Correct reduction-domain modeling and hierarchical reduction lowering.
- Tensorization or intrinsic selection.
- Backend-specific math precision choices.
- Launch geometry, specialization, compile cache, and Python/runtime overhead.

## Benchmark Discipline

- Use the same data shapes, dtypes, and device.
- Use synchronization around timing.
- Separate compile time and runtime.
- Run enough iterations for stable medians.
- Ensure no unrelated process is using the measured GPU.
- Use isolated compiler and tuning caches when comparing commits.
- Prefer multiple rounds and a minimum accumulated measurement duration over one short timing.
- Report correctness error alongside timing.
- Keep generated source artifacts for reproducibility.

## Avoid

- Replacing generated code with a handwritten optimized kernel.
- Comparing unfused compiler output against a fused baseline without saying so.
- Optimizing only one demo shape.
- Hiding failed backends in aggregate numbers.
- Calling metadata-only changes an optimization when source and launch behavior are unchanged.
- Adding schedule candidates that are never selected, benchmarked, or consumed.
- Recovering one benchmark point while silently regressing the rest of the declared matrix.

## Reference

Read `references/perf-investigation-checklist.md` for measurement discipline and `references/ninetoothed-optimization-playbook.md` for compiler-layer diagnosis and optimization patterns.
