# Phase 1 正确性与复现

真实设备为 RTX 4060 Laptop，后端为 Triton。基础环境使用 WSL Ubuntu 26.04、驱动 592.00、GCC 15.2.0、Python 3.12.12、PyTorch 2.8.0+cu128 和 Triton 3.4.0。NineToothed 固定在 4295e9c767805b619418f9ab8d0692f186772b1b。

## 四个算子

原入口测试与既有编译器回归、别名、源码质量和模拟适配器测试合计 42 项通过。四个算子均在 cuda:0 真机完成，用原始容差。Add 使用两个 1048576 长度 FP32 向量，Sum 使用 65536 × 32 FP32，MM 使用两个 32 × 32 FP16 矩阵，融合归一化使用 2048 行 FP32、宽度 32 和 64。最大绝对误差依次为 0、3.81e-6、0、7.15e-7。[JUnit](../phase1-data/operator-regressions.xml) · [逐项误差与设备日志](../phase1-data/operator-regressions.log)

## Sum 矩阵

18 组 shape/dtype 配置各测连续、转置及 Inf/NaN 数据，四种 tile 各 54 项。保持 atol=rtol=0.001，非有限值须符合参考输出。绝对误差统计有限输出位置，最终版的相对误差只统计非零有限参考值。FP32 中间结果用于候选的归约，输出保留输入 dtype。首版未显式提升累加精度，原版、2 行、4 行和 8 行分别失败 18、18、18 和 19 项，失败均集中在低精度用例。8 行新增的失败为 17 × 33 连续 FP16。[首轮原始记录](../phase1-data/sum-correctness-initial.json)

## 复现

在已按 Phase 0 环境装好依赖的 WSL 仓库根目录执行。GPU 测试使用当前分支源码。

```bash
source ~/nt-phase0/bin/activate
export PYTHONPATH="$PWD/src"
export LD_LIBRARY_PATH=/usr/lib/wsl/lib TRITON_LIBCUDA_PATH=/usr/lib/wsl/lib
export NINETOOTHED_BACKEND=triton NTOPS_RUN_OPERATOR_VALIDATION=1
python -m pytest tests/test_validation_device.py tests/test_source_quality.py tests/test_current_compiler_regressions.py tests/test_alias_exports.py \
  'tests/test_operator_gpu_validation.py::test_operator_matches_pytorch[add]' \
  'tests/test_operator_gpu_validation.py::test_operator_matches_pytorch[sum]' \
  'tests/test_operator_gpu_validation.py::test_operator_matches_pytorch[mm]' \
  'tests/test_operator_gpu_validation.py::test_operator_matches_pytorch[add_layer_norm_relu]'
python tools/phase1_sum_check.py /tmp/sum-correctness.json
for repeat in 0 1 2; do
  python tools/phase1_sum_bench.py "/tmp/sum-repeat-$repeat.json" --repeat "$repeat"
done
```

显式设备配置测试 7 项通过，其中 3 项为模拟，4 项为 cuda:0 真机。四个真机用例固定 seed=20260917 与 FP32，分别覆盖 Add 长度 257、Sum 17 × 33、MM (64 × 32) × (32 × 32) 及融合归一化 17 × 32。对应最大绝对误差为 0、9.54e-7、0.01765 和 1.19e-7，均满足各自 spec 容差。[JUnit](../phase1-data/device-explicit.xml) · [日志](../phase1-data/device-explicit.log) · [实验环境与命令](../phase1-data/operator-environment.json)

最终候选 2、4、8 行分别 54/54 通过，共 162/162。原版 36/54 通过，18 项失败保留在同一份记录中。这 18 项来自低精度扩展矩阵。候选最大绝对误差均为 5.72e-6，最大相对误差分别为 1.64%、2.05%、2.05%，近零样本仍满足 atol + rtol × |参考值| 的组合判定。[最终 216 项逐条结果](../phase1-data/sum-correctness.json) · [加 FP32 累加后的默认调度记录](../phase1-data/sum-correctness-logical.json)
