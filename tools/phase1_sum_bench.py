"""Pair the original Sum, multi-row candidates and PyTorch on a real CUDA GPU."""

import argparse
import json
import os
import platform
import random
import re
import shlex
import statistics
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from functools import partial
from pathlib import Path
from unittest.mock import patch


CASES = [(3, 7, "float32"), (257, 33, "float32"), (2048, 128, "float32"),
         (65536, 32, "float32"), (2048, 128, "float16"), (2048, 128, "bfloat16")]
SEED = 20260917
REPLAYS = 31
GRAPH_CALLS = 32


def stats(values):
    return {
        "p50": statistics.median(values),
        "p95": statistics.quantiles(values, n=100, method="inclusive")[94],
        "sd": statistics.stdev(values),
    }


def git_head(directory):
    return subprocess.check_output(["git", "-C", str(directory), "rev-parse", "HEAD"],
                                   text=True).strip()


def device_snapshot():
    fields = "name,driver_version,pstate,temperature.gpu,power.draw,clocks.sm,utilization.gpu"
    return subprocess.check_output(
        ["nvidia-smi", "--query-gpu=" + fields, "--format=csv"], text=True
    ).strip()


def measure_case(torch, functions, case, repeat, compile_ms):
    from triton.compiler.compiler import CompiledKernel
    from triton.runtime.jit import JITFunction

    rows, width, dtype = case
    torch.manual_seed(SEED)
    x = torch.randn((rows, width), dtype=getattr(torch, dtype), device="cuda")
    expected = x.sum(1)
    torch.cuda.synchronize()
    record = {"shape": [rows, width], "dtype": dtype, "atol": 0.001, "rtol": 0.001,
              "first_call_ms": {}, "compile_ms": {}, "max_abs": {}, "max_rel": {}, "launch": {}}
    launches = []
    grids = []
    jit_run = JITFunction.run
    launch_metadata = CompiledKernel.launch_metadata

    def inspect_grid(binary, grid, stream, *args):
        grids.append(list(grid))
        return launch_metadata(binary, grid, stream, *args)

    def inspect_launch(jit, *args, **kwargs):
        binary = jit_run(jit, *args, **kwargs)
        if binary is not None and not kwargs.get("warmup"):
            launches.append(dict(name=binary.name, warps=binary.metadata.num_warps,
                                 registers=binary.n_regs, spills=binary.n_spills,
                                 shared_bytes=binary.metadata.shared,
                                 loads=sorted(set(re.findall(r"\bld\.global[.\w]+", binary.asm["ptx"])))))
        return binary

    for name, fn in functions.items():
        start_compile = len(compile_ms)
        launches.clear()
        grids.clear()
        with patch.object(JITFunction, "run", inspect_launch), patch.object(
            CompiledKernel, "launch_metadata", inspect_grid
        ):
            t0 = time.perf_counter_ns()
            actual = fn(x)
            torch.cuda.synchronize()
            record["first_call_ms"][name] = (time.perf_counter_ns() - t0) / 1e6
        if launches:
            record["launch"][name] = dict(**launches[-1], grid=grids[-1])
        record["compile_ms"][name] = compile_ms[start_compile:]
        error = (actual.double() - expected.double()).abs()
        record["max_abs"][name] = error.max().item()
        denominator = expected.double().abs().clamp_min(torch.finfo(torch.float64).tiny)
        record["max_rel"][name] = (error / denominator).max().item()
        try:
            torch.testing.assert_close(actual, expected, atol=0.001, rtol=0.001)
        except AssertionError as exc:
            record.setdefault("errors", {})[name] = str(exc)

    functions = {name: fn for name, fn in functions.items()
                 if name not in record.get("errors", {})}
    graphs = {}
    for name, fn in functions.items():
        for _ in range(10):
            fn(x)
        torch.cuda.synchronize()
        graph = torch.cuda.CUDAGraph()
        with torch.cuda.graph(graph):
            for _ in range(GRAPH_CALLS):
                fn(x)
        graphs[name] = graph
        graph.replay()
        torch.cuda.synchronize()

    data = {metric: {name: [] for name in functions} for metric in ["wall_us", "device_us"]}
    order_rng = random.Random(SEED + repeat)
    start_event = torch.cuda.Event(enable_timing=True)
    end_event = torch.cuda.Event(enable_timing=True)
    for _ in range(REPLAYS):
        order = list(functions)
        order_rng.shuffle(order)
        for name in order:
            t0 = time.perf_counter_ns()
            functions[name](x)
            torch.cuda.synchronize()
            data["wall_us"][name].append((time.perf_counter_ns() - t0) / 1000)
            start_event.record()
            graphs[name].replay()
            end_event.record()
            end_event.synchronize()
            data["device_us"][name].append(start_event.elapsed_time(end_event) * 1000 / GRAPH_CALLS)
    record.update(data)
    record["stats"] = {metric: {name: stats(v) for name, v in groups.items()}
                       for metric, groups in data.items()}
    logical_bytes = (rows * width + rows) * x.element_size()
    record["logical_gb_per_second"] = {
        name: logical_bytes / summary["p50"] / 1000
        for name, summary in record["stats"]["device_us"].items()
    }
    return record


