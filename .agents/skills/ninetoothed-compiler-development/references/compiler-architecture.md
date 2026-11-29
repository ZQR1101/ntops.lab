# NineToothed Compiler Architecture Guardrails

This reference describes placement rules, not a frozen file tree. Read the current code before applying it.

## Layer Contracts

| Layer | Owns | Must not own |
| --- | --- | --- |
| Frontend | Python/DSL syntax, name binding, types, views, source diagnostics | Target syntax or runtime compilation |
| Compute SSA | Fine-grained values, operations, regions, effects, def-use | Kernel-name templates or launch policy |
| Layout IR | Shapes, strides, coordinate maps, predicates, access plans | Backend source strings |
| Launch IR | Public ABI, dynamic parameters, grid/block domain, specialization | Device compilation or Python call binding |
| Common passes | Canonicalization, verification, CSE/DCE, algebraic and shape simplification | Target-language intrinsics |
| Language backend | Triton/CUDA/TileLang dialect selection, syntax, language schedules | Unrelated backend branches |
| Hardware specialization | Architecture constraints, intrinsic legality, resource filtering | Redefining frontend semantics |
| Emitter | Deterministic target source from lowered IR | Semantic guessing or hidden optimization policy |
| Materializer/runtime | Toolchain invocation, binary cache, streams, ABI binding, reload | AST/SSA construction |

## Pass Ordering

Use three explicit optimization strata:

```text
common semantics
  -> target-language lowering and optimization
  -> hardware-platform specialization
```

A language backend should first be able to emit a portable baseline for that language. Hardware-specific passes may then select legal intrinsics, schedules, memory scopes, or launch parameters for the detected target.

Each pass needs:

- A stable name and phase.
- Explicit input and output invariants.
- A verifier boundary.
- Options with actual consumers.
- Tests for transformation and rejection paths.
- Pass-trace visibility.

Do not attach descriptive metadata to every operation when it has no lowering consumer. Do not hide target specialization inside shared SSA walkers.

## Backend Shape

Keep backend modules structurally symmetric where the capabilities are equivalent:

```text
backend registration and policy
target-language and hardware-pass registration
backend emitter strategy
backend materializer
backend tests
```

Shared code may contain traversal, generic expression planning, immutable IR utilities, cache primitives, and ABI binding. Shared code must not branch on concrete backend names when a capability or strategy method can own the behavior.

## Generality Evidence

To prove a lowering path is compiler-driven:

1. Start from only NineToothed source and input tensor specifications.
2. Capture frontend SSA, transformed SSA, Layout/Launch IR, pass trace, and target artifact.
3. Show the same opcode path across dissimilar examples such as elementwise, reduction, control flow, matmul, and attention.
4. Search production code for kernel-name dispatch and embedded complete kernel templates.
5. Verify unsupported syntax fails closed rather than selecting a legacy path.

General support requires syntax and semantic coverage, not just successful execution of named examples.

## Extension Questions

Before adding an op, pass, or backend, answer:

- Is this new source semantics, generic IR semantics, schedule policy, target-language behavior, or hardware specialization?
- Which verifier catches malformed state after the change?
- Which existing layer consumes every new field?
- Can another backend reuse the generic portion without importing target-private helpers?
- Does pure lowering remain independent of GPU runtime initialization?
- What compile-only and runtime tests demonstrate the boundary?
