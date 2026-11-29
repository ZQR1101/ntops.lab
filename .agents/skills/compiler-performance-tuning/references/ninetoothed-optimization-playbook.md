# NineToothed Optimization Playbook

This playbook captures reusable lessons from optimizing compiler-generated elementwise, reduction, normalization, matrix, and fused kernels. Apply the ideas by IR pattern and execution model, never by kernel name.

## Diagnose By First Divergence

Compare baseline and candidate at each boundary:

1. Compute SSA: operation count, types, reductions, regions, and effects.
2. Layout IR: composed views, coordinate maps, shape/stride symbols, and predicates.
3. Scheduled SSA: tile domain, reduction domain, parallel mapping, and memory plan.
4. Target lowering: intrinsic selection, fallback path, precision, and vector width.
5. Emitted source: duplicated index arithmetic, load/store shape, control flow, and launch constants.
6. Runtime: specialization, cache hit, launch count, stream, and Python overhead.

Fix the earliest incorrect or unnecessarily expensive representation. Later text-level cleanup cannot reliably compensate for a poor schedule or layout.

## Index And Layout Optimization

- Canonicalize affine add/multiply/floor-divide/modulo expressions before emission.
- Reuse stable symbolic values for repeated shapes, strides, offsets, and tile coordinates.
- Hoist loop-invariant shape and index calculations.
- Compose view transformations once; do not repeatedly reconstruct source coordinates per consumer.
- Simplify predicates together with index maps so removed bounds checks do not leave dead arithmetic.
- Preserve structured index expressions until the backend renders target literals and integer types.

Measure instruction count and generated-source structure as well as runtime. Index simplification often matters most in bandwidth-bound elementwise, softmax, and normalization kernels.

## Reduction Optimization

- Model the exact reduction domain before choosing a schedule.
- Separate output/program axes from reduction axes; an incorrect domain can be numerically valid on a sample while creating redundant work.
- Select serial, warp, block, hierarchical, or multi-stage reduction by extent and target capability.
- Reuse partial reductions when several outputs consume the same domain.
- Keep a generic loop/tree fallback when a target intrinsic or dtype is illegal.
- Check synchronization, neutral values, accumulation dtype, non-power-of-two extents, and empty domains.

For softmax and normalization, inspect whether max, sum, normalization, and optional affine operations share index work and whether intermediate values stay in registers/local storage.

## Schedule And Intrinsic Selection

- Generate a valid language-level schedule before hardware specialization.
- Filter tile, thread, warp, stage, vector, and tensorization candidates by real resource and dtype constraints.
- Require selected schedule fields to change IR, emitted source, launch geometry, or runtime behavior.
- Keep candidate ordering deterministic and record rejection reasons.
- Do not claim autotuning unless candidates are compiled, benchmarked, and the winner is cached by specialization and device.
- Preserve a correct generic fallback for unsupported architecture or intrinsic combinations.

## Memory And Runtime

- Favor coalesced global access and minimize redundant loads/stores.
- Use shared/local staging only when reuse compensates for synchronization and occupancy cost.
- Track register/shared-memory growth when increasing tiles or fusion.
- Avoid recompilation by making cache identity complete and stable.
- Separate compile, first-call tuning, and steady-state launch overhead.
- Scope runtime state and winners by device/context; a global mutable handle can hide both correctness and performance bugs on multi-GPU systems.

## Minimal Regression Recovery

When a prior commit was faster:

1. Benchmark the known-fast commit, current commit, and known-fast commit again.
2. Compare generated IR/source and launch metadata, not only the Python diff.
3. Bisect or selectively revert production logic to identify the first performance-changing decision.
4. Restore the smallest semantic/schedule choice instead of rewriting the backend.
5. Re-run correctness and every performance point listed in the PR description.

Do not change tests or benchmark methodology merely to recover the headline number.
