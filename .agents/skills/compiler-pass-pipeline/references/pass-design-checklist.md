# Pass Design Checklist

Use this checklist before adding a new compiler pass.

## Pass Contract

- What IR layer does it consume?
- What IR layer does it produce?
- Is it semantics-preserving?
- Does it require a specific backend?
- Is that requirement a target-language constraint or a hardware-platform constraint?
- Does it require previous analysis metadata?
- Does it invalidate previous analysis?
- Can it be run more than once?

## Metadata

Record:

- pass name in trace
- configuration options
- analysis produced
- schedule or optimization policy produced
- reason for target-language and hardware-platform decisions
- hardware capability and candidate rejection reasons
- the concrete consumer of every option or metadata field

## Avoid

- Emitting target source inside an optimization pass.
- Dispatching on kernel names.
- Combining analysis, transform, and reporting in one pass.
- Making a backend pass silently run on other backends.
- Treating descriptive metadata as an optimization without changing IR, source, launch, or runtime behavior.
- Combining target-language lowering and device-specific legality in an untestable branch.
