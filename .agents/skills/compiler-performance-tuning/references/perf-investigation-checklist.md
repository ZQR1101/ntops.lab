# Performance Investigation Checklist

## Before Timing

- Correctness passes against reference.
- Generated source is saved.
- IR pass trace is saved.
- Device, driver, compiler, and library versions are recorded.
- Warmup is separated from measured iterations.
- Baseline and candidate use isolated caches and equivalent process state.
- The measured GPU has no unrelated active process.

## During Timing

- Synchronize before and after measurement.
- Record median and spread.
- Record compile time separately.
- Run multiple shapes and at least one non-power-of-two shape.
- Use A/B/A ordering or repeated interleaved rounds to detect drift.
- Use enough repetitions or accumulated duration to avoid timer quantization.

## Analysis

- Compare memory traffic.
- Inspect index arithmetic count.
- Inspect number of loads/stores.
- Identify loop nesting and reduction strategy.
- Check occupancy/block size/thread mapping.
- Decide whether the gap belongs to IR, schedule, emitter, or backend compiler.
- Compare final SSA, layout/index expressions, launch plan, and generated source before changing code.
- Re-run the complete declared performance matrix after the minimal fix.

## Reporting

- List every shape/dtype point promised by the PR or benchmark plan.
- Report median, spread, baseline, ratio, correctness, and environment.
- Separate compile time, first-call tuning time, and steady-state runtime.
- Mark blocked or invalid measurements instead of replacing them with favorable subsets.
