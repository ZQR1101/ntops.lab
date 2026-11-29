"""Check every experimental Sum tile against matched PyTorch inputs."""

import itertools
import json
import platform
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import ninetoothed
import torch
import triton

from ntops_lab.kernels.reduction.sum import run_tiled


def main():
    torch.manual_seed(20260917)
    results = []
    shapes = [(1, 1), (3, 7), (17, 33), (257, 257), (65536, 32), (2048, 128)]
    for (rows, width), dtype in itertools.product(shapes, (torch.float32, torch.float16, torch.bfloat16)):
        contiguous = torch.randn((rows, width), device="cuda", dtype=dtype)
        transposed = torch.randn((width, rows), device="cuda", dtype=dtype).T
        special = torch.zeros_like(contiguous)
        special[0, 0] = float("inf")
        special[-1, -1] = float("nan")
        for layout, x in (("contiguous", contiguous), ("transposed", transposed), ("nonfinite", special)):
            expected = x.sum(1)
            for tile in (1, 2, 4, 8):
                result = dict(shape=list(x.shape), stride=list(x.stride()), layout=layout,
                              dtype=str(dtype), tile=tile, atol=0.001, rtol=0.001)
                try:
                    actual = run_tiled(x, tile)
                    torch.cuda.synchronize()
                    finite = torch.isfinite(expected) & torch.isfinite(actual)
                    reference = expected[finite].double()
                    error = (actual[finite].double() - reference).abs()
                    nonzero = reference != 0
                    relative = error[nonzero] / reference[nonzero].abs()
                    result.update(max_abs=error.max().item() if error.numel() else None,
                                  max_rel=relative.max().item() if relative.numel() else None)
                    torch.testing.assert_close(actual, expected, atol=0.001, rtol=0.001, equal_nan=True)
                    result["passed"] = True
                except Exception as exc:
                    result.update(passed=False, error=str(exc))
                results.append(result)
    record = dict(
        git=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        date=datetime.now().astimezone().isoformat(), command=sys.argv,
        driver=subprocess.check_output(["nvidia-smi", "--query-gpu=driver_version", "--format=csv,noheader"], text=True).strip(),
        gpu=torch.cuda.get_device_name(), os=platform.platform(), python=platform.python_version(),
        torch=str(torch.__version__), triton=triton.__version__, cuda=torch.version.cuda,
        compiler_git=subprocess.check_output(
            ["git", "-C", str(Path(ninetoothed.__file__).parent), "rev-parse", "HEAD"],
            text=True,
        ).strip(),
        host_compiler=subprocess.check_output(["cc", "--version"], text=True).splitlines()[0],
        backend="triton", seed=20260917, results=results,
    )
    Path(sys.argv[1]).write_text(json.dumps(record, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
