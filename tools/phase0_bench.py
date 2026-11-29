"""Run one fixed CUDA benchmark in a fresh Python process and private cache."""

import argparse
import importlib
import json
import os
import statistics
import tempfile
import time
from pathlib import Path
from unittest.mock import patch


CASES = {
    "add": ("pointwise.add", {"numel": 1048576}, 1e-3),
    "sum": ("reduction.sum", {"rows": 65536, "dim": 32}, 1e-3),
    "mm": ("linear.mm", {"m": 32, "n": 32, "k": 32}, 0.1),
    "add_layer_norm_relu": ("fused.general.add_layer_norm_relu", {"hidden": 32}, 1e-4),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=CASES)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="nt-bench-") as directory:
        os.environ["NINETOOTHED_CACHE_DIR"] = directory
        os.environ["TRITON_CACHE_DIR"] = str(Path(directory) / "triton")
        result = measure(args.case)
        args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf8")


def measure(case):
    import torch
    import triton
    from ninetoothed.compiler.driver import DEFAULT_COMPILER

    module, shape, tolerance = CASES[case]
    torch.manual_seed(20260917)
    torch.cuda.init()
    torch.cuda.synchronize()
    compile_samples = []
    compile_original = DEFAULT_COMPILER.compile

    def timed_compile(request):
        start = time.perf_counter_ns()
        result = compile_original(request)
        compile_samples.append((time.perf_counter_ns() - start) / 1e6)
        return result

    with patch.object(DEFAULT_COMPILER, "compile", timed_compile):
        spec = importlib.import_module("ntops_lab.testing.specs." + module)
        inputs = spec.make_inputs(**shape)
        torch.cuda.synchronize()
        start = time.perf_counter_ns()
        actual = spec.run(*inputs)
        torch.cuda.synchronize()
        first_ms = (time.perf_counter_ns() - start) / 1e6

    expected = spec.run_pytorch(*inputs)
    torch.testing.assert_close(actual, expected, atol=tolerance, rtol=tolerance)
    results = {"ntops": [], "torch": []}
    functions = {"ntops": spec.run, "torch": spec.run_pytorch}
    for function in functions.values():
        for _ in range(10):
            function(*inputs)
    torch.cuda.synchronize()
    for index in range(31):
        order = list(functions) if index % 2 == 0 else list(reversed(functions))
        for name in order:
            start = time.perf_counter_ns()
            functions[name](*inputs)
            torch.cuda.synchronize()
            results[name].append((time.perf_counter_ns() - start) / 1e3)
    graph_us = {}
    for name, function in functions.items():
        graph = torch.cuda.CUDAGraph()
        try:
            with torch.cuda.graph(graph):
                for _ in range(32):
                    function(*inputs)
        except RuntimeError as exc:
            graph_us[name] = {"unsupported": str(exc)}
            continue
        samples = []
        for _ in range(31):
            start_event = torch.cuda.Event(enable_timing=True)
            end_event = torch.cuda.Event(enable_timing=True)
            start_event.record()
            graph.replay()
            end_event.record()
            end_event.synchronize()
            samples.append(start_event.elapsed_time(end_event) * 1000 / 32)
        graph_us[name] = samples
    return {
        "case": case, "seed": 20260917, "gpu": torch.cuda.get_device_name(),
        "torch": str(torch.__version__), "cuda": torch.version.cuda,
        "triton": triton.__version__, "shape": [list(x.shape) for x in inputs],
        "dtype": str(inputs[0].dtype), "atol_rtol": tolerance,
        "nt_compiler_compile_ms": compile_samples, "first_run_ms": first_ms,
        "steady_sync_wall_us": results,
        "steady_graph_device_us": graph_us,
        "medians_us": {name: statistics.median(v) for name, v in results.items()},
    }


if __name__ == "__main__":
    main()
