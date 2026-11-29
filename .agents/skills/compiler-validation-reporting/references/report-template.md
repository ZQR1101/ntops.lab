# Compiler Validation Report Template

Use this structure for a Chinese compiler validation report.

## 编译器验证报告

### 结论

清楚说明已支持、部分支持、不支持的范围。

### 验证范围

- 源语言：
- IR 路径：
- 后端：
- 算子集合：
- 环境：
- 能力探测：

### 编译链路

`source -> IR -> passes -> final IR -> backend source -> compile -> run`

### Pass Trace

列出每个 pass、输入 IR、输出 IR 变化和引入的信息。

### 正确性结果

| 算子 | 后端 | 编译 | 运行 | 最大误差 | 结论 |
| --- | --- | --- | --- | --- | --- |

### 性能结果

| 算子 | 后端 | shape | dtype | 时间 | baseline | 结论 |
| --- | --- | --- | --- | --- | --- | --- |

### 生成物

列出 IR、源码、日志、JSON metadata 的路径。

### 测试状态

分别列出通过、编译器失败、能力缺失跳过、环境阻塞和未执行项，不用一个“skipped”数字掩盖关键运行时未验证。

### 不足与下一步

列出具体缺口，不要泛泛而谈。
