#!/usr/bin/env python3
"""Report NineToothed repository, toolchain, and backend capabilities."""

import argparse
import importlib.metadata
import importlib.util
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


PACKAGE_NAMES = {
    "ninetoothed": "ninetoothed",
    "torch": "torch",
    "triton": "triton",
    "tilelang": "tilelang",
    "pytest": "pytest",
    "pytest-xdist": "pytest-xdist",
    "ruff": "ruff",
    "jupytext": "jupytext",
}

MODULE_NAMES = {
    "ninetoothed": "ninetoothed",
    "torch": "torch",
    "triton": "triton",
    "tilelang": "tilelang",
    "pytest": "pytest",
    "pytest-xdist": "xdist",
    "ruff": "ruff",
    "jupytext": "jupytext",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--workspace",
        type=Path,
        default=Path.home() / "ntbackend",
        help="workspace containing ninetoothed and optionally ntops.lab",
    )
    parser.add_argument(
        "--probe-runtime",
        action="store_true",
        help="import Torch and query the active CUDA device",
    )
    parser.add_argument(
        "--python",
        type=Path,
        help="Python environment to inspect instead of <workspace>/.venv",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="emit machine-readable JSON",
    )

    return parser.parse_args()


def run_capture(command: list[str], *, cwd: Path | None = None) -> dict[str, Any]:
    try:
        completed = subprocess.run(
            command,
            cwd=cwd,
            check=False,
            capture_output=True,
            text=True,
            timeout=15,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        return {"ok": False, "error": str(error)}

    return {
        "ok": completed.returncode == 0,
        "returncode": completed.returncode,
        "stdout": completed.stdout.strip(),
        "stderr": completed.stderr.strip(),
    }


def virtualenv_python(workspace: Path) -> Path:
    if os.name == "nt":
        return workspace / ".venv" / "Scripts" / "python.exe"

    return workspace / ".venv" / "bin" / "python"


def package_versions(python: Path) -> dict[str, str | None]:
    if python.exists() and python.resolve() != Path(sys.executable).resolve():
        code = (
            "import importlib.metadata as m, importlib.util, json\n"
            f"names={json.dumps(PACKAGE_NAMES)}\n"
            f"modules={json.dumps(MODULE_NAMES)}\n"
            "versions={}\n"
            "for key, name in names.items():\n"
            "    try:\n"
            "        versions[key]=m.version(name)\n"
            "    except m.PackageNotFoundError:\n"
            '        versions[key]=("importable" if '
            "importlib.util.find_spec(modules[key]) else None)\n"
            "print(json.dumps(versions))\n"
        )
        result = run_capture([str(python), "-c", code])

        if result["ok"]:
            return json.loads(result["stdout"])

    versions: dict[str, str | None] = {}

    for label, distribution in PACKAGE_NAMES.items():
        try:
            versions[label] = importlib.metadata.version(distribution)
        except importlib.metadata.PackageNotFoundError:
            module = MODULE_NAMES[label]
            versions[label] = "importable" if importlib.util.find_spec(module) else None

    return versions


def repository_status(path: Path) -> dict[str, Any]:
    if not (path / ".git").exists():
        return {"present": False, "path": str(path)}

    branch = run_capture(["git", "branch", "--show-current"], cwd=path)
    commit = run_capture(["git", "rev-parse", "--short=12", "HEAD"], cwd=path)
    status = run_capture(["git", "status", "--porcelain"], cwd=path)
    remote = run_capture(["git", "remote", "get-url", "origin"], cwd=path)
    remote_url = remote.get("stdout", "")

    return {
        "present": True,
        "path": str(path),
        "branch": branch.get("stdout"),
        "commit": commit.get("stdout"),
        "dirty": bool(status.get("stdout")),
        "origin": remote_url,
        "origin_uses_ssh": remote_url.startswith("git@")
        or remote_url.startswith("ssh://"),
    }


def find_nvcc() -> str | None:
    candidates = [shutil.which("nvcc")]
    cuda_home = os.environ.get("CUDA_HOME") or os.environ.get("CUDA_PATH")

    if cuda_home:
        candidates.append(str(Path(cuda_home) / "bin" / "nvcc"))

    candidates.append("/usr/local/cuda/bin/nvcc")

    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return candidate

    return None


def cuda_toolchain() -> dict[str, Any]:
    nvcc = find_nvcc()
    nvidia_smi = shutil.which("nvidia-smi")
    result: dict[str, Any] = {
        "nvcc": nvcc,
        "nvidia_smi": nvidia_smi,
    }

    if nvcc:
        version = run_capture([nvcc, "--version"])
        result["nvcc_version"] = version.get("stdout") or version.get("stderr")

    if nvidia_smi:
        query = run_capture(
            [
                nvidia_smi,
                "--query-gpu=name,compute_cap,driver_version",
                "--format=csv,noheader",
            ]
        )
        result["gpus"] = query.get("stdout") if query["ok"] else None

    return result


def runtime_probe(python: Path) -> dict[str, Any]:
    code = """
import json

result = {}
try:
    import torch
    result["torch"] = torch.__version__
    result["cuda_available"] = torch.cuda.is_available()
    result["device_count"] = torch.cuda.device_count()
    if result["cuda_available"]:
        device = torch.cuda.current_device()
        result["current_device"] = device
        result["device_name"] = torch.cuda.get_device_name(device)
        result["capability"] = list(torch.cuda.get_device_capability(device))
except Exception as error:
    result["error"] = f"{type(error).__name__}: {error}"
print(json.dumps(result))
"""
    result = run_capture([str(python), "-c", code])

    if not result["ok"]:
        return {"error": result.get("stderr") or result.get("error")}

    return json.loads(result["stdout"])


def capabilities(
    versions: dict[str, str | None],
    toolchain: dict[str, Any],
    runtime: dict[str, Any] | None,
) -> dict[str, dict[str, Any]]:
    cuda_runtime = bool(runtime and runtime.get("cuda_available"))

    return {
        "frontend_ir": {"available": versions["ninetoothed"] is not None},
        "parallel_pytest": {"available": versions["pytest-xdist"] is not None},
        "triton_emit": {"available": versions["triton"] is not None},
        "triton_run": {
            "available": versions["triton"] is not None and cuda_runtime,
        },
        "cuda_build": {"available": toolchain["nvcc"] is not None},
        "cuda_run": {
            "available": toolchain["nvcc"] is not None and cuda_runtime,
        },
        "tilelang_build": {"available": versions["tilelang"] is not None},
        "tilelang_run": {
            "available": versions["tilelang"] is not None and cuda_runtime,
        },
    }


def print_text(report: dict[str, Any]) -> None:
    print("NineToothed development doctor")
    print(f"Workspace: {report['workspace']}")
    print(f"Host: {report['host']['platform']}")
    print(f"Python: {report['host']['python']}")

    print("\nRepositories")
    for name, status in report["repositories"].items():
        if not status["present"]:
            print(f"- {name}: MISSING ({status['path']})")
            continue

        dirty = "dirty" if status["dirty"] else "clean"
        print(
            f"- {name}: {status['branch']}@{status['commit']} ({dirty}), "
            f"origin={status['origin']}"
        )

    print("\nPackages")
    for name, version in report["packages"].items():
        print(f"- {name}: {version or 'missing'}")

    print("\nCapabilities")
    for name, capability in report["capabilities"].items():
        state = "YES" if capability["available"] else "NO"
        print(f"- {name}: {state}")

    if report.get("runtime") is None:
        print("\nRuntime was not imported; use --probe-runtime for GPU checks.")

    print("\nRecommended next command")
    if report["capabilities"]["parallel_pytest"]["available"]:
        print("python -m pytest -n 16")
    else:
        print("Install requirements.txt to enable the project test workflow.")


def main() -> int:
    args = parse_args()
    workspace = args.workspace.expanduser().resolve()
    python = (
        args.python.expanduser().resolve()
        if args.python is not None
        else virtualenv_python(workspace)
    )

    if not python.exists():
        python = Path(sys.executable)

    versions = package_versions(python)
    toolchain = cuda_toolchain()
    runtime = runtime_probe(python) if args.probe_runtime else None

    if runtime and runtime.get("torch") and versions["torch"] is None:
        versions["torch"] = runtime["torch"]

    selected_python_version = run_capture(
        [str(python), "-c", "import platform; print(platform.python_version())"]
    )

    report = {
        "workspace": str(workspace),
        "host": {
            "platform": platform.platform(),
            "machine": platform.machine(),
            "python": str(python),
            "python_version": selected_python_version.get("stdout"),
        },
        "repositories": {
            "ninetoothed": repository_status(workspace / "ninetoothed"),
            "ntops.lab": repository_status(workspace / "ntops.lab"),
        },
        "packages": versions,
        "toolchain": toolchain,
        "runtime": runtime,
        "capabilities": capabilities(versions, toolchain, runtime),
    }

    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print_text(report)

    ninetoothed = report["repositories"]["ninetoothed"]
    python_ok = sys.version_info >= (3, 10)

    return 0 if ninetoothed["present"] and python_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
