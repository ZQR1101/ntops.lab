import importlib
import os

import pytest

torch = pytest.importorskip("torch")

from ntops_lab.testing.device import select_device


def test_unknown_namespace():
    with pytest.raises(ValueError, match="No validation adapter"):
        select_device("unsupported:0")


def test_missing_cuda(monkeypatch):
    monkeypatch.setattr(torch.cuda, "is_available", lambda: False)
    with pytest.raises(RuntimeError, match="no visible CUDA devices"):
        select_device("cuda")


def test_cuda_adapter_routes_to_selected_index(monkeypatch):
    monkeypatch.setattr(torch.cuda, "is_available", lambda: True)
    monkeypatch.setattr(torch.cuda, "device_count", lambda: 2)
    monkeypatch.setattr(torch.cuda, "current_device", lambda: 1)
    calls = []
    monkeypatch.setattr(torch.cuda, "synchronize", calls.append)
    adapter, device = select_device("cuda")
    assert device == torch.device("cuda:1")
    adapter.synchronize(device)
    assert calls == [device]
    with pytest.raises(RuntimeError, match="index 2 unavailable"):
        select_device("cuda:2")


@pytest.mark.skipif(os.getenv("NTOPS_RUN_OPERATOR_VALIDATION") != "1", reason="GPU validation is opt-in")
@pytest.mark.parametrize(("module", "shape"), [
    ("pointwise.add", {"numel": 257}),
    ("reduction.sum", {"rows": 17, "dim": 33}),
    ("linear.mm", {"m": 64, "n": 32, "k": 32}),
    ("fused.general.add_layer_norm_relu", {"rows": 17, "hidden": 32}),
])
def test_explicit_cuda_spec(module, shape):
    spec = importlib.import_module("ntops_lab.testing.specs." + module)
    spec.check(device="cuda:0", seed=20260917, dtype=torch.float32, **shape)
