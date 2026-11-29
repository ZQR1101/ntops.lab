set -eu
lab=/mnt/c/Users/Zqr/Documents/GitHub/ntops.lab
compiler=~/nt-phase2-compiler
export PYTHONPATH="$compiler/src:$lab/src"
export LD_LIBRARY_PATH=/usr/lib/wsl/lib TRITON_LIBCUDA_PATH=/usr/lib/wsl/lib
export NINETOOTHED_CACHE_DIR=~/.cache/nt-phase2 NINETOOTHED_BACKEND=triton
source ~/nt-phase0/bin/activate
python -c 'import ninetoothed; assert "nt-phase2-compiler" in ninetoothed.__file__'
cd "$compiler"
python -m pytest -q --junitxml="$lab/docs/phase2-data/compiler-tests.xml" tests/test_projected_row_reductions.py tests/test_row_reductions.py -k 'not cuda-cuda' > "$lab/docs/phase2-data/compiler-tests.log" 2>&1
cd "$lab"
python tools/phase1_sum_check.py docs/phase2-data/sum-correctness.json
python - <<'PY'
import json
items=json.load(open("docs/phase2-data/sum-correctness.json"))["results"]
assert all(x["passed"] for x in items if x["tile"] != 1)
PY
for repeat in 0 1 2 3 4; do
  python tools/phase2_sum_bench.py "docs/phase2-data/sum-repeat-$repeat.json" --repeat "$repeat"
done
export NTOPS_RUN_OPERATOR_VALIDATION=1
python -m pytest -s -o addopts=-q --junitxml=docs/phase2-data/lab-regression.xml tests/test_source_quality.py tests/test_validation_device.py tests/test_current_compiler_regressions.py 'tests/test_operator_gpu_validation.py::test_operator_matches_pytorch[add]' 'tests/test_operator_gpu_validation.py::test_operator_matches_pytorch[sum]' 'tests/test_operator_gpu_validation.py::test_operator_matches_pytorch[mm]' 'tests/test_operator_gpu_validation.py::test_operator_matches_pytorch[add_layer_norm_relu]' >docs/phase2-data/lab-regression.log 2>&1
