import torch
from ntops_lab.testing.device import validate
from ntops_lab.kernels.linear.mm import run

OP_NAME = "mm"
IMPLEMENTATION_STATUS = "implemented_ninetoothed"

def make_inputs(m=32, n=32, k=32, device="cuda", dtype=torch.float16, generator=None):
    a = torch.randn((m, k), device=device, dtype=dtype, generator=generator)
    b = torch.randn((k, n), device=device, dtype=dtype, generator=generator)
    return a, b

def run_pytorch(*inputs):
    a, b = inputs
    return a @ b

def check(atol=1.0e-1, rtol=1.0e-1, *, device="cuda", seed=None, **params):
    validate(OP_NAME, make_inputs, run, run_pytorch, device=device, seed=seed, atol=atol, rtol=rtol, **params)
