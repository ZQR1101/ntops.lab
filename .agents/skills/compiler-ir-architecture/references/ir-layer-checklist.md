# IR Layer Checklist

Use this checklist when designing or reviewing a compiler IR.

## Required Questions

- What source syntax constructs enter the compiler?
- What target languages or machines must be supported?
- Which layer first represents dataflow?
- Which layer first represents side effects?
- Which layer first represents control flow?
- Which layer first introduces schedule decisions?
- Which layer first introduces backend-specific concepts?
- Which layer separates target-language behavior from hardware-platform specialization?
- Which layer is used for final source emission?
- Which layer owns layout maps and launch ABI?
- Where does verification run, and what invariants does it enforce?

## Red Flags

- An IR node represents a whole kernel such as attention, softmax, or layernorm and is directly emitted to backend code.
- Backend files contain `lower_matmul`, `lower_flash_attention`, or similar kernel-template dispatch on operation identity.
- The final emitter reads original source text instead of IR.
- Shape/index logic is reconstructed from string snippets.
- Launch signatures, grid expressions, or specialization keys are reconstructed from generated source.
- There is no pass trace or artifact metadata showing how lowering occurred.
- Pure lowering imports or initializes a GPU runtime.

## Good Signs

- Complex kernels decompose into loops, memory ops, scalar math, tensor extracts, and reductions.
- Backend differences are isolated in target spelling, intrinsic selection, schedule policy, or target-specific passes.
- Every IR layer can be printed in a readable text form.
- Layout and launch information is structured and independently verifiable.
- Tests compare both generated code shape and runtime correctness.
