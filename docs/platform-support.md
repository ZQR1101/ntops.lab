# 六个平台的执行条件与验证口径

核对日期为 2026-11-29。下表的型号取自 NineToothed 的平台注册表，便于领到机器后选择编译目标。赛场实际型号、主机驱动和镜像 digest 要在分配后记录。编译器声明某个后端、厂商提供兼容包、某个算子在某台真机执行正确，是三种不同的证据。英伟达本机测试的范围与计数见 [baseline.md](baseline.md)。本次没有取得其余五家的真机运行记录。

## 编译目标与软件栈

六家共用的前端版本为 NineToothed `4295e9c767805b619418f9ab8d0692f186772b1b`，要求 Python ≥3.10、SymPy ≥1.13.0、NumPy ≥1.26.4、Triton ≥3.0.0。lab 的开发依赖是 pytest ≥8，GPU extra 含 torch、ninetoothed、nvidia-ml-py。非 NVIDIA 镜像先锁定厂商的 torch、设备扩展和提供 `import triton` 的包，检查模块实际加载路径及 ABI，再安装 lab。厂商发行包可能用不同的 distribution 名称，安装通用 GPU extra 可能触发重装。以下版本组合是公开的部署实例，具体取舍服从赛场镜像。[NineToothed 依赖](https://github.com/InfiniTensor/ninetoothed/blob/4295e9c767805b619418f9ab8d0692f186772b1b/pyproject.toml) · [lab 依赖](https://github.com/InfiniTensor/ntops.lab/blob/17b1dbd602fbbc84f35a5d37849becf6d8d72532/pyproject.toml)

| 平台 | 主机、用户态和 Python | 源码声明及最先验证的风险 | 本项目真机证据 |
|---|---|---|---|
| 英伟达 | WSL2 使用 Windows NVIDIA 驱动映射的 libcuda。Linux 侧使用匹配的 CUDA PyTorch、Triton NVIDIA 后端；选择原生 CUDA emitter 时另需 nvcc 和主机 C++ 编译器。 | A100/H100 profile 声明 Triton、TileLang、CUDA 的 JIT/AOT，A100 屏蔽 FP8。笔记本 4060 无同名 profile，应按真实架构使用 generic；官方服务器另建记录。 | 本地 RTX 4060 Laptop 的逐项结果见 [baseline](baseline.md)。官方算力已申请，未取得服务器实测记录。[NVIDIA WSL 指南](https://docs.nvidia.com/cuda/wsl-user-guide/index.html) |
| 昇腾 | HDK 驱动/固件、型号相符的 CANN Toolkit、ops 包、PyTorch 和 torch_npu。Triton 路径另配 Triton-Ascend；原生 AscendC 路径需要 ccec、runtime、ascendcl 和主机 C++ 头文件。例如 3.2.1 安装指南给出 CANN 9.0.0 和 torch_npu 2.7.1。 | `ascend-910b2c` 只声明 AscendC JIT/AOT；B3/B4 还声明 Triton JIT，限制单个调优配置，两者 Triton 均屏蔽 math.pow。先在 npu 上验证设备分配与流同步，再验 pow、dot 和规约。 | 未测试。[安装矩阵](https://github.com/Ascend/triton-ascend/blob/main/docs/en/installation_guide.md) · [版本发布说明](https://github.com/triton-lang/triton-ascend/releases) |
| 天数智芯 | 主机装型号匹配的天数驱动，容器内用 CoreX/IXUCA、配套 PyTorch、兼容 Triton。FlagTree 为 BI-V150 提供 CoreX 4.5.0、Python 3.12、torch 2.10.0、iluvatar3.6 的示例。TG-V200 需另核实镜像。 | `iluvatar-bi-v150` 和 `iluvatar-tg-v200` 都声明 cuda 设备接口、Triton JIT。V200 固定 num_stages=1 且记录将 FP32 dot 操作数转 FP16 的策略。优先对大动态范围和长 K 输入核对官方误差界。 | 未测试。[IXUCA 软件栈](https://github.com/Deep-Spark/DeepSpark/blob/master/README_en.md) · [FlagTree 天数后端](https://docs.flagos.io/projects/FlagTree/en/latest/getting_started/multi-backend-prebuilt-docker-image-install/install-iluvatar.html) |
| 沐曦 | 主机驱动、MXMACA 运行时，镜像内配 mcPyTorch 和 mcTriton。调用 CUDA 兼容编译器时需匹配镜像提供的编译桥，记录实际可执行文件。 | `metax-c550` 声明 cuda 设备接口、Triton JIT 与 CUDA JIT。Triton 调优上限 8 个配置、stage 1/2；CUDA 路径禁 FP8、关闭 WMMA。`metax-x203` 的后端表为空。领机时先核型号。 | 未测试。[厂商 mcTriton、mcPyTorch 指南入口](https://developer.metax-tech.com/doc?category_ids=59) · [mcPyTorch 构建说明](https://github.com/MetaX-MACA/mcPytorch) |
| 摩尔线程 | MTT 驱动、MUSA SDK、配套的 torch 与 torch_musa、Triton-MUSA。使用 musa 设备命名空间和对应的流。镜像需要同时提供编译后端和运行时。 | `moore-threads-mtt-s5000` 声明 Triton JIT、musa-31，并屏蔽 reduction.min。依次检查 torch 张量的实际 device、Triton target、min 失败阶段和正确性覆盖。 | 未测试。[torch_musa 安装与设备用法](https://github.com/MooreThreads/torch_musa) · [Triton-MUSA 配套说明](https://github.com/MooreThreads/torch_musa/releases) |
| 海光 | DCU 内核驱动、匹配的 DTK/HIP 运行时、设备节点及光合镜像中的 torch 和 Triton 构建。例如公开的 DTK 26.04 镜像使用 Python 3.10 和带 dtk2604 构建标记的 Triton 3.3.0。 | `hygon-bw1000` 声明 gfx936、cuda 设备接口、Triton/CUDA JIT。原生 CUDA 路径要求实际兼容编译器，架构参数 native、WMMA 关闭。检查代码加载、流句柄和规约尾块，记录 target 和二进制来源。 | 未测试。[DTK](https://developer.sourcefind.cn/dtk) · [配套软件表示例](https://developer.sourcefind.cn/codes/modelzoo/nvidia-nemotron-3/-/blame/65d2c0572399bb5257a8a3989726da9a4d8cdeac/README.md) |

表中后端和能力限制直接取自 [固定版本 targets.py](https://github.com/InfiniTensor/ninetoothed/blob/4295e9c767805b619418f9ab8d0692f186772b1b/src/ninetoothed/targets.py#L473)。原生 CUDA 路径通过 NINETOOTHED_CUDA_COMPILER 或 nvcc/cucc 找到编译器。AscendC 通过 NINETOOTHED_ASCENDC_COMPILER 或 CANN 下的 ccec 构建共享库。Triton JIT 是单独的执行路径；同一机器的两条路径需要两条运行记录。[工具链发现逻辑](https://github.com/InfiniTensor/ninetoothed/blob/4295e9c767805b619418f9ab8d0692f186772b1b/src/ninetoothed/backends/toolchain.py)

## 首个移植障碍

固定 lab 树中，`rg -l 'torch\.cuda\.synchronize' src/ntops_lab/testing/specs` 返回 1124 个文件。官方参数化测试调用无参 `module.check()`。例如 add 的 `make_inputs` 接受 device，但其 `check()` 使用默认 cuda 并调用 CUDA 同步；二元算子的运行包装器已经按 `x.device` 分配输出。故在 NPU/MUSA 上，即便 emitter 能生成合法程序，官方测试仍可能先在建输入或同步时失败。记录具体阶段有助于把维护工作落到正确位置。上游编译器的常规 pytest workflow 选择带 nvidia 标签的 runner，无法据此推断其他五家回归结果。[官方 GPU 测试](../tests/test_operator_gpu_validation.py) · [add spec](../src/ntops_lab/testing/specs/pointwise/add.py) · [点运算包装器](../src/ntops_lab/kernels/pointwise/_elementwise_helpers.py) · [上游 CI](https://github.com/InfiniTensor/ninetoothed/blob/4295e9c767805b619418f9ab8d0692f186772b1b/.github/workflows/pytest.yml)

## 各平台复用的验收流程

1. **记录镜像与设备。** 同一实验固定 lab、编译器、评测器 SHA，保存容器 digest、OS/架构、驱动、内存容量、软件包锁、编译器版本和设备枚举。用实际型号选择 `NINETOOTHED_PLATFORM`、`NINETOOTHED_BACKEND`，在导入算子前设置。记录实际张量 device、active driver target、生成物与执行流。cuda 字符串本身无法识别厂商。
2. **原样跑对照。** 先跑默认 pytest，单列环境导致的 skip，再运行 `NTOPS_RUN_OPERATOR_VALIDATION=1 python -m pytest tests/test_operator_gpu_validation.py --junitxml=official.xml`。若建输入即失败，用适配后的独立 runner 读同一 spec 和参考实现、显式创建设备输入并同步对应流，单独发布适配结果。禁止用 PyTorch 回退计入 NineToothed 成功。
3. **固定输入内容。** 官方案例与补充案例分表；补充样本在 CPU 按固定 seed 生成一次，保存 shape、stride、dtype、值域和数据哈希再复制到各设备。先测 add 的 1、1023、1024、1025 与 1048576 元素，再测有参考实现的 reduction、mm、softmax、layout 和融合算子。矩阵覆盖方形、长宽矩阵、K 尾块；仅对接口声明支持的 dtype/布局要求通过。每项保留原始容差、输出个数/shape/dtype、NaN/Inf 掩码、最大误差和实际后端。失败分为依赖、分配、前端生成、后端编译、加载/执行、同步、参考缺失、数值或结构不符。
4. **分别测时间。** 只对正确的同一 case 作性能比较。新进程和隔离的编译缓存测首调完整 wall time，编译耗时用编译器阶段计时，若不可拆出则登记缺测。另计热缓存新进程首调。稳态预热后在同一设备流用事件或同步墙钟采样，注明计时范围和单位。保存原始序列、P50、P90、预热/重复次数及平台负载；baseline 与候选按轮次交错运行，同卡同输入算加速比。
5. **完整计数。** 每行以芯片型号、镜像 digest、前后端、算子和输入配置为键。分别写 planned、attempted、pass、fail、skip、unsupported、未跑；正确率标明分母。记录所有退化、超时和内存不足；对缺少的机器或不支持的模式保留空时间。跨卡汇总只比较共有用例的同平台加速比并同时列出覆盖率。比赛权重以正式评分细则为准。
