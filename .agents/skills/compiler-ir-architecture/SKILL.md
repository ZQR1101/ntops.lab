---
name: compiler-ir-architecture
description: Design or review a layered compiler intermediate representation (IR), especially SSA-like IR, dialect boundaries, type/effect/control-flow modeling, and lowering stages. Use when the user asks for 编译器IR设计, SSA IR, 多层IR, lowering架构, IR可表达性/可扩展性, or how to avoid coarse operator-template IR.
---

# Compiler IR Architecture

Use this skill to design an IR system that can support real compiler lowering, optimization, auditing, and multi-backend code generation.

## Core Workflow

1. Identify the source language and target backends.
2. Define the semantic boundary of each IR layer.
3. Keep computation fine-grained: arithmetic, tensor access, control flow, memory effects, reductions, shape/index ops.
4. Avoid whole-kernel nodes such as `AttentionOpIR` or `MatmulKernelIR` unless they are explicitly temporary frontend conveniences that must be decomposed before backend generation.
5. Specify how each IR layer is produced, consumed, verified, and rendered for debugging.
6. Define extension hooks before optimizing: new opcodes, dialects, pass registry, target annotation, and source emission.

## Recommended IR Layers

Use layers like these unless the repository already has stronger conventions:

```text
source syntax / AST
  -> tensor/type/view semantics
  -> compute SSA + Layout IR + Launch IR
  -> verified/canonical SSA
  -> hardware-independent optimization
  -> target-language lowering
  -> hardware-platform specialization
  -> target source artifact
```

Separate "what is computed" from "how it runs":

- Compute IR: scalar ops, tensor ops, reductions, loops, conditionals, memory effects.
- Schedule IR or metadata: tiling, vector width, thread mapping, memory scope, intrinsic choices.
- Artifact layer: emitted source, compiler flags, entrypoint, validation metadata.

## Design Rules

- Model values with def-use structure, preferably SSA names.
- Model side effects explicitly with operations such as `mem.store`, `mem.atomic_add`, or `effect.token`.
- Model structured control flow with regions/blocks rather than text snippets.
- Keep tensor layout and view indexing as typed metadata or explicit index ops.
- Make shape/index operations first-class enough that backend emitters do not guess dimensions from strings.
- Keep source shape/stride, coordinate maps, predicates, launch ABI, and specialization values structured rather than in string attrs.
- Add high-level math dialect ops only when they are expression-level and decomposable, such as `linalg.matmul` -> `scf.for + tensor.extract + arith.mul/add`.
- Record provenance and pass trace in metadata for auditability.
- Verify unique definitions, operand visibility, region/yield arity, types, terminators, and outputs after frontend lowering and transformation passes.
- Keep pure IR construction and lowering independent of GPU-driver or runtime initialization.

## Deliverables

When using this skill, produce at least:

- IR layer diagram.
- IR data model with value/block/op/type/effect fields.
- Dialect/opcode table.
- Lowering ownership table: which function or pass creates each layer.
- Extensibility section for new ops, passes, and backends.
- Non-goals and prohibited shortcuts, especially kernel-name dispatch and handwritten backend templates.

## Reference

Read `references/ir-layer-checklist.md` when creating a formal IR design document or reviewing an existing IR.
