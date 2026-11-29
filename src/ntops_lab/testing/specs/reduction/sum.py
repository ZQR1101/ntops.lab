import torch
from ntops_lab.testing.device import validate
from ntops_lab.kernels.reduction.sum import run

DEFAULT_DIM = 32
DEFAULT_ROWS = 65536
OP_NAME = "sum"
IMPLEMENTATION_STATUS = "implemented_ninetoothed"

def make_inputs(rows=DEFAULT_ROWS, dim=DEFAULT_DIM, device="cuda", dtype=torch.float32, generator=None):
    x = torch.randn((rows, dim), device=device, dtype=dtype, generator=generator)
    return (x,)

def run_pytorch(*inputs):
    x, = inputs
    return x.sum(dim=1)

def check(atol=1.0e-3, rtol=1.0e-3, *, device="cuda", seed=None, **params):
    validate(OP_NAME, make_inputs, run, run_pytorch, device=device, seed=seed, atol=atol, rtol=rtol, **params)
