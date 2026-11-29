# 编译器变更

编译器本地 worktree 为 WSL ~/nt-phase2-compiler，独立分支 codex/phase2-row-grouping，源码提交 85d9ac1，父版本 4295e9c。lab 候选提交 c0afb81，从 Phase 1 的 6e6316e 派生。依赖通过 PYTHONPATH 显式指向 Phase 2 源码，复用 Phase 0 的 Python wheel 环境。

- compiler/row_reductions.py 增加投影合法性检查。以单一终端归约、行域相等、规则单层 tile、完整列域及写入布局证明可分组。输出必须匹配 SSA 归约结果与并行域。仅对已接通的 Triton Torch JIT 选择投影路径。
- backends/emitters/ssa.py 用 projected_output 标志将一维 store 从原二维块索引切换至行向量索引。2D 运算仍用原有坐标。Pass 保留 SSA 的归约操作、轴和 dtype，增加的是调度 metadata。既有 block 资源预算、静态域与后端回退继续生效。
- backends/materializers/triton.py 使用现有地址范围工具验证投影归约的输出 stride 与输入输出存储重叠。编译期不满足分组条件时自动回退。运行期检测到重叠输出时拒绝启动，因为单行调度也无法为非法重叠提供确定的写入语义。
- tests/test_projected_row_reductions.py 验证计划与实际启动。通用性用行最大值归约检验，避免仅靠 Sum。已有二维输出保留原规则。

lab 显式候选按输入 shape 特化以满足后端静态 block 检查。列 tile 取覆盖输入宽度的最小二次幂。FP32 累加沿用 Phase 1 候选的数值策略，编译器 Pass 本身不插入 dtype 改写。默认 Sum 入口仍可作为独立对照。

无设备分析中，禁用行分组的 8 行逻辑 tile 生成 grid=(8192 × 8,)，启用后使用 block-vector 并生成 grid=(8192,)。两份 artifact 的 SSA opcode 保持一致。[LaunchPlan 及调度 metadata](../phase2-data/launch-plan.json) · [编译前生成代码](../phase2-data/lowering-False.txt) · [分组生成代码](../phase2-data/lowering-True.txt)
