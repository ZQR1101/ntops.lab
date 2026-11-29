# Runtime Materialization Checklist

## Compilation Input

- Does the materializer receive final IR, source artifact, LaunchPlan, and pass trace?
- Is backend selection already resolved?
- Are public parameters, dynamic dimensions, strides, grid, block, and specialization structured rather than parsed from source?
- Does pure lowering remain GPU-runtime independent?

## JIT And AOT

- Do JIT, AOT, and build share the same compilation result?
- Does every claimed backend produce a real executable artifact?
- Can the AOT artifact reload in a fresh process without recompiling?
- Is the manifest versioned and sufficient to validate ABI compatibility?
- Are backend-specific toolchain failures actionable and fail closed?

## Runtime Correctness

- Reject unknown, duplicate, missing, wrong-rank, wrong-dtype, and wrong-device arguments.
- Use the caller's active stream when required.
- Skip launches when the logical work size is zero.
- Keep handles and specialization winners isolated by device/context.
- Test simultaneous threads, processes, devices, and cache keys.

## Cache Identity

- Backend and backend version.
- Source and final IR identity.
- LaunchPlan and specialization key.
- Pipeline, pass options, backend options, and tuning winner.
- Compiler/toolchain version and command-line flags.
- Explicit architecture or resolved native compute capability.
- Atomic writes and inter-process locks.

## Boundary Audit

- No backend imports another backend's private materializer implementation.
- No materializer builds frontend or SSA objects.
- No runtime wrapper parses generated source for semantic information.
- No global lock unnecessarily serializes independent devices or kernels.
- No source artifact is marked executable before a binary or callable exists.
