import torch
from ntops_lab.testing.device import validate
from ntops_lab.kernels.pointwise.add import run

OP_NAME = "add"
IMPLEMENTATION_STATUS = "implemented_ninetoothed"
DEFAULT_NUMEL = 1048576

def make_inputs(numel=DEFAULT_NUMEL, device="cuda", dtype=torch.float32, generator=None):
    x = torch.randn((numel,), device=device, dtype=dtype, generator=generator)
    y = torch.randn((numel,), device=device, dtype=dtype, generator=generator) + 1.25
    return x, y

def run_pytorch(*inputs):
    x, y = inputs
    return x + y

def check(atol=1.0e-3, rtol=1.0e-3, *, device="cuda", seed=None, **params):
    validate(OP_NAME, make_inputs, run, run_pytorch, device=device, seed=seed, atol=atol, rtol=rtol, **params)
