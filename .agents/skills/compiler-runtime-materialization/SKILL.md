---
name: compiler-runtime-materialization
description: Design, implement, or audit compiler materializers, JIT/AOT/build flows, launch ABIs, binary caches, runtime handles, device/stream behavior, and cross-process artifact reload. Use when the user asks about JIT, AOT, build, runtime, materialization, cache keys, multi-GPU handles, empty launches, or loading generated binaries.
---

# Compiler Runtime Materialization

Use this skill after lowering and source emission are defined. Its boundary begins with a compiled source artifact plus a structured launch plan and ends with a callable handle or reloadable binary.

## Runtime Boundary

Keep one compilation path:

```text
frontend + IR + passes + emitter
  -> Compilation(final IR, source artifact, LaunchPlan, pass trace)
  -> backend materializer
  -> callable handle or BuiltArtifact
```

Expose equivalent backend operations where supported:

- `jit_materialize(compilation)` for in-process execution.
- `aot_build(compilation, output_dir)` for a binary and manifest.
- `load_built_artifact(path)` for cross-process reload.

Do not reconstruct SSA, layouts, signatures, or grid expressions inside the materializer. Consume `LaunchPlan` and artifact metadata produced by the compiler.

## Artifact And Handle Contracts

Distinguish:

- Source artifact: target language, source, entrypoint, final IR identity, pass trace.
- Built artifact: binary paths, manifest, compiler/toolchain identity, resolved architecture, launch ABI.
- Runtime handle: callable binding plus `_backend`, `_artifact`, `_ssa`, `_launch`, and `_pass_trace` inspection fields when the project exposes them.

Keep `caller` separate from backend selection. Backend chooses the generated language; caller chooses the user-facing invocation convention.

## Backend Ownership

Each backend owns its materializer and toolchain integration. Shared runtime code may own handles, ABI validation, cache primitives, locks, and argument binding.

Avoid:

- One backend importing another backend's private materializer helpers.
- A backend silently compiling through another backend as fallback.
- JIT, AOT, and build using different frontend or lowering paths.
- Runtime wrappers inferring shape, stride, or specialization from source text.

## Device And Concurrency Rules

- Pure `lower()` must not import or initialize a GPU runtime.
- Resolve `native` architecture during materialization and include the actual device capability in binary cache identity.
- Bind Torch callers to the current device and current stream unless the public API says otherwise.
- Native callers use a stable documented ABI with pointer, scalar, dynamic shape/stride, grid, block, and stream parameters.
- Skip zero-work launches in both Python and native wrappers.
- Scope mutable runtime state by device, context, specialization, and artifact as required.
- Use per-key locks and atomic writes; do not serialize all devices or all kernels through one global lock.
- Make multi-thread and multi-process behavior explicit. Never rely on one mutable global device handle.

## Cache Rules

Include all executable-affecting inputs in the cache key:

- Source and final lowered IR identity.
- Launch ABI and specialization values.
- Backend and backend version.
- Compiler/toolchain version and flags.
- Pass pipeline and options.
- Resolved architecture or compute capability.
- Relevant dtype, shape, stride, constexpr, and device properties.

Do not use file modification time as the primary validity check. Protect source, manifest, binary, and tuning cache writes with atomic replacement and inter-process locking.

## Validation

Test source-only lowering separately from materialization, then cover:

- JIT invocation and argument validation.
- AOT/build binary creation.
- Reload in a fresh process.
- Current device and stream propagation.
- Empty tensors and zero-block launches.
- Dynamic shape/stride, scalars, constexpr, and multiple outputs.
- Same kernel name with different source or specialization.
- Concurrent compilation and loading.
- Cache isolation across architectures and devices.

Read `references/materialization-checklist.md` before changing runtime or cache behavior.
