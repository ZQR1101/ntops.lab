---
name: compiler-lowering-audit
description: Audit whether compiler lowering is genuinely generic and evidence-based. Use when the user asks for lowering报告, IR trace, proof that codegen is not hardcoded, template-specialization audit, pass-by-pass lowering analysis, or examples showing each IR stage and generated backend code.
---

# Compiler Lowering Audit

Use this skill to produce evidence that a compiler path lowers from source to IR to backend code, rather than selecting handwritten kernels.

## Audit Workflow

1. Pick representative inputs that stress different compiler features.
2. Capture source, initial IR, every pass output, final IR, generated source, compile logs, and runtime comparison.
3. Search backend code for forbidden template dispatch.
4. Confirm pass trace and artifact metadata match the observed flow.
5. Explain final source generation from IR effects and def-use chains.
6. Trace public `lower`, JIT, make, AOT, and build entrypoints to the same compiler path where claimed.
7. Identify modules, options, candidates, or metadata that exist but have no production consumer.
8. Report failures honestly with missing opcode/pass/backend/runtime support.

## Evidence To Collect

- Source program.
- Textual IR snapshots, not only JSON.
- Pass sequence and responsible functions.
- Backend artifact file paths.
- Generated source snippets for each backend.
- Compile status.
- Correctness comparison against a trusted reference.
- Performance numbers where relevant.
- Public entrypoint and materializer call path.
- Consumer for each schedule, backend option, and launch field.

## Forbidden Patterns

Search for:

```text
lower_matmul
lower_flash
lower_attention
lower_reduction
detect_*_kernel
if kernel.name
source_passthrough
existing_triton_source
legacy_codegen
generation_fallback
```

Do not treat every occurrence as a bug automatically; test files and documentation may mention them. But production backend source should not rely on these patterns for generic lowering.

## Report Shape

Lead with a conclusion:

- "Generic lowering confirmed for these cases"
- "Partially generic; gaps are ..."
- "Not generic; backend still dispatches on ..."

Then include:

- pipeline diagram
- pass-by-pass IR table
- source emission explanation
- public API and runtime integration evidence
- generated code comparison
- validation summary
- residual risks

## Reference

Read `references/audit-checklist.md` when producing a formal audit report.
