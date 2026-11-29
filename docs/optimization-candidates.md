# 优化候选与实验决策

截止 2026-11-29。以下收益均为待验证假设。影响范围采用源码计数，实际受益数量要按相同输入在基线和候选两组上分别测量。工作量为单人有目标设备时的工程估算，不含算力排队。

## A · 让同一套正确性用例运行在真实目标设备

**源码依据。** 在 lab 基线执行下列命令，各命中 1124 个 spec 文件。以 add 为例，输入生成支持显式 device 参数，但 check 默认创建 CUDA 张量且调用 CUDA 同步。编译器已按平台解析 NPU、MUSA 或 CUDA 设备类型。接入点首先在测试与调用边界。[add spec](../src/ntops_lab/testing/specs/pointwise/add.py) · [平台定义](https://github.com/InfiniTensor/ninetoothed/blob/4295e9c767805b619418f9ab8d0692f186772b1b/src/ninetoothed/targets.py)

```sh
rg -l 'def make_inputs\(.*device="cuda"' src/ntops_lab/testing/specs | wc -l
rg -l 'torch.cuda.synchronize' src/ntops_lab/testing/specs | wc -l
```

**实施与收益。** 从一个二元逐点和一个行归约 spec 开始，输入、输出、参考计算和同步显式绑定同一设备与流。新增可选 device 参数时保留现有 CUDA 默认路径。验证 dtype/shape/stride、元组输出、bool 及 NaN 等原有比较规则，再考虑对重复结构机械推广。收益指标是“通过驱动/加载且实际完成参考比对的用例数”，这项工作自身不计为内核加速。中等难度，样例约 1–2 天，六平台实测取决于配额。

**风险与跨平台性。** `torch.cuda` 在某些厂商栈是兼容接口，在 NPU、MUSA 上需查看真实张量所属模块。同一机器多卡、torch 扩展的导入顺序及异步错误可能使错误归因失真。编译器能力错误保留为失败；未获设备、缺包、无数据类型支持分别记账。执行前记录工具链和设备型号，禁止退回 CPU 或 PyTorch 替代被测 kernel。

**验证。** 保留原始 spec 在 NVIDIA 真机上作对照，再用新入口执行相同 inputs、reference、阈值和 seed。每个新平台依次验证分配、同步、编译、独立流启动、数值比对。通过平台同时执行一个故意传错设备的负例以确认诊断生效。完整流程见 [platform-support.md](platform-support.md)。

## B · 融合归一化的多行 tile

**源码依据。** fused/general 中 91 个文件包含 `tile((1, hidden.value))`，93 个包含 `max_num_configs=1`，两者为独立文本统计。add_layer_norm_relu 中每个 tile 做完整 hidden 轴的两次求和，add_rms_norm_relu 有一次平方和。样例输入为 2048 行、32 或 64 列。这类短行值得测量每个工作组处理多行的代价和收益。[LayerNorm 融合](../src/ntops_lab/kernels/fused/general/add_layer_norm_relu.py) · [RMSNorm 融合](../src/ntops_lab/kernels/fused/general/add_rms_norm_relu.py) · [参考与宽度](../src/ntops_lab/testing/specs/fused/general/add_layer_norm_relu.py)

**实施与收益。** 首批仅上述两个算子。试验逻辑行数 1、2、4、8，每行仍沿完整 hidden 轴归约，保持原输出分配、运算顺序和累积精度。按设备、dtype、形状区间选择，候选包含原始配置。若减少 CTA 调度成本或提高访存利用率，短行大批量可能受益；长行、多次归约可能因寄存器占用而变慢。以稳态时延、有效吞吐、首调开销和慢例数量核算。难度中等，首个成对试验约 2–4 天；只有相同 arrangement/计算族经验证后才推广。

**正确性与可移植性。** 检查最末不满 tile 的行、非二次幂宽度、广播 gamma/beta、低精度舍入、全零和大偏置输入。SSA 中归约域及写入域必须保持。多行布局是共享 DSL 层表达，PTX 特有调度参数不能作为所有平台常量。已有 `ssa.group_reduction_rows` 要求逻辑 tile 已含多行且满足单 store 等约束；其自动调优器还要求张量实参、完整独立浮点输出。这些融合算子传入 hidden 标量，不能直接套用调优器。[行归约 pass](https://github.com/InfiniTensor/ninetoothed/blob/4295e9c767805b619418f9ab8d0692f186772b1b/src/ninetoothed/compiler/row_reductions.py) · [调优器](https://github.com/InfiniTensor/ninetoothed/blob/4295e9c767805b619418f9ab8d0692f186772b1b/src/ninetoothed/compiler/row_reduction_autotune.py)

**验证。** 先跑原始 spec；另测 rows=1/31/257/2048、hidden=7/32/33/64/257/1024、支持的 FP32/FP16/BF16。固定输入比较同 dtype 的 PyTorch 输出与原实现；原实现失败的 case 单独记录，不计加速。对 rows 和 hidden 的留出组合复验，检查实际 grid、设备生成物及触发的 schedule。轮换基线/候选顺序，多进程重启分批采样，报告每个 shape 的 p50、p95、最差比值和首次编译成本。以独立第二款设备的结果判断是否共享配置。

## C · 为带单个逐元素变换的二维转置扩展通用布局分析

**源码依据。** `compiler/layout.py::analyze_layout_transfer` 识别唯一可信的二维直接传输。其 `_trace_source` 接受直接输入或只由一次 linalg.transpose 定义、唯一用户为 store 的值。Triton 后端已有 16×16 和 32×32 的 transfer schedule、独立尾块处理及运行时 layout 校验。可研究在已证明置换映射后保留一个无副作用一元运算。lab 的 transpose_2d 使用 permute、flatten 和一维 tile，其具体 IR 能否命中上述二维路径也须检查。[布局分析](https://github.com/InfiniTensor/ninetoothed/blob/4295e9c767805b619418f9ab8d0692f186772b1b/src/ninetoothed/compiler/layout.py) · [Triton 调度](https://github.com/InfiniTensor/ninetoothed/blob/4295e9c767805b619418f9ab8d0692f186772b1b/src/ninetoothed/backends/triton.py) · [lab 实例](../src/ntops_lab/kernels/layout/transpose_2d.py)

**实施与收益。** 先搜集真实命中样本并对照带一元运算的合成 kernel。第一版限定相同 dtype、单使用者、无控制流、无别名的 negate；在通用分析中携带操作语义，由有能力的 emitter 消费。与已有 generic 路径和 PyTorch 对照，有望提高读写合并效率；能否覆盖比赛 workload 尚待测量。难度高，合法性证明、生成代码和回归约 1–2 周。与开放的 SSA 复用 PR #266 核对重叠。[开放 PR](https://github.com/InfiniTensor/ninetoothed/pull/266)

**风险与跨平台性。** 错误跨越写入、改变别名语义或丢失负零、NaN、边界 mask 会破坏正确性。初期只允许有现成 emitter 和 validator 的 Triton 目标，其他后端保留原 lowering。通用分析可复用，不以同一语言可生成源码推断不同厂商运行成功。

**验证与停止条件。** 用两个不同 kernel 名和随机非方阵证明选择依据为 IR。对齐与非对齐、从 1×N 到矩形大矩阵、转置视图和非连续 stride 做差分，再测读写重叠、多 store、额外用户等负例是否回到通用路径。保留优化前后 SSA、pass trace、实际 emitted load/store 与真实硬件时延。若基线未找到可受益的目录算子或使用通用代码同样快，将该方向留作后续研究。已有测试可复用。[布局测试](https://github.com/InfiniTensor/ninetoothed/blob/4295e9c767805b619418f9ab8d0692f186772b1b/tests/test_triton_layout_transfer.py)

## 选择顺序

A 是取得跨平台证据的第一步，可先用两个 spec 验证通路。B 是首选性能实验，算子重复结构和可变参数均可直接定位，且不需要改编译器核心。先对两个原始融合算子取数，再决定短行分组是否值得推广。C 只在基线能证明存在相应热点且 B 的收益或覆盖有限时排期。任何平台的计分、加速或稳定性结论都需该平台独立实测。

## 基准后的实验排序

性能首选增加一个更小的可证伪实验。在 `kernels/reduction/sum.py`，BLOCK_M=1，每个 program 只算一行。RTX 4060 上 65536 × 32 的设备时间为 140.10 µs，PyTorch 为 65.66 µs。固定每行规约顺序，先比较一次处理 1、2、4、8 行的调度。在行数不能整除 tile、宽度 7/32/33/257、三种浮点类型上回归，检查掩码、累加精度及小规模退化，随后在官方卡复测。实现难度低于通用 pass，预计受益对象是行数大、行宽短的独立规约，具体收益待 A/B 验证。通过后再把相同思路带到融合归一化。设备适配仍是六平台正确性主线。[测量证据](baseline.md)
