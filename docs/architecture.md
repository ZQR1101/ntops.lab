# 源码与编译链路

2026-11-29 按上游默认分支固定以下三组输入。个人分支起点 `ca5f98247c653a27f6cd50111161d8398434bf07` 相对 lab 基线只增加 COMPETITION.md。复验可直接 clone 各仓库后 `git checkout --detach <SHA>`，用 `git rev-parse HEAD` 比对。源码分析和本机实测的边界见 [baseline.md](baseline.md)。

| 用途 | 官方快照 |
|---|---|
| 算子、参考实现和 pytest | [ntops.lab · 17b1dbd602fbbc84f35a5d37849becf6d8d72532](https://github.com/InfiniTensor/ntops.lab/tree/17b1dbd602fbbc84f35a5d37849becf6d8d72532) |
| 编译、调度和运行时 | [ninetoothed · 4295e9c767805b619418f9ab8d0692f186772b1b](https://github.com/InfiniTensor/ninetoothed/tree/4295e9c767805b619418f9ab8d0692f186772b1b) |
| 开发与验收技能 | [ninetoothed.skill · 7becd69d6f9088ddf5ebe61b1b7fd6238856b7a9](https://github.com/InfiniTensor/ninetoothed.skill/tree/7becd69d6f9088ddf5ebe61b1b7fd6238856b7a9) |

## 一次调用经过哪些层

以 `ops.add(x,y)` 为例，lab 的 `ops.__getattr__ → get_op → ops.pointwise.add → kernels.pointwise.add.run` 按需加载实现。导入 kernel 模块时，`make_binary_kernel` 已调用编译入口。执行时 `run_binary` 在输入设备分配一维输出、调用 handle、返回输出。因此把 import 排除在首次调用计时之外可能漏掉一部分编译成本。LayerNorm 的 `_kernel(hidden)` 则在首次遇到宽度时构造，带进程内 functools.cache。[add](../src/ntops_lab/kernels/pointwise/add.py) · [共享 helper](../src/ntops_lab/kernels/pointwise/_elementwise_helpers.py) · [LayerNorm](../src/ntops_lab/kernels/normalization/layer_norm.py)

| 阶段 | 输入、产物与可观察边界 |
|---|---|
| Python 前端 | `make.py → compiler.driver.make → Compiler.frontend`。在 Tensor 的深拷贝上执行 arrangement，解析 application 的 Python AST，严格 lowering。tile、permute、expand 等视图定义地址映射，算术、控制流和写入则生成 SSA。freeze 后按 FrontendModule 验证，可复用该模块进行目标编译。 |
| 中间表示 | `ir.ssa` 定义 Type、Value、Operation、Block、Program 及 verifier，控制流用嵌套 region 和 yield。TensorSpec、TensorLayout、LayoutLevel、AccessMap、IndexExpr 保存秩、类型、分块、索引及物理映射。Kernel 聚合 SSA、layout、编译选项。LaunchABI 描述公共参数和实际 kernel 绑定，LaunchPlan 给出 grid 等启动信息。 |
| 特化 | `driver._compile_kernel` 解析后端语言、平台和计算架构，合并 shape/meta 绑定与 dtype，按目标规范化选项后构造 Kernel。检查路径可以只调用 `Compiler.compile(CompileRequest(...))`，查看 artifact.sources、pass_trace 和 launch_plan。 |
| Pass | 默认顺序为 canonicalize → analyze_effects → select_schedule → 对应语言 optimize_schedule → decompose_linalg → validate_target_capabilities。分别处理 dtype 规范化、读写和归约分析、通用调度意图、合法调度选择、线性代数分解或保留、能力校验。Pipeline 运行前及逐 pass 验证 SSA 并记录 trace。可通过 pipeline/pass_options 做消融。group_reduction_rows 已注册但默认关闭，仅匹配已安排多独立行的特定归约。 |
| 代码生成 | `backends.emit` 解析 registry，准备优化后的 kernel，调用后端 emitter，返回 Artifact 的 sources 和 metadata。已注册语言为 triton（默认）、cuda、tilelang、ascendc、bangc。cpp materializer 是工具组件，不是第六种 Target。平台 profile 与语言是两个维度。 |
| 加载与执行 | `compiler.runtime.materialize` 验证平台和 JIT/AOT 模式，选择 materializer；某些非 Triton 请求等实际 dtype/值到达后再特化。Torch caller 通常得到 JIT handle，AOT 指定输出目录，可加载 BuiltArtifact。Triton emitter 生成的 Python kernel 仍需对应 Triton 工具链生成设备代码；原生 emitter 需对应工具链编译、加载并绑定设备流。 |
| 缓存 | `compiler.cache.compilation_cache_key` 含 frontend 结构、特化参数、SSA、产物源码、LaunchPlan、目标、选项、架构、工具链及版本。产物写入有锁并原子替换。冷启动要用新进程，并为 NineToothed 与下层工具链分配独立空缓存目录。 |

以上路径以固定版本的 [frontend](https://github.com/InfiniTensor/ninetoothed/tree/4295e9c767805b619418f9ab8d0692f186772b1b/src/ninetoothed/frontend)、[IR](https://github.com/InfiniTensor/ninetoothed/tree/4295e9c767805b619418f9ab8d0692f186772b1b/src/ninetoothed/ir)、[driver 与 passes](https://github.com/InfiniTensor/ninetoothed/tree/4295e9c767805b619418f9ab8d0692f186772b1b/src/ninetoothed/compiler)、[emitters 与 materializers](https://github.com/InfiniTensor/ninetoothed/tree/4295e9c767805b619418f9ab8d0692f186772b1b/src/ninetoothed/backends) 为准。设备 profile 逐项见 [platform-support.md](platform-support.md)。

## 算子目录和验收范围

`PYTHONPATH=src python -m ntops_lab.cli summary` 读取 manifest 得到下表。“done”是上游登记状态。本轮各平台运行结果另见 [baseline.md](baseline.md)。

| 类别 | 条目 | 代表计算 |
|---|---:|---|
| pointwise | 457 | add、逻辑与、逐元素数学函数 |
| fused/general | 283 | 残差加法、归一化、激活融合 |
| reduction | 177 | sum、softmax、多输出统计 |
| linear | 98 | mm、addmm、dot |
| layout | 91 | transpose、切片和池化 |
| creation | 11 | full、eye、ones |
| normalization | 6 | LayerNorm、RMSNorm |
| fused/fla | 1 | cumsum |
| 合计 | 1124 | 别名经 aliases 映射，不额外计数 |

manifest → 类别 wrapper → kernel 的 run 是用户调用路径。测试模块使用 make_inputs、run_pytorch、check；单条 check 有时验证多组宽度。GPU 验证文件对每条 manifest 记录调用对应 spec.check，需 `NTOPS_RUN_OPERATOR_VALIDATION=1`。另有回归文件覆盖低精度、非二次幂宽度、全掩码行、舍入和除法边界。默认 CI 运行元数据等测试，设备校验需手动 workflow 和自托管 GPU。上游还列出 97 个未纳入 runnable 清单的项目，含索引映射、随机状态和跨 tile 运算。该清单是历史需求，逐项复验才能据此评估当前编译器。[GPU 测试](../tests/test_operator_gpu_validation.py) · [回归用例](../tests/test_current_compiler_regressions.py) · [缺口](support-analysis.md)

lab 基线 CLI 只有 list、summary、cache status。Makefile/CONTRIBUTING 引用的 scripts/check_manifest.py 等脚本未包含在该 SHA，CLI 也未实现 check 子命令。直接使用 pytest。编译器内部有 `benchmark_kernel`，优先厂商计时适配器，其次 graph、event、Python；无同步能力的 Python 路径只量提交。该函数返回一个毫秒标量，不能单独提供比赛权重、冷编译时长和尾部分布。[CLI](../src/ntops_lab/cli.py) · [官方编译器计时实现](https://github.com/InfiniTensor/ninetoothed/blob/4295e9c767805b619418f9ab8d0692f186772b1b/src/ninetoothed/compiler/benchmark.py)

## 已有工作与风险

- lab 查询时没有开放 issue 或 PR。9 月 30 日合入的 #1 修正了 Triton/CUDA 的正确性，#2 已关闭。保留已有回归测试作为任何重排、低精度优化的验收门槛。[PR #1](https://github.com/InfiniTensor/ntops.lab/pull/1) · [PR #2](https://github.com/InfiniTensor/ntops.lab/pull/2)
- 编译器近期提交依次涵盖共享行归约调优 #247、TileLang 性能 #248、前端解耦 #259、命名轴 #260、动态表索引 #258、SSA 与 scalar 修复 #262/#263、BangC #264 和 AscendC #265。下一阶段不重复实现已合并能力。[固定历史](https://github.com/InfiniTensor/ninetoothed/commits/4295e9c767805b619418f9ab8d0692f186772b1b/)
- 开放 #217 报告 A100、Triton 3.6.0 及另一个 **ntops** 套件的 76 个测试文件中有 43 个失败。涉及生成名称、dtype、控制流和数值语义。不能作为本仓库的失败率。#238 报告默认设备校验拒绝 MLU，#101/#100 分别报告共享内存与 torch.compile 问题。对照当前 SHA、最小输入和目标 profile 复验后才归因。[#217](https://github.com/InfiniTensor/ninetoothed/issues/217) · [#238](https://github.com/InfiniTensor/ninetoothed/issues/238) · [#101](https://github.com/InfiniTensor/ninetoothed/issues/101) · [#100](https://github.com/InfiniTensor/ninetoothed/issues/100)
- 开放 PR #266 涉及 SSA 复用与 CUDA 分阶段执行，#261 涉及前端兼容性与校验开销，#255 涉及设备类型校验。它们未计入当前基线；实施同类改动前重新检查分支状态。[#266](https://github.com/InfiniTensor/ninetoothed/pull/266) · [#261](https://github.com/InfiniTensor/ninetoothed/pull/261) · [#255](https://github.com/InfiniTensor/ninetoothed/pull/255)

## 项目技能配置

已从固定 SHA 用官方安装器将 12 个技能复制到项目 `.agents/skills`。在新检出中，从仓库根目录执行下列命令可复现。已有同名技能会保留，更新时先比对其内容。

```sh
git clone https://github.com/InfiniTensor/ninetoothed.skill ../ninetoothed.skill
git -C ../ninetoothed.skill checkout --detach 7becd69d6f9088ddf5ebe61b1b7fd6238856b7a9
python ../ninetoothed.skill/ninetoothed-compiler-development/scripts/install_skill_set.py --codex-home .agents
```

本轮使用开发入口、能力测试、性能调优和报告规范。Windows doctor 检查的是系统 Python 3.12、CPU Torch，未配置 Triton；其默认查找的同级 ninetoothed 目录也与本轮临时 clone 位置不同。Windows 源码导入实际止于 utils.py 缺少 triton。WSL 的工具链与测试结果应独立读取。需要重跑 doctor 时，可使用包含两个标准仓库名的父目录，并以 `--python` 指定实际 Linux 解释器。[官方技能入口](https://github.com/InfiniTensor/ninetoothed.skill/tree/7becd69d6f9088ddf5ebe61b1b7fd6238856b7a9/ninetoothed-compiler-development)
