# Backend Porting Matrix

Fill this out before implementing a new backend.

| Area | Questions |
| --- | --- |
| Language baseline | What valid portable subset can be generated without device-specific intrinsics? |
| Hardware platforms | Which architectures implement the language and which capabilities differ? |
| Invocation | How is code compiled and launched? |
| Memory | Does the backend use pointers, buffers, handles, or descriptors? |
| Parallelism | How are blocks, threads, lanes, or programs represented? |
| Shape params | Are symbolic dimensions runtime ints or compile-time constants? |
| Types | What scalar, index, pointer, and vector types exist? |
| Math | Which intrinsics are available and what are their precision tradeoffs? |
| Control flow | Are loops/ifs normal syntax or restricted IR nodes? |
| Reductions | Is there a native reduction primitive or should loops be emitted? |
| Tensorization | Is there MMA/tensor-core/tensorize support? |
| Packaging | What source suffix, metadata, and entrypoint are needed? |
| Materialization | Which compiler, binary format, ABI, stream model, and reload API are used? |
| Cache identity | Which language, toolchain, architecture, and launch fields affect executability? |

## First Tests

- Generate code from one elementwise expression.
- Generate code from one multi-dimensional indexed store.
- Generate code from one loop-carried reduction.
- Compile generated code.
- Compare output against a reference implementation.
- Repeat language emission with simulated hardware capabilities.
- Reload a built artifact in a fresh process on a compatible device.
