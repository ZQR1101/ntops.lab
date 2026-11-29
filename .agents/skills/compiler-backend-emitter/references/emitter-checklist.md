# Backend Emitter Checklist

## Required Support

- scalar constants
- arithmetic and comparisons
- tensor loads and stores
- masks and bounds checks
- loops and loop-carried values
- conditionals and select
- reductions
- math calls
- shape/index expressions

## Backend Strategy Surface

Minimum methods:

- `symbol`
- `literal`
- `load`
- `store`
- `local_decl`
- `loop_header`
- `call`
- `where`
- `cast`
- control-flow and reduction rendering hooks
- module and entrypoint rendering

## Audit Checks

- No kernel-name dispatch.
- No whole-operator backend templates.
- Source emission begins from IR effects.
- Generated source and metadata are returned together.
- Backend wrapper code is small and target-specific only.
- Shared traversal does not test concrete backend identity.
- Every schedule/intrinsic field consumed by the emitter changes executable source.
- Toolchain invocation, binary cache, streams, and runtime loading remain outside the emitter.
