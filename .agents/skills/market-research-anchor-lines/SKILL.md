---
name: market-research-anchor-lines
description: "Use for dynamic A-share market, sector, index, theme, and style research when the user asks to analyze recent market changes, judge rebound quality, identify style rotation, assess whether a sector has bottomed, or produce a structured market view. The skill applies a six-anchor framework covering macro/policy/liquidity, turnover, margin financing, style rotation, capital flows, and technicals plus valuation. It requires refreshed or user-provided data and must not reuse stale example values as facts."
---

# Market Research Anchor Lines

## Overview

这个 Skill 用于把市场研究从“观点复述”变成“动态证据链诊断”。稳定部分是研究框架、指标口径、评分和输出结构；不稳定部分是行情数据、政策事件、估值、资金流和结论，每次都必须重新获取或要求用户提供。

## Non-Negotiables

- 不得把历史示例中的任何成交额、两融余额、板块涨跌幅、资金流、估值、技术指标或结论当作当前事实。
- 研究日期、市场对象、数据来源和数据时间戳必须写清楚。
- 指标优先使用动态基准：滚动均值、分位数、相对收益、连续变化天数、历史估值分位，而不是固定绝对阈值。
- “主力资金”“北向资金”“ETF 申赎”“融资资金”只能作为资金行为线索；它们的口径随数据源变化，不等于真实机构行为本身。
- 若数据缺失或来源口径冲突，必须明确标注不确定性，并降低对应锚线置信度。
- 结论生成前必须先做数据审计：统一日期窗口、核对单位换算、确认每个核心判断能回链到原始数据。
- 用户说“最近一个月/过去一个月”时，默认指截至最新可得交易日向前滚动一个自然月；起点落在非交易日时用最近可得交易日对齐。不得改写为“本月以来”“月初至今”或“6-7 月”。
- 日期边界必须用日历或交易日数据核验；不得凭记忆判断某天是否为周末或交易日。
- 市场阶段字段只能单选输出 `进攻`、`偏强震荡`、`结构性行情`、`偏防御` 或 `出清`；括号解释、接近某阶段、局部反弹等只能写在主导矛盾或风险字段。
- 最终输出只能保留一个综合分。正文、数据审计、市场阶段和评分表中的综合分必须完全一致；不一致时先修正，不得交付。
- 默认用中文输出，除非用户明确要求其他语言。

## Workflow

1. 明确研究对象和窗口：市场、指数、行业、主题、个股池、起止日期、输出深度。
2. 解析相对日期：把“最近一个月/过去一个月”转换为最新可得交易日往前滚动一个自然月的绝对日期区间；用日历或交易日数据核验起止日，若用户要求约一个月交易日，则使用最近 20-22 个交易日并写明。
3. 获取或要求用户提供最新数据。查询工具时必须传入明确起止日期；不要用“2026 年 6-7 月”“本月以来”等模糊查询替代滚动区间。
4. 先做数据审计：把相对日期转换为绝对日期，确认所有数据使用同一研究窗口；逐项记录原始值、原始单位、换算值、换算规则和数据日期。
5. 读取 [framework-and-indicators.md](references/framework-and-indicators.md)，按六根锚线整理证据。
6. 读取 [scoring-rules.md](references/scoring-rules.md)，为每根锚线给出 1-5 分、置信度和权重。
7. 读取 [output-template.md](references/output-template.md)，按固定结构输出研究报告。
8. 读取 [self-check.md](references/self-check.md)，在交付前逐项自检并修正不合格内容。
9. 做反证检查：列出哪些数据会推翻当前结论，以及后续需要盯住的指标。

## Data Freshness Checklist

每次分析前至少确认：

- 研究窗口是否完整覆盖用户要求的交易日。
- “最近一个月/过去一个月”是否被解析为滚动区间；例如最新交易日为 2026-07-21 时，目标窗口应约为 2026-06-21 至 2026-07-21，并按交易日可得性调整。
- 起止日的星期和交易日状态是否已用日历或交易日数据核验；若自然月起点本身是交易日，不得误判为非交易日并顺延。
- 相对日期是否已落到唯一的绝对起止日期；不同来源返回的“近 1 月”“本月以来”“区间累计”不得混用，除非明确标注。
- 指数、板块、个股、估值、资金流数据是否同一口径或已标注差异。
- 金额、比例、点位、估值倍数等单位是否逐项核对；亿元转万亿元必须除以 10000，百分比和小数不得混写。
- 每个核心结论是否能追溯到至少一条原始数据或用户提供数据；没有证据的内容只能写为假设或待验证。
- 日频数据是否为最新交易日收盘后数据；两融、ETF 申赎等延迟发布数据是否标注滞后。
- 涉及“最近”“今天”“过去一个月”等相对日期时，把实际日期区间写成绝对日期。
- 最终综合分、评分表复算、数据审计摘要和市场阶段是否只出现一套一致结果。

## Reference Routing

| Need | Read |
|---|---|
| 六根锚线、指标清单、动态口径 | [framework-and-indicators.md](references/framework-and-indicators.md) |
| 评分、权重、结论映射、反证逻辑 | [scoring-rules.md](references/scoring-rules.md) |
| 最终报告结构和表格模板 | [output-template.md](references/output-template.md) |
| 交付前自检、证据一致性、口径风险 | [self-check.md](references/self-check.md) |
