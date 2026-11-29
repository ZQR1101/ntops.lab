---
name: compiler-pass-pipeline
description: Design, implement, or audit compiler pass registries, pass pipelines, target-specific optimization stages, pass metadata, and autotune-controlled pass selection. Use when the user asks for 优化pass, pass registry, pipeline, lowering流程整理, hardware-independent vs hardware-specific passes, or compiler optimization architecture.
---

# Compiler Pass Pipeline

Use this skill to turn scattered lowering logic into an explicit compiler pipeline.

## Pipeline Shape

Organize passes by responsibility:

```text
frontend SSA
  -> canonicalization
  -> analysis
  -> high-level op decomposition
  -> target-language schedule/lowering
  -> hardware-platform legality and specialization
  -> source emission
```

Keep source emission separate from IR-to-IR passes unless the project already models target source as an IR.

## Pass Categories

- Hardware independent: canonicalization, type cleanup, CSE, DCE, algebraic simplification, effect analysis, linalg decomposition, and index simplification.
- Target language: Triton/CUDA/TVM/TileLang syntax-level scheduling, memory model, parallel mapping, and available dialect operations.
- Hardware platform: architecture legality, intrinsic selection, resource filtering, tensorization, vector width, and device-specific schedule choices.
- Reporting only: trace capture, IR snapshot rendering, artifact metadata.

First produce a valid baseline for the target language. Apply hardware specialization only after the language-level path is complete.

## Registry Rules

Each pass descriptor should include:

- Stable pass name.
- Category and phase.
- Supported backends.
- Supported target languages and required hardware capabilities.
- Factory or callable.
- Description and tags.
- Default-enabled flag.

The pipeline executor should:

- Validate pass names before running.
- Reject unsupported backend/pass combinations.
- Append pass names to `pass_trace`.
- Store pipeline selection and pass options in metadata.
- Accept explicit custom pipelines and autotune-selected pipelines.
- Reject options and schedule candidates without real transformation, emitter, launch, or runtime consumers.

## Implementation Pattern

```text
PassContext {
  target_language
  hardware_target
  capabilities
  compiler_options
  kernel_metadata
  pass_options
  pipeline_spec
}

Pass.run(program, context) -> program
```

Passes should return a new IR object or a clearly controlled mutation. Prefer immutable IR records when auditability matters.

## Validation

- Test default pipeline order for every backend.
- Test custom pipeline overrides.
- Test unsupported pass/backend rejection.
- Test metadata contains `pass_trace`, selected passes, schedule, and optimization policy.
- Test pass idempotence where expected.
- Test candidate legality and record rejection reasons.
- Test that every selected schedule changes lowered IR, generated source, or launch behavior as intended.

## Reference

Read `references/pass-design-checklist.md` when designing a new pass or reviewing a pipeline.
