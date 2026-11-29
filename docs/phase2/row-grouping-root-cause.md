# 一维归约输出为何拆回单行 CTA

编译器起点为 4295e9c，来自 Phase 1 环境的 editable 源码 checkout。Phase 1 Sum 的 arrangement 把输入切成 (R, N)，输出切成 (R,)。每行沿 axis=1 归约，归约值域是 (R, N)，结果域是 (R,)。两个域共享行坐标，但结果去掉了列坐标。

在 NineToothed 的 src/ninetoothed/compiler/row_reductions.py，GroupReductionRows.run 检查单个终端写入的目标 tensor shape 是否等于 reduction.value_shape。逐元素写回的二维归约后处理仍保留 (R, N)，因此可通过该条件。一维行汇总的输出匹配 result_shape，却在此处被拒绝。这个判断在比较形状和域，并未检查输出 tensor 的 rank 常量。直接删去它会在 emit 阶段错误重用二维输出坐标。

在 src/ninetoothed/backends/triton.py，TritonOptimizeSchedule.lower_row_group 调用 triton_reductions.analyze_block_reductions。该后端要求有界静态 block、同域和受支持的 SSA 图。emitters/ssa.py 的 _render_source 根据 row_group.mapping 选择 block-vector 或 row-vector。row-vector 将 tile 内各行线性化进 program id。block-vector 则以输出外层 tile 数乘每 tile 的分组数为 grid，行 lane 放在同一个 CTA 内。emitters/triton.py 的 render_module 将实际发射表达式交给 Triton，compiler/driver.py 的 _launch_plan 从 artifact 读取同一 grid 表达式。真机另从 Triton launch_metadata 采样。

规则一维 tile 的写坐标可由行投影恢复。设逻辑行数 R、每组 G 行、K=R/G。program p 属于 tile p//K，该组从 (p%K)×G 开始。各组写互不相交的半开区间。输出布局按真实 stride 寻址，越界行由原有访问掩码屏蔽。列补到二次幂后，现有归约掩码用对应运算的中性值处理尾列。调用包装器检查输出 stride 和存储别名。非规则布局与不满足后端合法性的图保留原路径。
