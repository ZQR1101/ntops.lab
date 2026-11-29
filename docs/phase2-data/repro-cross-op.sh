set -eu
lab=/mnt/c/Users/Zqr/Documents/GitHub/ntops.lab
source ~/nt-phase0/bin/activate
cd "$lab"
export LD_LIBRARY_PATH=/usr/lib/wsl/lib TRITON_LIBCUDA_PATH=/usr/lib/wsl/lib NINETOOTHED_BACKEND=triton
for op in add mm add_layer_norm_relu; do
  for version in old new; do
    if [ "$version" = old ]; then compiler=~/nt-phase0-compiler-src; else compiler=~/nt-phase2-compiler; fi
    PYTHONPATH="$compiler/src:$lab/src" python tools/phase0_bench.py "$op" "docs/phase2-data/cross-$op-$version.json"
  done
done
