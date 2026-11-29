# 启元赛题 1-2 工作约定

本地开发入口是 [基线与复现步骤](docs/baseline.md)。先核对 lab、编译器、驱动和设备型号。比较两个版本时，在同一台机器保留对照组与实验组的原始记录。

- 涉及提交、中期报告、外部代码或 AI 辅助时，查 [赛题规则](docs/competition-rules.md)，保留参考来源、工具参与范围和本人可复现的验证记录。推送、开 PR、购买算力须由参赛者明确授权。
- 修改算子或编译器前，按项目内 [.agents/skills/ninetoothed-compiler-development/SKILL.md](.agents/skills/ninetoothed-compiler-development/SKILL.md) 选择相应 skill，参照 [架构](docs/architecture.md) 确认受影响的编译层与调用方。
- 正确性沿用官方 spec、参考实现及容差，覆盖边界 shape、dtype 和非对齐长度。避免按测试值或算子名给通用优化开特例。新增用例与原始套件分别报告。
- 上新平台时按 [六平台验证方案](docs/platform-support.md) 检查设备、工具链和实际 kernel 启动。分开统计通过、失败、跳过和未执行，保留退化、异常和失败样本。
- 当前工作范围是 Phase 0。实验优先级及进入实现阶段的条件见 [路线图](docs/roadmap.md)。
