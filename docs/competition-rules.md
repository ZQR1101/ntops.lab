# 2026 秋季启元人工智能大赛 · 赛题 1-2

核查日为 2026-11-29。下列规则来自秋季官网的公开指南、赛题详情所链接的九齿专文、FAQ、服务器手册以及官网实际提供的守则文件。九齿专文已经补全总指南中写作「待定」的平台。登录后个人的报名、算力审批和可用余额均未核查。[比赛入口](https://www.infinitensor.com/contests/autumn2026) · [官方文档清单](https://www.infinitensor.com/api/site/contests/autumn2026/documents) · [九齿方向全文](https://gxtctab8no8.feishu.cn/docx/Urfpdfuaao6C3exmcRic3jS6nRe)

## 已公布的参赛及评优规则

- 九齿仅限个人报名。需有社区账号、补全个人资料、完成大赛报名并选题。「我的赛题」中出现 1-2 才能确认个人选题成功。公开选题接口在核查时显示 31/40，同一九齿赛题组最多选一道。1-2 有三个获奖席位，一、二、三等奖各一人，含税奖金依次为 10,000、6,000、4,000 元。[大赛指南](https://gxtctab8no8.feishu.cn/docx/GPqidVVauoCijCxqYyLcOYGqnrh) · [选题名额](https://www.infinitensor.com/api/site/contests/autumn2026/challenges) · [九齿方向全文](https://gxtctab8no8.feishu.cn/docx/Urfpdfuaao6C3exmcRic3jS6nRe)
- 对 ntops.lab 算子建立正确性与性能基线，定位瓶颈，允许修改算子实现或增强 NineToothed 编译器。前后比较应使用相同算子、输入规模和评测条件。正确性是一票否决项。综合评审考察跨算子、跨平台的整体性能改善，方法的通用性与可复用性，以及设计合理性、代码质量和可维护性。FAQ Q7 以赛题为评定单位，称需完成题内所有算子；1-2 最终纳入哪些条目，仍应跟踪组委会清单。[九齿方向全文](https://gxtctab8no8.feishu.cn/docx/Urfpdfuaao6C3exmcRic3jS6nRe) · [FAQ](https://gxtctab8no8.feishu.cn/docx/ZIMSd9kueoUJdzxfGKkcXwGrntb)
- 选手可选择英伟达、昇腾、天数智芯、沐曦、摩尔线程、海光中的一个或多个平台开展开发。评委综合六个平台的适配、正确性和性能表现。报告须保留每个平台的实测状态。[九齿方向全文](https://gxtctab8no8.feishu.cn/docx/Urfpdfuaao6C3exmcRic3jS6nRe)

## 日程（北京时间）

| 节点 | 时间 | 交付或动作 |
| --- | --- | --- |
| 预备期 | 2026-11-10 至 11-24 | 熟悉环境 |
| 公布与启动会 | 11-25 12:00、20:00 | 比赛期开始 |
| 中期 | **12-25 24:00 前** | PDF 包含小组名称、成员、赛题、进展，无字数限制。命名为 `<小组名称>_<赛道名称>_中期报告.pdf`，在赛题报名 → 我的赛题提交 |
| 九齿最终提交 | **2027-01-11** | 指南甘特图的提交日，位于 01-12 评审开始的前一天；图中未注明时分 |
| 九齿评审 | 01-12 至 01-25 | 完成评审与获奖统计 |
| 结果公示 | 01-26 至 01-29 | 全赛季结束 |

官网不同层级的机器字段另有时间。公开接口原样返回大赛 `registrationDeadline=2026-12-30 08:00:00`，九齿赛道 `registrationDeadline=2026-12-26 08:00:00`、`reportDeadline=2027-01-15 16:00:00`，赛题 `due_time=2026-12-25 16:00:00`。这些字段未带时区，含义与指南的中期及最终提交节点并不一致。按指南日期提前准备，同时留意个人页面实际开放窗口与公告。不可将 01-29 当作交作品的日期。[指南（第 3 节含图）](https://www.infinitensor.com/api/site/contests/autumn2026) · [大赛报名接口](https://www.infinitensor.com/api/site/contests/autumn2026/registration-availability) · [赛道接口](https://www.infinitensor.com/api/site/contests/autumn2026/tracks) · [赛题接口](https://www.infinitensor.com/api/site/contests/autumn2026/challenges)

## 最终材料

提交目标列作 NineToothed / ntops.lab。九齿分支格式为 `2026-autumn-<GitHub ID>-<赛题号>`，PR 标题格式为 `[2026秋季][赛题号] GitHub ID`。材料须列出算子、硬件与环境，正确性方法及结果，前后性能对照与分析，优化思路、关键改动，在不同算子和硬件的验证，并附本人署名的 HONOR_CODE.md 及 REFERENCE.md。当前工作只在本地准备。[九齿方向全文](https://gxtctab8no8.feishu.cn/docx/Urfpdfuaao6C3exmcRic3jS6nRe)

## 诚信、参考资源与 AI

秋季官网文档列表目前指向路径含 `spring2026` 的 HONOR_CODE.md，文件标题和正文也写「2026 春季」。秋季专文已明确要求署名和引用；签名前需复核秋季适用版本，由参赛人亲自确认。该文件要求赛期独立完成或在明确标注参考的基础上开发，全面真实披露来源，禁止抄袭、违规共享、隐瞒来源、利用平台缺陷及伪造。处罚可包括取消资格或作废成绩。[官网文档列表](https://www.infinitensor.com/api/site/contests/autumn2026/documents) · [官网当前链接的守则原文](https://oss.infinitensor.com/prod/courses/spring2026/HONOR_CODE.md)

REFERENCE.md 由参赛人按实际使用情况填写。有参考时，逐项记录资源名称、链接、借鉴内容及精确位置、参赛人独立修改及优化、许可证及补充说明。无参考的声明包含未参考外部核心代码或思路、未接受第三方技术指导或代码支持等承诺。本项目已使用官方 skill、上游材料和 AI 协助，不应机械套用独立无参考声明。此次核对的 1-2 专文、指南、FAQ 与挂载守则中未发现对生成式 AI 的专门许可、禁用条款、占比上限或必须提交提示词的规则。建议保留 AI 工具、用途、涉及文件、人工核验及引用记录，并在最终提交前核实组委会最新解释。智能体赛道的模型限制属于另一赛道。[官方守则](https://oss.infinitensor.com/prod/courses/spring2026/HONOR_CODE.md) · [九齿方向](https://gxtctab8no8.feishu.cn/docx/Urfpdfuaao6C3exmcRic3jS6nRe) · [FAQ](https://gxtctab8no8.feishu.cn/docx/ZIMSd9kueoUJdzxfGKkcXwGrntb)

## 算力申请与使用

1. 登录 Gitee AI 模力方舟，取得开源中国账号 ID。在本届赛事页的算力申请栏目选英伟达或国产算力、填入账号 ID 后提交。指南称一个工作日内反馈审核结果。公开列表的发放类型为券码。用户已申请英伟达算力，审批结果及额度以个人页面为准。[算力资源](https://www.infinitensor.com/api/site/contests/autumn2026/compute-resources) · [服务器手册](https://gxtctab8no8.feishu.cn/docx/VrNydhPJHoH7VrxM2Cnc7yCXnDd)
2. 获券后在模力方舟工作台的费用中心兑换，再到算力市场选择硬件、镜像、配置与计费方式。手册建议算子开发用 16 GB，列举天数、沐曦、摩尔和英伟达。FAQ 对昇腾指向群精华中的对接老师；本次公开材料未确定海光的分配渠道、六类卡型及可同时获取的配额。申请、到账和设备实测是三个不同阶段。[服务器手册](https://gxtctab8no8.feishu.cn/docx/VrNydhPJHoH7VrxM2Cnc7yCXnDd) · [FAQ](https://gxtctab8no8.feishu.cn/docx/ZIMSd9kueoUJdzxfGKkcXwGrntb)
3. 使用自己的用户目录，避免跨用户访问。手册指定模力方舟公共资源挂载在只读目录 `/mnt/moark-models`，编辑副本使用平台分配的数据空间。合理共享，禁止无关任务等资源滥用；无合理理由持续超过 30 分钟占用 CPU 超 90% 或内存超 80% 也在指南列举范围。违规可依次导致警告及限额、停用三天、永久封禁并取消资格。[指南第 7 节](https://www.infinitensor.com/api/site/contests/autumn2026) · [服务器手册](https://gxtctab8no8.feishu.cn/docx/VrNydhPJHoH7VrxM2Cnc7yCXnDd)

## 后续通知与证据边界

- **主办方明确待定**。性能提升计算规则后续发布。FAQ Q9 要求先用主仓库 pytest，基线暂拟主分支，最终版本另行通知。本地固定 SHA 是用于复现的工程基准。[九齿方向](https://gxtctab8no8.feishu.cn/docx/Urfpdfuaao6C3exmcRic3jS6nRe) · [FAQ](https://gxtctab8no8.feishu.cn/docx/ZIMSd9kueoUJdzxfGKkcXwGrntb)
- **公开材料尚未核实**。未给出六平台权重与缺测计分、最终算子/shape/dtype 清单、聚合和超时规则、正式驱动镜像与测量口径。不得据此自行宣称等权、平均加速比、某个奖项阈值或官方通过。以之后更新的专文、FAQ、赛季公告为准。[赛题专文](https://gxtctab8no8.feishu.cn/docx/Urfpdfuaao6C3exmcRic3jS6nRe) · [FAQ](https://gxtctab8no8.feishu.cn/docx/ZIMSd9kueoUJdzxfGKkcXwGrntb)
