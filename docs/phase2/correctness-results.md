# Phase 2 正确性

编译器专项与既有行分组回归共 27 项通过、2 项跳过、2 项未选。22 项新测试覆盖编译计划、普通一维逐点图安全回退、超出 block 预算回退，以及 RTX 4060 Laptop 上的真实 launch grid、转置输入和隔列输出哨兵。二维输出回归覆盖现有 Triton 执行和 CUDA、TileLang 源码分析。原生 CUDA 两个运行用例缺 nvcc，TileLang 两个运行用例缺依赖。测试环境用 Python 3.12.12、torch 2.8.0+cu128、Triton 3.4.0 及驱动 592.00。[JUnit](../phase2-data/compiler-tests.xml) · [复现命令](../phase2-data/repro-command.sh)

新测试包含 257 × 33 的 FP32、FP16、BF16 行最大值归约，每个非零间距输出元素与 PyTorch 精确比较。未使用的奇数存储位置保持 NaN。测试还确认广播 stride=0 的写入及共享输入存储会被拒绝。行归约的布局推导与不相交证明见 [根因](row-grouping-root-cause.md)。

Sum 的 2、4、8 行候选各通过 54 项，共 162/162。矩阵覆盖连续、转置、Inf/NaN、FP32/FP16/BF16 和非整除输入，保持 atol=rtol=0.001。候选最大有限绝对误差 1.14e-5。原单行对照通过 35/54，19 个低精度扩展用例超容差，仍保留全部错误记录。性能工具对每次具体输入重新验证，错误方案在该点不参与性能计时。[Sum 逐项记录](../phase2-data/sum-correctness.json)

lab 对 Phase 2 编译器共 44 项回归通过。四个代表算子的默认 manifest 入口及显式配置仍通过，包含 Sum 旧路径、源码质量和既有编译器回归。默认算例最大绝对误差为 Add 0、Sum 3.81e-6、MM 0、融合归一化 7.15e-7。[JUnit](../phase2-data/lab-regression.xml) · [真机日志](../phase2-data/lab-regression.log)
