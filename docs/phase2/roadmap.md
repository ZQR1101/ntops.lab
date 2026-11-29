# Phase 2 后续路线

维持显式 opt-in。下一步在官方独占 NVIDIA 机器复测各 shape 的设备时间和端到端时间。使用 Nsight Compute 核对 occupancy、DRAM 流量和实际生效的访存指令。把静态 shape 针对当前输入特化的编译成本纳入选型。

Triton Torch JIT 是本阶段唯一新接通的执行路径。需在第二台 NVIDIA 和其他厂商卡验证后端对掩码、分组资源及非连续 stride 的支持，再评估是否推广到 CUDA native、TileLang 或 AOT。具备更多端到端收益证据后再考虑把部分形状加入默认策略。
