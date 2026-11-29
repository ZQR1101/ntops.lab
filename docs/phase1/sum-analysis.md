# Sum 的多行归约

原版对二维输入使用 (1, -1) tile，读取整行，沿 axis=1 求和并写回一个值。候选请求 (2/4/8, -1) 输入 tile 和同宽的输出行 tile。候选先转 FP32 累加，然后写回输入 dtype。尾行和非连续输入依靠生成的掩码与实际 stride 寻址。

源码复测以 RTX 4060 Laptop 上 65536 × 32 FP32 为例。原版 CUDA Graph 中位数 125.79 µs，同轮 PyTorch 52.99 µs。NineToothed 源码生成 93.37 ms，首次运行 2281.83 ms，包含 Triton JIT 和首次启动。[基准记录](../phase1-data/sum-baseline.json)

逻辑 tile 并不决定物理 CTA。初测版本的 Triton 代码以 program_id 除以 tile 行数定位原 tile，再取模定位该 CTA 的单行。原 JSON 的 ctas 字段由 ceil(rows/tile) 推算，保留用于审计。最终测速工具采集 Triton 实际 launch grid。已有 ssa.group_reduction_rows pass 要求输出 shape 匹配归约输入域，而 Sum 的输出为一维。动态列宽和静态 shape (257, 33) 的编译诊断均拒绝分组。将列 tile 固定为 64 的试跑也触发同一检查。[初测生成源码](../phase1-data/sum-lowering.txt) · [Pass 输出](../phase1-data/sum-pass-trace.txt)

计时 JSON 同时记录实际选择的 warp 数、每线程寄存器、spill、共享内存及生成的 PTX load 形式。有效吞吐按逻辑读写字节数计算，图重放可复用缓存。GPU 实际占用率、DRAM 带宽和事务效率尚未测量，本机未发现 ncu。Ada 的驻留上界为每 SM 48 warp、24 CTA、65536 个 32 位寄存器。例如单 warp 的 CTA 受 24 CTA 上限约束，最多占 50% 的 warp 槽。[Ada 指南](https://docs.nvidia.com/cuda/ada-tuning-guide/index.html#occupancy)

run() 继续使用原始单行实现。run_tiled(x, 1) 可走同一实现，2、4、8 用于显式实验。

最终版的实际 grid 显示 65536 × 32 和 2048 × 128 上，四种配置均为每行一个 CTA。257 行时，2/4/8 行逻辑 tile 的 grid 分别为 258/260/264，多出的 CTA 由掩码处理。证据表明分组 pass 的回退确实生效，现有实现尚无物理多行归约路径。性能差异只能归因于实际生成代码、调优配置和运行环境的组合。
