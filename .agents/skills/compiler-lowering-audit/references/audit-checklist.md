# Lowering Audit Checklist

## Static Audit

- List backend lower functions.
- Search for kernel-specific branches.
- Confirm unified emitter or equivalent generic mechanism.
- Confirm original source is kept only for provenance.
- Confirm final artifact metadata contains IR and pass trace.
- Trace public lower/JIT/make/AOT/build entrypoints to the unified compiler.
- Find production modules, options, and schedule candidates with no callers or consumers.
- Confirm emitter and materializer boundaries do not use cross-backend fallbacks.

## Dynamic Audit

- Run at least one elementwise kernel.
- Run at least one indexing/view kernel.
- Run at least one reduction.
- Run at least one loop-carried kernel.
- Run at least one linalg decomposition case.
- Run at least one fused/complex kernel.

## Report Evidence

- Include the exact command or script used.
- Include paths to generated artifacts.
- Include expected and actual results.
- Include max absolute/relative errors for numeric kernels.
- Include compile/runtime failures with logs.
- Include capability-based skips separately from compiler failures.
- Include a fresh-process reload when executable artifacts are claimed.
