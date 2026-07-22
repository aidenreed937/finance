---
name: industry-cycle-engines
description: "Use for repeatable A-share industry and company screening when the user asks to classify an industry cycle, build a weekly sector watchlist, compare companies inside one industry, or apply an eight-industry engine framework with public indicators, marginal-change evidence, price/volume confirmation, catalysts, valuation vetoes, and explicit invalidation conditions."
---

# Industry Cycle Engines

## Overview

这个 Skill 用于把 A 股行业与公司筛选从“公司好不好”改为“行业处于哪一段因果链、公司是否边际改善、价格资金是否确认”。稳定部分是八个行业引擎、统一四阶段状态机、周度交易门、数据缺失规则和输出结构；不稳定部分是具体行情、公告、行业数据、政策和结论，每次都必须刷新或由用户提供。

## Non-Negotiables

- 不得跨行业共用一张原始指标评分表；八个行业只能共用阶段定义、价格确认、估值约束、风险控制和输出结构。
- 所有行业引擎都必须映射到同一条因果链：`需求 -> 供给 -> 价格 -> 成本 -> 利润 -> 现金流 -> 资本开支 -> 新供给`。
- 行业状态只能单选输出 `复苏`、`扩张`、`过热`、`衰退` 或 `Unknown`。不得输出“扩张->过热过渡”等混合阶段；过热、衰退等风险放入单独风险字段。
- 主行业口径必须先锁定。用户指定细分行业时，细分行业指数、公司池和财务口径是主证据；宽基、母行业或主题指数只能作为背景，不得混入阶段判断和价格确认。
- 周度候选只允许来自 `复苏` 或 `扩张` 行业；`过热` 降低仓位或仅观察，`衰退` 排除，`Unknown` 降级或排除。
- 公司指标必须看边际改善：环比改善、同比加速、连续改善、预期上修或负面指标收窄；不能只看绝对水平。
- 股价与成交量必须确认；基本面改善但价格资金不确认时，只能列入观察。
- PE/PB 只能作为估值透支或价值陷阱的否决项，不能挽救恶化的基本面。
- 行业之间不横向比较原始指标，只比较各自在本行业、历史或同业样本中的百分位和变化方向。
- 输出必须解释行业阶段、变化证据、催化剂和失效条件，并写清数据日期、来源、口径和缺失项。

## Workflow

1. 明确研究边界：行业、公司池、市场、周度窗口、输出目标、允许的数据源。
2. 锁定主行业口径：确定主行业指数、可用同业池和对照宽基；若只能取得母行业或主题指数，必须标为替代口径并降低价格确认置信度。
3. 刷新或要求用户提供数据；所有相对日期落到绝对日期，周度默认使用最新可得交易日向前 5 个交易日，并保留 4/12/26 周背景窗口。
4. 读取 [industry-state-machine.md](references/industry-state-machine.md)，把行业证据映射到统一因果链并判定阶段。
5. 读取 [eight-engines.md](references/eight-engines.md)，选择对应行业引擎；只使用该行业适用指标。
6. 读取 [data-sources-and-formulas.md](references/data-sources-and-formulas.md)，记录公开数据源、公式、动态基准、数据频率和缺失处理。
7. 读取 [weekly-gate-and-scoring.md](references/weekly-gate-and-scoring.md)，应用准入门、权重、估值否决和排序规则。
8. 读取 [output-template.md](references/output-template.md)，按固定结构输出行业阶段、公司排序、证据表、催化剂和失效条件。
9. 读取 [self-check.md](references/self-check.md)，交付前逐项自检并修正不合格内容。

## Reference Routing

| Need | Read |
|---|---|
| 四阶段状态机、因果链映射、Unknown 规则 | [industry-state-machine.md](references/industry-state-machine.md) |
| 八个行业引擎的核心指标和行业内准入逻辑 | [eight-engines.md](references/eight-engines.md) |
| 周度交易门、排序权重、价格确认、估值否决 | [weekly-gate-and-scoring.md](references/weekly-gate-and-scoring.md) |
| 公开数据源、指标公式、动态基准和缺失处理 | [data-sources-and-formulas.md](references/data-sources-and-formulas.md) |
| 标准交付格式 | [output-template.md](references/output-template.md) |
| 数据审计、口径一致性、投资边界自检 | [self-check.md](references/self-check.md) |
