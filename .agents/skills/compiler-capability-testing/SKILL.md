---
name: compiler-capability-testing
description: Design, implement, or audit compiler tests that are layered by frontend, IR, target language, toolchain, hardware platform, and runtime capability. Use when CUDA, Triton, TileLang, vendor backends, optional dependencies, or GPU features differ across CI machines and tests need precise collection, skip, or failure behavior.
---

# Compiler Capability Testing

Use this skill when one compiler targets environments with different languages, toolchains, devices, and feature subsets. Preserve lower-layer coverage even when a higher-layer runtime is unavailable.

## Mirror Compiler Layers

Organize tests as:

```text
frontend semantics
  -> generic IR and verifier
  -> common passes
  -> target-language lowering and emission
  -> hardware-platform specialization
  -> toolchain build
  -> runtime correctness
  -> performance
```

Do not make source/IR tests require a GPU. Do not make Triton collection import TileLang. Do not skip generic CUDA emission merely because NVCC or a compatible device is absent.

## Capability Model

Probe explicit capabilities rather than broad vendor labels:

- Python package or optional dependency.
- Target-language compiler availability and version.
- Build toolchain availability.
- Runtime and driver availability.
- Device family and compute capability.
- Supported dtype, intrinsic, memory size, thread limit, and language feature.
- Multi-device, stream, process, and filesystem-lock support when relevant.

Keep capability probes side-effect free during collection where possible. Import or initialize a GPU runtime only for tests that require it.

## Result Policy

- Pass: claimed behavior was exercised successfully.
- Fail: required behavior was available but incorrect.
- Skip: a precise declared capability is unavailable.
- Blocked: environment setup is broken or incomplete and the test could not establish capability.
- Not run: outside the selected validation scope.

Use skip reasons that name the missing feature. Never convert a compiler failure into a skip merely because the platform is unusual.

## Test Design

- Keep frontend, IR, verifier, pass, and emitter tests deterministic and mostly CPU-only.
- Parameterize target languages only when they share the same semantic assertion.
- Put language-specific syntax and diagnostic assertions in language suites.
- Put architecture-specific legality and intrinsic tests in platform suites.
- Put materializer tests behind toolchain/runtime capabilities.
- Keep performance tests outside ordinary correctness CI unless thresholds are stable and controlled.
- Ensure optional backend imports cannot break unrelated test collection.

When a failure is known to be environmental, record the diagnosis and do not rerun unchanged commands repeatedly. Change the environment, capability predicate, or test scope first.

## Validation Matrix

For every claimed target, report independently:

| Layer | Compile-only machine | Compatible GPU machine |
| --- | --- | --- |
| Frontend/IR/common passes | required | required |
| Language emission | required when dependency allows | required |
| Hardware specialization | simulated capability tests | real capability tests |
| Build | toolchain-gated | required when claimed |
| Runtime correctness | skipped with reason | required |
| Performance | not run | separate controlled run |

Read `references/capability-test-checklist.md` when designing markers, fixtures, or a CI matrix.
