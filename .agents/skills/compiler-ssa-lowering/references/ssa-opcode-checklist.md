# SSA Opcode Checklist

Use this list to keep frontend lowering fine-grained.

## Minimum Dialects

- `arith.*`: scalar and tensor element arithmetic.
- `cmp.*`: comparisons.
- `math.*`: scalar/tensor math intrinsics.
- `tensor.*`: views, extracts, casts, fills.
- `shape.*` or `index.*`: shape dimensions, offsets, strides.
- `reduce.*`: reductions with explicit axis metadata.
- `scf.*`: structured control flow.
- `mem.*`: stores, atomics, data pointers, allocations.
- Optional `linalg.*`: decomposable linear algebra primitives.

## Review Checklist

- Does every result have a type?
- Does every operand refer to an input, block arg, or previous result?
- Are memory writes modeled as effects?
- Are regions closed over explicit operands or block args?
- Can the IR be rendered as text without JSON?
- Can every high-level opcode either be emitted generically or decomposed by a pass?
