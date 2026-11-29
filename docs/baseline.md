# Phase 0 本地基线

## 对照组

2026-11-29 从官方 lab 取得 `17b1dbd602fbbc84f35a5d37849becf6d8d72532`，WSL 的干净工作副本在 `~/nt-phase0-lab`。NineToothed 工作副本 `~/nt-phase0-compiler-src` 固定为 `4295e9c767805b619418f9ab8d0692f186772b1b`。三个上游仓库与源码链接见 [架构记录](architecture.md)。当前 Windows 仓库的起始分支为 master，跟踪个人 origin/master，初始工作区干净；实际配置只有 origin。

本机 Windows WDDM 驱动 592.00、RTX 4060 Laptop 8188 MiB，WSL2 内核 6.18.33.1-microsoft-standard-WSL2，发行版自报 Ubuntu 26.04 LTS。使用现有 CPython 3.12.12 建隔离 venv。nvidia-smi 的 CUDA 13.1 是驱动支持上限。采样时笔记本同时承担桌面显示，功率上限读数 70 W，未锁频。

## 官方测试入口

CPU 环境只安装 lab 和 dev extra。pytest 9.2.0 在 3.00 秒内完成，15 passed、1126 skipped、0 failed。1124 个算子用例受 GPU 验证开关控制；另一次跳过来自缺 torch 的整个回归模块，一次来自别名运行测试。GPU 环境启用相关依赖后分母会变化。命令从固定 lab 根目录执行。

```bash
python -m pip install -e '.[dev]'
python -m pytest -rs
NTOPS_RUN_OPERATOR_VALIDATION=1 python -m pytest
```

## 性能评测口径

固定 lab 的 pytest、CLI 和 CI 提供正确性及缓存检查。上游 NineToothed 另有 `compiler.benchmark.benchmark_kernel` 用于内部调优，可走 graph、设备事件或 Python 计时。本次检查的仓库与赛题材料中未找到公布评分公式的统一测速入口。以下采用自建 CUDA 端到端 benchmark。[编译器计时器](https://github.com/InfiniTensor/ninetoothed/blob/4295e9c767805b619418f9ab8d0692f186772b1b/src/ninetoothed/compiler/benchmark.py)

每个 case 用新进程和独立空的 NineToothed/Triton 缓存，先初始化 CUDA，固定 PyTorch 种子 20260917。包装固定版本的 `DEFAULT_COMPILER.compile` 收集每次前端、SSA、pass 和 emitter 的墙钟毫秒数。首次 `spec.run` 计时包含输出分配、延迟物化、Triton JIT、可能的调优、执行与完成同步。导入时的编译落在首次调用之前，惰性算子可能与首次时间重叠，两列不能相加；Triton 二进制编译未独立插桩。

先比对 shape、dtype、device 和参考值，容差沿用各 spec。每方预热 10 次，再交替测量双方各 31 次，每次单调用后同步。稳态数值是 Python 包装器端到端延迟，包括分配、CPU 提交和同步，单位 µs。四个 case 用固定输入重放；mm 为 FP16，其余为 FP32。数据可做同口径回归，不能直接外推其他 shape、内核设备时间或六平台成绩。[工具源码](../tools/phase0_bench.py)

```bash
# 在已安装固定 lab 和编译器的环境运行，当前位置是有 tools/ 的仓库
for op in add sum mm add_layer_norm_relu; do
    python tools/phase0_bench.py "$op" "/tmp/$op.json" || exit 1
done
```

## RTX 4060 Laptop 实测
 
Python GPU venv 为 `~/nt-phase0`，torch 2.8.0+cu128、Triton 3.4.0、计算能力 8.9。WSL 已补装 GCC 15 和 libc 开发头文件。完整的 pip freeze 见 [环境清单](phase0-data/requirements-wsl.txt)，其中两个 editable 项用本机路径表示，异机请用前述官方 SHA。复建时从 PyTorch cu128 wheel index 安装 torch，按清单约束其余依赖，再安装固定源码。WSL 启动前导出 `LD_LIBRARY_PATH=/usr/lib/wsl/lib` 和 `TRITON_LIBCUDA_PATH=/usr/lib/wsl/lib`。

| 算子与输入 | NineToothed compile ms | 首次执行 ms | 端到端 P10 / P50 / P90 (µs) | PyTorch 端到端 P50 (µs) | CUDA Graph 设备 P50，lab / PyTorch (µs) |
|---|---:|---:|---|---:|---|
| add，两个 1048576 向量 | 62.73 | 5641.19 | 298.50 / 446.78 / 874.46 | 77.83 | 16.45 / 17.89 |
| sum，65536 × 32 按行求和 | 157.94 | 3644.38 | 379.66 / 416.74 / 862.59 | 140.69 | 140.10 / 65.66 |
| mm，两个 32 × 32 矩阵 | 204.84 | 6915.28 | 328.91 / 371.14 / 535.77 | 91.11 | 4.26 / 5.34 |
| add_layer_norm_relu，2048 × 32 | 232.22 | 4067.29 | 335.28 / 366.90 / 532.26 | 105.94 | 16.96 / 20.96 |

四组均通过对应参考值检查。Graph 捕获 32 次相同操作，每次 replay 用 CUDA events 计时后除以 32，取 31 次的中位数。表内小数已四舍五入，原始样本见 [数据目录](phase0-data/)。四组包装器调用都慢于参考；设备计时只有 sum 慢于参考。这组数据支持同时检查小算子调用开销和短行归约调度。每个算子仅测一种 shape、一个进程，跨进程方差尚未估计。

全量入口使用 `NTOPS_RUN_OPERATOR_VALIDATION=1`、PYTHONHASHSEED=0，依次对 torch、numpy、random 设置 20260917 后进入 pytest.main。首轮 JUnit 显示 1006 项通过，其中 961 项为 manifest 算子、31 项为编译器回归。约 5 小时 15 分时，WSL 7.4 GiB RAM 仅余约 50 MiB 可用，2 GiB swap 耗尽。主动中断后按原收集顺序将剩余 165 项拆为每进程至多 40 项，复用磁盘编译缓存，每批重置同一种子。[首轮逐项记录](phase0-data/first-run.xml)

续跑五批分别通过 40、40、40、40、5 项。合并六份 JUnit 按 classname 与 name 去重，共 1171 个唯一测试，1171 通过、0 失败、0 跳过。其中官方 manifest 算子 1124/1124，其余 47 项为回归和仓库检查。本次通过率只适用于上述设备、依赖、官方输入和断言。[全部 JUnit 与原始采样](phase0-data/)
