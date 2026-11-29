"""Explicit device selection for the four portable validation specs."""

import json

import torch


class CudaAdapter:
    namespace = "cuda"

    def discover(self):
        return torch.cuda.device_count() if torch.cuda.is_available() else 0

    def resolve(self, device):
        count = self.discover()
        if count == 0:
            raise RuntimeError("CUDA runtime unavailable: no visible CUDA devices")
        device = torch.device(device)
        index = torch.cuda.current_device() if device.index is None else device.index
        if index >= count:
            raise RuntimeError(f"CUDA device index {index} unavailable ({count} visible)")
        return torch.device("cuda", index)

    def synchronize(self, device):
        torch.cuda.synchronize(device)

    def name(self, device):
        return torch.cuda.get_device_name(device)

    def generator(self, device, seed):
        if seed is None:
            return None
        return torch.Generator(device=device).manual_seed(seed)


ADAPTERS = {"cuda": CudaAdapter()}


def select_device(requested):
    namespace = str(requested).split(":", 1)[0]
    if namespace not in ADAPTERS:
        raise ValueError(f"No validation adapter for {requested!s}; configured: {sorted(ADAPTERS)}")
    adapter = ADAPTERS[namespace]
    return adapter, adapter.resolve(requested)


def validate(op, make_inputs, run, reference, *, device, seed, atol, rtol, **params):
    from ninetoothed.compiler.driver import resolve_target

    adapter, resolved = select_device(device)
    stage = "make_inputs"
    try:
        inputs = make_inputs(device=resolved, generator=adapter.generator(resolved, seed), **params)
        if any(t.device != resolved for t in inputs):
            raise AssertionError(f"inputs must be on {resolved}")
        stage = "kernel"
        actual = run(*inputs)
        adapter.synchronize(resolved)
        stage = "pytorch_reference"
        expected = reference(*inputs)
        adapter.synchronize(resolved)
        stage = "compare"
        if expected.device != resolved:
            raise AssertionError(f"reference must be on {resolved}")
        torch.testing.assert_close(actual, expected, atol=atol, rtol=rtol)
    except Exception as exc:
        raise RuntimeError(f"{op} on {resolved} failed during {stage}: {exc}") from exc
    delta = (actual.double() - expected.double()).abs()
    relative = delta / expected.double().abs().clamp_min(torch.finfo(torch.float64).tiny)
    record = dict(op=op, device=str(resolved), hardware=adapter.name(resolved),
                  backend=resolve_target(None).value, reference=reference.__module__ + ".run_pytorch",
                  shapes=[list(t.shape) for t in inputs], dtype=str(actual.dtype), seed=seed,
                  atol=atol, rtol=rtol, max_abs=delta.max().item() if delta.numel() else 0,
                  max_rel=relative.max().item() if delta.numel() else 0, passed=True)
    print(json.dumps(record))
