import torch
from ntops_lab.testing.device import validate
from ntops_lab.kernels.fused.general.add_layer_norm_relu import run

EPS = 1.0e-5
DEFAULT_HIDDEN = 32
TEST_HIDDENS = (32, 64)
ROWS = 2048
HAS_RESIDUAL = True
OP_NAME = "add_layer_norm_relu"
IMPLEMENTATION_STATUS = "implemented_ninetoothed"

def make_inputs(device="cuda", dtype=torch.float32, hidden=DEFAULT_HIDDEN, rows=ROWS, generator=None):
    x = torch.randn((rows, hidden), device=device, dtype=dtype, generator=generator) * 0.5
    gamma = torch.randn((hidden,), device=device, dtype=dtype, generator=generator) * 0.5
    beta = torch.randn((hidden,), device=device, dtype=dtype, generator=generator) * 0.5
    if HAS_RESIDUAL:
        residual = torch.randn((rows, hidden), device=device, dtype=dtype, generator=generator) * 0.5
        return x, residual, gamma, beta
    return x, gamma, beta

def run_pytorch(*inputs):
    x, residual, gamma, beta = inputs
    value = torch.nn.functional.layer_norm(x + residual, (x.shape[1],), gamma, beta, EPS)
    return torch.relu(value)

def check(atol=1.0e-4, rtol=1.0e-4, *, device="cuda", seed=None, **params):
    hidden = params.pop("hidden", None)
    for width in TEST_HIDDENS if hidden is None else (hidden,):
        validate(OP_NAME, make_inputs, run, run_pytorch, device=device, seed=seed, atol=atol, rtol=rtol, hidden=width, **params)
