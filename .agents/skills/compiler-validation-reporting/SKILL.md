---
name: compiler-validation-reporting
description: Produce rigorous compiler validation reports with scope, methodology, pass traces, generated artifacts, correctness results, performance results, and residual risks. Use when the user asks for 中文测试报告, validation report, generated code comparison, lowering report, backend correctness report, or final compiler status report.
---

# Compiler Validation Reporting

Use this skill to turn compiler work into an auditable report.

## Required Report Structure

1. Conclusion: say exactly what is supported and what is not.
2. Scope: source language subset, IR path, target backends, operator suite, hardware/software environment.
3. Methodology: commands, worker count, capability probes, scripts, seeds, tolerances, baseline implementations.
4. Compiler path: frontend, IR layers, pass sequence, backend emission.
5. Evidence: IR snapshots, generated code paths, compile logs, runtime results.
6. Correctness: max error, relative error, pass/fail per case and backend.
7. Performance: timing table and interpretation when requested.
8. Gaps: unsupported ops, failed tests, incomplete optimizations, known risks.
9. Reproducibility: artifact paths, commit/branch, environment notes.

## Report Rules

- Use Chinese when the user requests Chinese reports.
- Prefer SSA textual IR for human-facing reports; JSON can be linked as machine metadata.
- Include generated code excerpts only when they support a claim.
- Put failures in the main body, not footnotes.
- Distinguish codegen success, compile success, and runtime correctness.
- Distinguish passed, compiler-failed, capability-skipped, environment-blocked, and not-run cases.
- Do not claim general support from one or two demos.

## Evidence Table

Use a table like:

| Case | IR features | Backend | Codegen | Compile | Correctness | Artifact |
| --- | --- | --- | --- | --- | --- | --- |

For performance:

| Case | Backend | Shape | dtype | ms median | baseline ms | speed ratio | notes |
| --- | --- | --- | --- | --- | --- | --- | --- |

## Reference

Read `references/report-template.md` when drafting a final validation report.
