---
name: compiler-multibackend-porting
description: Add or extend compiler backend targets while preserving a shared IR and pass pipeline. Use when the user asks to support a new backend language or hardware target such as CUDA, Triton, TileLang, TVM, AscendC, BangC, LLVM, ROCm, or vendor DSLs from one compiler IR.
---

# Compiler Multi-Backend Porting

Use this skill when adding a backend without turning the compiler into a collection of handwritten kernels.

## Porting Workflow

1. Identify the target programming language and its portable execution model: grid/thread model, buffer model, memory scopes, and control flow.
2. Separately identify hardware platforms, architecture constraints, intrinsics, and toolchains supported by that language.
3. Map existing IR concepts to a correct language-level baseline.
4. Add hardware capability metadata and specialization passes without removing the baseline.
5. Extend the backend emitter strategy and add an independent materializer.
6. Add compile-only tests first, hardware legality tests second, runtime correctness tests third, and performance tests last.
7. Audit that no backend path dispatches on kernel names, whole operators, or another backend as fallback.

## Backend Mapping Table

Create a table like:

| IR concept | Existing behavior | New backend mapping |
| --- | --- | --- |
| program id / block id | target dependent | ... |
| thread id | target dependent | ... |
| global load/store | pointer or buffer | ... |
| local scalar | register/local | ... |
| shared memory | explicit or managed | ... |
| loop | `scf.for` | ... |
| math exp/sqrt | intrinsic call | ... |
| reduction | loop/tree/intrinsic | ... |
| dot/matmul | loops/tensor intrinsic | ... |

## Required Code Touchpoints

- Backend enum/registry.
- Backend class implementing `lower`.
- Target-language source renderer.
- Language-level pass list and portable schedule policy.
- Hardware-platform capability and specialization policy.
- Backend materializer, toolchain, ABI, and cache identity.
- Tests for backend capabilities and artifact metadata.
- End-to-end codegen smoke tests.

## Validation Ladder

1. Artifact generation for elementwise add.
2. Artifact generation for indexing/view cases.
3. Reductions.
4. Loops and conditionals.
5. Matmul or dot after decomposition.
6. Complex fused kernels.
7. Hardware-specific intrinsic legality and generic fallback.
8. Runtime correctness and artifact reload.
9. Performance comparison.

## Reference

Read `references/backend-porting-matrix.md` when planning a new backend.