def measure(args):
    import ninetoothed
    import torch
    import triton
    from ninetoothed.compiler.driver import DEFAULT_COMPILER

    source = Path(__file__).resolve().parents[1]
    record = {
        "git": git_head(source), "compiler_git": git_head(Path(ninetoothed.__file__).parent),
        "time": datetime.now().astimezone().isoformat(), "python": platform.python_version(),
        "os": platform.platform(), "torch": str(torch.__version__), "cuda": torch.version.cuda,
        "triton": triton.__version__, "gpu_start": device_snapshot(), "seed": SEED,
        "host_compiler": subprocess.check_output(["cc", "--version"], text=True).splitlines()[0],
        "command": shlex.join([sys.executable, *sys.argv]), "repeat": args.repeat,
        "backend": os.getenv("NINETOOTHED_BACKEND", "triton"), "replays": REPLAYS,
        "graph_calls": GRAPH_CALLS, "shapes": [],
    }
    compile_ms = []
    original_compile = DEFAULT_COMPILER.compile

    def timed_compile(request):
        start = time.perf_counter_ns()
        result = original_compile(request)
        compile_ms.append((time.perf_counter_ns() - start) / 1e6)
        return result

    with patch.object(DEFAULT_COMPILER, "compile", timed_compile):
        from ntops_lab.kernels.reduction import sum as kernel

        if source not in Path(kernel.__file__).resolve().parents:
            raise RuntimeError("Set PYTHONPATH to this checkout's src directory")
        record["import_compile_ms"] = compile_ms.copy()
        functions = {"baseline": kernel.run}
        for tile in args.tiles:
            functions[str(tile)] = partial(kernel.run_tiled, rows_per_program=tile)
        functions["torch"] = lambda x: x.sum(dim=1)
        cases = CASES[args.repeat % len(CASES):] + CASES[:args.repeat % len(CASES)]
        for case in cases:
            record["shapes"].append(measure_case(torch, functions, case, args.repeat, compile_ms))
            args.output.write_text(json.dumps(record, indent=2) + "\n")
    record["gpu_end"] = device_snapshot()
    args.output.write_text(json.dumps(record, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--repeat", type=int, required=True)
    parser.add_argument("--tiles", nargs="+", type=int, choices=[2, 4, 8], default=[2, 4, 8])
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="nt-phase1-sum-") as cache:
        os.environ["NINETOOTHED_CACHE_DIR"] = cache
        os.environ["TRITON_CACHE_DIR"] = str(Path(cache) / "triton")
        measure(args)


if __name__ == "__main__":
    main()
