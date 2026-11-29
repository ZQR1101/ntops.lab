# Capability Test Checklist

## Collection

- Optional backend packages are imported lazily.
- Missing CUDA, Triton, TileLang, or vendor runtimes do not break unrelated collection.
- Capability probes have bounded runtime and clear failure modes.
- Pure lowering tests do not initialize a GPU driver.

## Layer Coverage

- Frontend syntax and diagnostics.
- SSA/Layout/Launch construction and verification.
- Common pass transformations.
- Target-language opcode and control-flow emission.
- Hardware-platform legality, schedule, and intrinsic selection.
- Toolchain invocation and diagnostics.
- Runtime correctness, stream, device, empty input, and reload.
- Performance in a separately controlled environment.

## Marker Quality

- Marker names identify the exact capability.
- Skip reasons identify what is missing.
- Architecture tests can inject or mock a capability without requiring that device.
- A real-device test confirms the injected-capability model where possible.
- Unsupported features fail closed rather than silently selecting a different backend.

## Parallel Safety

- Cache names include content and target identity.
- Writes are atomic and locked per key.
- Tests do not share mutable global device handles.
- Temporary paths are unique per worker.
- Multi-GPU tests bind the intended device and stream explicitly.

## Reporting

- Record exact commands and worker count.
- Record package, compiler, toolkit, driver, and device versions.
- Separate passed, failed, skipped, blocked, and not-run counts.
- Preserve the first actionable environment error instead of repeating it.
