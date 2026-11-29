---
name: compiler-ssa-lowering
description: Implement or review syntax-directed lowering from a frontend language, DSL, Python AST, or operator API into fine-grained SSA-style compiler IR. Use when the user asks for SSA lowering, frontend lowering, AST到IR, source-to-IR, def-use IR, or replacing template-based lowering with compiler-style lowering.
---

# Compiler SSA Lowering

Use this skill when building the first real compiler boundary: source syntax becomes a typed, inspectable SSA program.

## Workflow

1. Read the frontend language constructs actually used by the project.
2. Build or locate the source parser: Python AST, custom parser, MLIR parser, or existing DSL AST.
3. Lower syntax by construct, not by whole operator name.
4. Emit SSA values for pure computations and explicit effect ops for writes/atomics.
5. Represent loops and conditionals with blocks/regions.
6. Preserve source provenance in attrs, but never rely on source text as backend fallback.
7. Add tests that render SSA text for representative frontend snippets.

## Construct Mapping

Use a table like this:

| Source construct | SSA form |
| --- | --- |
| literal | `arith.constant` |
| `a + b`, `a * b` | `arith.add`, `arith.mul` |
| comparison | `cmp.lt`, `cmp.eq`, etc. |
| ternary/select | `select.where` |
| tensor indexing | `tensor.extract` or view op |
| assignment to output | `mem.store` |
| `for range(...)` | `scf.for` with region |
| `if` | `scf.if` with then/else regions |
| reduction | `reduce.sum`, `reduce.max`, `reduce.min` |
| math functions | `math.exp`, `math.sqrt`, etc. |
| matrix expression | decomposable `linalg.matmul` or immediately expanded loops |

## Implementation Rules

- Maintain an environment from source names to current SSA values.
- Assign each temporary exactly once.
- For variables updated inside loops, use loop-carried values and `scf.yield`.
- For output writes, mark the destination as an output and emit `mem.store`.
- For helper functions, inline user helpers before lowering when practical.
- Reject unsupported syntax loudly with actionable errors.
- Keep legacy structured IR only as a compatibility input, not the main lowering path.

## Validation

For each new lowering feature, test:

- Rendered SSA contains expected generic opcodes.
- Unsupported syntax raises a clear lowering error.
- No backend source is read during frontend lowering.
- Complex examples lower into generic loops/regions rather than named-kernel IR.

## Reference

Read `references/ssa-opcode-checklist.md` when adding or auditing frontend-to-SSA opcode support.
