---
name: compiler-backend-emitter
description: Design, implement, or audit backend source emitters that translate final SSA or target-lowered IR into source artifacts such as Triton, CUDA, TileLang, TVM, LLVM IR, or C++. Use when the user asks how final IR becomes code, source emission, codegen emitter boundaries, target strategy design, or avoiding per-kernel templates.
---

# Compiler Backend Emitter

Use this skill for the source-generation hop. Runtime compilation and executable loading belong to `$compiler-runtime-materialization`.

## Emitter Architecture

Prefer this structure:

```text
backend.lower(kernel_ir)
  -> run/receive target-annotated IR
  -> create backend emitter strategy
  -> walk IR effects and def-use through shared traversal
  -> render module wrapper
  -> return source Artifact
```

The target object should own syntax differences:

- load/store spelling
- local variable declarations
- loop headers
- conditionals
- math/intrinsic function names
- pointer/buffer references
- kernel/module wrapper syntax

The materializer owns toolchain invocation, binary packaging, runtime wrappers, stream binding, and reload.

## Demand-Driven Emission

Do not sequentially emit every pure SSA op. Instead:

1. Find top-level effect ops such as stores, atomics, resultless loops, and resultless conditionals.
2. Emit each effect.
3. When an effect needs a value, recursively emit that value's producer.
4. Memoize emitted values.
5. Skip dead pure producers.

This keeps codegen generic because it follows dataflow, not kernel identity.

## Backend Separation

Keep backend differences in:

- backend strategy/capability methods.
- module wrapper renderers.
- target-language dialect operations produced by passes.

Avoid:

- `lower_attention`, `lower_matmul`, `lower_reduction` dispatch in backend files.
- reading original source text as a fallback.
- embedding large handwritten kernel strings.
- choosing templates by kernel name.
- branching on concrete backend names inside shared SSA traversal.
- importing private helpers from another backend emitter.
- consuming schedule metadata only in comments or artifact descriptions.

## Artifact Metadata

Every artifact should include:

- backend name and language
- entrypoint
- source route
- lowering IR name
- pass trace
- target backend metadata
- rendered IR snapshot or serializable IR
- generated source file names

Do not mark a source artifact executable; use a distinct built-artifact type after materialization.

## Reference

Read `references/emitter-checklist.md` when implementing or auditing an emitter.
