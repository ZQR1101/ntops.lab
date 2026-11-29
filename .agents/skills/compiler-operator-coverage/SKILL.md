---
name: compiler-operator-coverage
description: Design or expand compiler operator and kernel coverage suites across elementwise, indexing, reductions, scans, linalg, control flow, fused kernels, and complex attention-like workloads. Use when the user asks for 算子覆盖, 20个典型算子, generalization testing, ntops coverage, or ensuring compiler lowering supports diverse workloads.
---

# Compiler Operator Coverage

Use this skill to build a coverage suite that proves a compiler handles categories of computation, not just handpicked demos.

This skill owns semantic workload diversity. Use `$compiler-capability-testing` for dependency, target-language, toolchain, and hardware-platform gating.

## Coverage Categories

Include cases from these groups:

- Simple elementwise unary/binary.
- Broadcast and mixed-shape elementwise.
- Multi-output elementwise.
- Indexing, slicing, transpose, and view offset cases.
- Fill/copy/cast.
- Scalar reductions.
- Axis reductions.
- Row-wise reductions.
- Softmax/log-softmax.
- Norms such as layernorm and RMSNorm.
- Dot/matmul.
- Loop-carried accumulation.
- If/select/masking.
- Atomic updates.
- Random or math intrinsic-heavy kernels.
- Fused kernels with multiple intermediate tensors.
- Attention-like exp + reduction + dot regions.

## Selection Rules

- Prefer semantic diversity over many variants of the same shape.
- Include small and non-power-of-two shapes.
- Include dtype variation where the compiler supports it.
- Include layouts/views that stress index lowering.
- Include at least one complex fused kernel where no single whole-op template should exist.

## Test Matrix

For every selected operator, track:

| Field | Meaning |
| --- | --- |
| source | input DSL/application code |
| required IR features | opcodes, regions, reductions, effects |
| backends | codegen target list |
| compile status | per backend |
| runtime correctness | per backend |
| performance | per backend when measurable |
| known gaps | unsupported syntax/op/dtype/backend |

## Reference

Read `references/operator-suite-categories.md` when selecting benchmark or validation operators.
