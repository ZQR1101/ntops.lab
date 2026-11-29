from functools import cache

import torch
import ninetoothed
import ninetoothed.language as ntl
from ninetoothed import Tensor
from ninetoothed.compiler.driver import resolve_target
from ninetoothed.compiler.passes import default_spec

BLOCK_M = 1

def arrangement(x, out):
    return x.tile((BLOCK_M, -1)), out.tile((BLOCK_M,))

def application(x, out):
    out = ntl.sum(x, axis=1)

def multirow_application(x, out):
    out = ntl.sum(x.to(ntl.float32), axis=1)

kernel = ninetoothed.make(arrangement, application, (Tensor(2), Tensor(1)), kernel_name="ntops_lab_sum")

def run(*inputs):
    x, = inputs
    out = torch.empty((x.shape[0],), device=x.device, dtype=x.dtype)
    kernel(x, out)
    return out

@cache
def _multirow_kernel(rows_per_program, rows, width):
    block_width = 1 << (width - 1).bit_length()
    def tile_rows(x, out):
        return x.tile((rows_per_program, block_width)), out.tile((rows_per_program,))

    backend = resolve_target(None)
    passes = default_spec(backend.value).passes
    insertion = passes.index("ssa.select_schedule") + 1
    pipeline = (*passes[:insertion], "ssa.group_reduction_rows", *passes[insertion:])
    return ninetoothed.make(
        tile_rows, multirow_application, (Tensor(shape=(rows, width)), Tensor(shape=(rows,))),
        kernel_name=f"ntops_lab_sum_rows_{rows_per_program}",
        pipeline=pipeline,
    )

def run_tiled(x, rows_per_program):
    """Experiment with independent rows per program using the original sum."""
    if rows_per_program == 1:
        return run(x)
    if rows_per_program not in (2, 4, 8):
        raise ValueError("rows_per_program must be one of 1, 2, 4, 8")
    if x.dtype not in (torch.float16, torch.bfloat16, torch.float32):
        raise ValueError("multi-row sum requires float16, bfloat16 or float32 input")
    out = torch.empty((x.shape[0],), device=x.device, dtype=x.dtype)
    if 0 in x.shape:
        return run(x)
    _multirow_kernel(rows_per_program, *x.shape)(x, out)
    return out
