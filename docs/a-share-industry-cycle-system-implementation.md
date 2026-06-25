# A 股产业周期量化系统实现方案

## 1. 实现目标

本系统不是一开始做自动交易平台，而是先做前后端分离的程序化研究工作台：

```text
产业发现系统 + 产业周期研究数据库 + 证据链管理 + 市场验证看板 + 人工确认队列 + 交易计划辅助
```

核心目标：

```text
所有关键数据入库
所有原文可追溯
所有产业发现有来源
所有产业判断有证据链
所有交易计划有预设退出和证伪条件
所有交易计划可复盘
所有人工结论可版本化
```

系统要支持的问题：

```text
当前市场流动性状态如何？
哪些新产业或新主题正在异常升温？
哪些产业正在升温？
哪些产业进入主线确认或扩散阶段？
哪些产业开始退潮？
某个产业判断依据来自哪些公告、财报、政策和市场信号？
某只股票在产业链中处于什么环节？
当前估值在历史和行业中贵不贵？
本周应该观察、试仓、加仓、减仓还是退出？
```

## 2. 总体架构

推荐采用前后端分离架构：

```text
Frontend：React / Next.js / Vue
Backend：FastAPI / NestJS
主数据库：PostgreSQL
分析仓库：DuckDB + Parquet
原文归档：本地文件 / 对象存储
```

个人本地版建议优先：

```text
React + FastAPI + PostgreSQL + DuckDB/Parquet
```

PostgreSQL 负责研究系统主库：

```text
产业、公司、证据、人工判断、交易计划、长文本、版本记录、全文搜索、API 查询
```

DuckDB/Parquet 负责分析计算仓库：

```text
行情大表、估值分位、行业强度、批量统计、回测数据
```

原文文件仍然需要归档：

```text
公告 PDF、HTML、SEC filings、原始 JSON、政策原文
```

原因是这些内容体积大、格式复杂，不适合只放数据库。数据库保存元数据、文本、摘要、路径和 hash。

系统分层：

```text
1. 原始层 Raw Layer
2. 标准层 Standard Layer
3. 特征层 Feature Layer
4. 决策层 Decision Layer
5. API 层 API Layer
6. 前端工作台 UI Layer
7. 报告层 Report Layer
```

对应职责：

```text
原始层：
  保存原始 JSON、PDF、HTML、TXT、CSV。

标准层：
  清洗为统一口径的行情、财务、估值、公告元数据。

特征层：
  计算流动性状态、行业强度、估值分位、公告事件、产业信号。

决策层：
  保存产业阶段、人工判断、交易计划、复盘记录。

API 层：
  提供产业库、证据中心、人工确认队列、市场信号、交易计划等接口。

前端工作台：
  提供产业研究、证据链、数据看板、人工确认和交易计划管理。

报告层：
  输出每日简报、每周研究报告、待确认事项。
```

## 3. 目录结构

建议目录：

```text
backend/
  app/
    api/
    core/
    models/
    schemas/
    services/
    ingestion/
    parsers/
    extractors/
    scoring/
    reporting/
    tasks/
  migrations/
  tests/

frontend/
  src/
    pages/
    components/
    lib/
    routes/

data/
  raw_documents/
    cninfo/
    exchange/
    sec/
    policy/
  parsed_documents/
  parquet/
    market/
    valuation/
    financial/
    industry/
    signals/
    backtest/

reports/
  daily/
  weekly/

config/
  sources.yaml
  tracked_companies.yaml
  tracked_industries.yaml
```

如果部署为本地单机，也可以用 Docker Compose 管理：

```text
postgres
backend
frontend
worker
```

第一版不需要多用户权限、复杂工作流和自动下单。

## 4. 数据源分工

### 4.1 Tushare Pro

定位：

```text
基础结构化市场数据库
```

采集：

```text
A 股日线
复权因子
指数行情
行业/概念基础数据
每日估值指标
财务报表
财务指标
分红
融资融券
基金/ETF 基础数据
公告元数据
```

用途：

```text
市场状态
流动性状态
行业相对强度
估值分位
财务质量过滤
个股候选池
```

### 4.2 巨潮/交易所

定位：

```text
A 股公告、财报、重大事项原文来源
```

采集：

```text
年报、半年报、季报
业绩预告、业绩快报
重大合同
定增、减持、回购
并购重组
风险提示
投资者关系活动记录
```

用途：

```text
验证订单
验证产能
验证客户
识别风险事件
识别资本开支
识别产业链真实暴露
```

### 4.3 海外 IR / SEC

定位：

```text
全球产业周期证据来源
```

采集：

```text
10-K
10-Q
8-K
XBRL 财务字段
Investor Presentation
Shareholder Letter
财报电话会摘要
```

重点字段：

```text
CapEx
收入分部
库存
现金流
管理层展望
订单或需求指引
```

用途：

```text
判断全球共振
识别全球龙头资本开支
确认产业需求是否真实
映射 A 股供应链受益环节
```

### 4.4 手工表

定位：

```text
人工维护的主观判断和产业阶段确认
```

在前后端系统里，手工表不再以 YAML/Markdown 为主，而是以前端表单和 PostgreSQL 表为主。

保存：

```text
产业阶段
政策判断
估值锚
核心领先指标
A 股受益环节
交易状态
人工结论
长文本研究记录
证据引用
```

原因：

```text
政策语义、产业路线、订单质量、技术路线胜负不能完全交给程序。
```

可选保留 Markdown 导出：

```text
用于报告归档、离线阅读、版本 diff。
但系统主数据以数据库为准。
```

## 5. 前端工作台模块

### 5.1 Dashboard

展示：

```text
市场状态
流动性状态
新增发现候选
升温产业
退潮产业
跨源信号
领先指标变化
待确认事项
候选交易计划
风险提醒
```

目标：

```text
每天打开后先判断今天是否值得承担风险，以及哪些产业需要关注。
```

### 5.2 产业库 Industries

列表字段：

```text
产业名称
当前阶段
交易状态
估值锚
产业分层结论
市场强度
产业方向
最新证据时间
证伪状态
风险等级
更新时间
```

操作：

```text
新增产业
编辑阶段
编辑估值锚
维护核心驱动
关联证据
生成交易计划
```

### 5.3 发现候选 Discovery

展示程序每周扫描出的新产业、新主题或异常方向。

列表字段：

```text
候选名称
异常来源：行业强度 / 成交额 / 政策 / 公告 / 海外 CapEx
触发原因
关联产业
关联公司
信号日期
跨源匹配数量
状态：待确认 / 观察 / 已进入产业库 / 排除
```

人工动作：

```text
建立观察假设
关联已有产业
新建产业
加入证据收集
排除并记录原因
```

### 5.4 产业详情 Industry Detail

页面区块：

```text
生命周期阶段
产业链地图
全球证据
A 股映射
领先指标
跨源证据
估值锚
市场验证
代表公司
风险
证伪条件
交易计划
阶段变化历史
复盘记录
```

核心目标：

```text
把产业逻辑、市场信号、估值判断和交易计划放在一个页面。
```

### 5.5 证据中心 Evidence

管理：

```text
公告
财报
SEC filings
政策文件
新闻/研报摘要
公司调研记录
```

能力：

```text
全文搜索
按产业过滤
按公司过滤
按事件类型过滤
按来源过滤
按日期过滤
查看原文
查看提取事件
人工确认/驳回
```

### 5.6 人工确认队列 Review Queue

程序自动发现的信息先进入队列：

```text
发现候选
订单事件
CapEx 变化
重大合同
扩产
客户认证
风险提示
减持/回购
政策事件
财务异常
```

人工动作：

```text
确认
驳回
标记重要
关联产业
关联公司
生成产业信号
生成研究笔记
生成交易计划
```

### 5.7 公司库 Companies

展示：

```text
公司基础信息
产业暴露
所在产业链环节
财务指标
估值指标
公告事件
风险事件
相关研究笔记
```

目标：

```text
避免“产业很大但公司不受益”的误判。
```

### 5.8 交易计划 Trade Plans

管理：

```text
观察
试仓
加仓
持有
减仓
退出
```

每个计划必须记录：

```text
交易理由
关联证据
入场条件
目标仓位
加仓条件
减仓条件
失效条件
退出条件
证伪条件
风险点
复盘结果
```

第一版只做交易计划记录，不做自动下单。

### 5.9 复盘 Reviews

支持：

```text
每周复盘
产业阶段变化复盘
交易计划复盘
判断错误归因
证据有效性复盘
框架季度复盘
```

目标：

```text
把判断从事后印象变成可追溯的研究资产。
```

## 6. 后端模块

### 6.1 ingestion

职责：

```text
Tushare 数据采集
巨潮/交易所公告采集
SEC/海外 IR 采集
政策网站采集
```

### 6.2 parsers

职责：

```text
PDF 文本解析
HTML 文本解析
XBRL 解析
公告类型识别
表格提取
```

### 6.3 extractors

职责：

```text
关键词事件提取
CapEx 提取
订单/产能/客户/风险提取
财务摘要提取
LLM 辅助摘要
```

### 6.4 discovery

职责：

```text
行业强度异常扫描
成交额占比异常扫描
政策主题聚类
公告关键词聚合
海外 CapEx 和财报指引变化扫描
生成发现候选
```

### 6.5 signal_engine

职责：

```text
跨源证据对齐
领先指标更新
阶段切换候选识别
证伪条件触发
产业信号生成
```

### 6.6 scoring

职责：

```text
市场状态判断
决定性规则检查
产业方向判断
产业强度计算
估值分位
个股执行条件检查
风险状态判断
```

### 6.7 research

职责：

```text
产业阶段管理
估值锚管理
人工结论管理
证据链管理
产业链映射管理
证伪规则管理
```

### 6.8 reporting

职责：

```text
每日简报
每周报告
发现候选报告
产业状态报告
交易计划报告
复盘报告
```

### 6.9 tasks

职责：

```text
定时任务
增量更新
派生指标重算
失败重试
任务日志
```

## 7. 数据库核心表

数据库主库推荐 PostgreSQL。长文本使用 `TEXT`，半结构化字段使用 `JSONB`，全文搜索可使用 PostgreSQL full-text search。

行情、估值、财务等大批量分析数据可以同时落 Parquet，由 DuckDB 读取计算。

### 7.1 industries

保存产业主数据。

```text
id
name
slug
description
core_driver
valuation_anchor
current_stage
trade_status
direction_status
strength_status
falsification_status
risk_level
created_at
updated_at
```

### 7.2 companies

保存公司主数据。

```text
id
symbol
name
exchange
list_date
status
created_at
updated_at
```

### 7.3 company_industry_exposures

保存公司产业链暴露。

```text
id
company_id
industry_id
segment
revenue_exposure
confidence
evidence_note
exposure_type
updated_at
```

说明：

```text
产业很大不代表公司受益。
该表用于判断公司是否真的暴露在产业链关键环节。
```

### 7.4 documents

保存原文元数据。

```text
id
source
title
url
publish_date
company
symbol
doc_type
industry
raw_path
text_path
hash
content_text
summary
tags
created_at
updated_at
```

用途：

```text
保证每条证据可追溯到原文。
```

### 7.5 document_events

保存从公告、财报、政策、IR 中提取出的事件。

```text
id
doc_id
event_type
company
symbol
industry
keyword
extracted_value
unit
confidence
evidence_text
created_at
```

事件类型：

```text
order
capacity
capex
price_change
customer_certification
risk_warning
shareholder_reduction
buyback
dividend
guidance
margin_change
inventory_change
```

### 7.6 evidence_items

保存经过人工确认或程序高置信提取的证据。

```text
id
industry_id
company_id
document_id
event_id
evidence_type
title
content_text
importance
status
confirmed_by
confirmed_at
created_at
```

状态：

```text
pending
confirmed
rejected
archived
```

### 7.7 discovery_candidates

保存系统扫描出的新产业、新主题或异常方向。

```text
id
candidate_name
source_type
trigger_reason
related_industry_id
related_company_id
signal_date
source_refs
cross_source_count
status
decision
created_at
updated_at
```

状态：

```text
pending
watching
converted_to_industry
rejected
```

### 7.8 daily_bars

保存日线行情。

```text
trade_date
symbol
open
high
low
close
volume
amount
adj_factor
```

存储建议：

```text
PostgreSQL 保存近期查询所需数据。
Parquet 保存全量历史。
DuckDB 负责批量分析。
```

### 7.9 daily_valuation

保存每日估值。

```text
trade_date
symbol
pe
pb
ps
market_cap
turnover_rate
dividend_yield
```

### 7.10 financial_metrics

保存财务指标。

```text
report_period
symbol
revenue
revenue_yoy
net_profit
net_profit_yoy
gross_margin
roe
operating_cashflow
debt_ratio
```

### 7.11 industry_stage_history

保存产业阶段历史。

```text
id
industry_id
stage
trade_status
valuation_anchor
conclusion
reason
evidence_refs
falsification_refs
valid_from
created_by
created_at
```

产业阶段：

```text
0 观察
1 主线确认
2 扩散加速
3 高位分化
4 退潮
```

交易状态：

```text
observe
trial
main
reduce
exit
```

### 7.12 industry_signals

保存产业信号。

```text
date
industry
signal_type
value
source
direction
note
```

信号类型：

```text
relative_strength
turnover_share
limit_up_count
capex_up
order_up
policy_event
valuation_percentile
fund_flow
```

### 7.13 leading_indicators

保存每个产业的领先指标定义和最新状态。

```text
id
industry_id
indicator_name
source
frequency
lead_time
direction
latest_value
latest_date
status
updated_at
```

### 7.14 cross_source_signals

保存跨源证据组合后的产业级信号。

```text
id
industry_id
signal_name
time_window
evidence_refs
source_count
direction
conclusion
confidence
created_at
```

### 7.15 falsification_rules

保存产业判断的证伪条件。

```text
id
industry_id
rule_name
trigger_condition
action
status
last_checked_at
triggered_at
related_evidence_ids
created_at
updated_at
```

动作：

```text
watch
reduce
exit
recheck_stage
```

### 7.16 research_notes

保存人工研究判断。

```text
id
date
industry_id
company_id
note_type
title
content_text
conclusion
confidence
related_doc_ids
author
created_at
```

### 7.17 trade_plans

保存交易计划，不等于自动下单。

```text
id
date
industry_id
company_id
action
reason
target_position
entry_condition
add_condition
reduce_condition
invalidation_condition
exit_condition
falsification_condition
status
related_evidence_ids
pre_trade_assumption
post_trade_review
created_at
updated_at
```

动作：

```text
observe
buy_trial
add
hold
reduce
exit
```

### 7.18 review_items

保存待人工确认事项。

```text
id
priority
industry_id
company_id
reason
source_doc_id
source_event_id
item_type
status
decision
created_at
updated_at
```

用途：

```text
把程序发现的信息变成人工处理队列。
```

类型：

```text
discovery_candidate
evidence_confirmation
stage_change_candidate
trade_plan_candidate
falsification_alert
```

### 7.19 weekly_reviews

保存每周复盘。

```text
id
week_start
week_end
title
content_text
market_state_summary
industry_changes
trade_plan_summary
lessons
created_at
updated_at
```

## 8. 证据链设计

系统核心不是只存最终结论，而是保留证据链：

```text
发现候选 -> 原文 -> 提取事件 -> 跨源信号 -> 人工判断 -> 交易计划 -> 复盘结果
```

例子：

```text
Nvidia 财报 CapEx 上修
  -> document_events.capex
  -> industry_signals.capex_up
  -> cross_source_signals：与 A 股订单公告和行业成交额突破对齐
  -> research_notes：AI 算力全球需求继续确认
  -> industry_stage_history：记录 AI 算力进入阶段 2
  -> industries.current_stage：更新当前阶段
  -> trade_plans：记录继续持有光模块/服务器核心标的，以及退出和证伪条件
```

系统后续应该能回答：

```text
当时为什么认为某产业处于阶段 2？
依据是哪几份公告、财报或政策？
当时估值分位是多少？
市场强度是否确认？
证伪条件当时是什么？
后来判断对了吗？
```

## 9. 自动化流程

### 9.1 每日流程

```text
1. 更新 Tushare 行情、估值、指数、两融、公告元数据
2. 下载重点公告原文
3. 解析公告文本
4. 提取关键词事件
5. 更新行业强度、成交额占比和流动性状态
6. 扫描发现候选
7. 检查领先指标和证伪条件
8. 生成待人工确认事项
9. 前端 Dashboard 展示市场状态、发现候选、升温产业和待确认事项
10. 输出每日简报
```

### 9.2 每周流程

```text
1. 更新产业强度排名
2. 更新估值分位
3. 汇总新增发现候选
4. 汇总新增产业证据
5. 做跨源证据对齐
6. 汇总领先指标变化和退潮信号
7. 检查阶段切换候选和证伪触发
8. 在前端更新产业阶段和交易状态
9. 生成交易观察清单
10. 输出每周研究报告
11. 写入 weekly_reviews
```

### 9.3 季度流程

```text
1. 更新财报数据
2. 提取收入、利润、毛利率、现金流变化
3. 对照产业阶段判断是否兑现
4. 更新公司产业暴露和财务质量
5. 复盘交易计划有效性
```

## 10. 分层输出模型 MVP

第一版不要做复杂模型，也不要把所有因子合成单一总分。系统输出分层判断，人负责最终动作。

### 10.1 决定性检查

```text
市场：
  全 A 成交额低于阈值 -> 不开新仓
  跌停家数显著多于涨停家数 -> 不开新仓

产业：
  退潮阶段 -> 不新增交易
  萌芽阶段且无订单或收入证据 -> 只观察

个股：
  ST / 退市风险 / 极低成交额 / 大股东集中减持 -> 排除
```

输出：

```text
通过
不通过，并给出阻断原因
```

### 10.2 流动性状态

```text
输入：
  全 A 成交额 20 日均值 / 60 日均值
  两融余额变化
  指数趋势
  涨跌停结构
  ETF/资金流

输出：
  收缩
  弱平衡
  温和扩张
  亢奋扩张
```

### 10.3 产业方向和产业强度

方向和强度必须分开输出。

```text
产业方向：
  全球 CapEx
  订单和价格
  政策落地
  A 股真实收入暴露

产业强度：
  相对强度
  成交额占比
  龙头走势
  涨停扩散
```

组合解释：

```text
方向向上 + 强度向上 -> 主仓参与候选
方向向上 + 强度下降 -> 观察
方向下降 + 强度向上 -> 主题炒作预警
方向下降 + 强度下降 -> 不关注
```

### 10.4 执行层建议

```text
估值适配：
  低估 / 合理 / 透支

技术确认：
  未确认 / 初步确认 / 强确认

仓位建议：
  观察 / 试仓 / 加仓 / 持有 / 减仓 / 退出
```

最终输出不是一个分数，而是一份结构化结论：

```text
决定性检查：通过 / 不通过
流动性状态：扩张 / 温和 / 弱平衡 / 收缩
产业方向：向上 / 不明 / 向下
产业强度：强 / 中 / 弱
估值适配：低估 / 合理 / 透支
证伪状态：未触发 / 部分触发 / 已触发
执行建议：观察 / 试仓 / 加仓 / 持有 / 减仓 / 退出
主要依据：证据 ID 列表
```

## 11. MVP 实施路径

### 阶段 1：系统骨架和主数据

周期：

```text
2-3 周
```

实现：

```text
搭建 FastAPI 后端
搭建 React 前端
搭建 PostgreSQL
建立基础迁移
实现产业库 CRUD
实现公司库 CRUD
实现公司产业映射 CRUD
实现发现候选基础表
实现领先指标和证伪规则基础表
实现研究笔记和交易计划基础表单
```

产出：

```text
可编辑的产业主数据
可编辑的公司产业映射
可记录的发现候选、人工判断和交易计划
```

### 阶段 2：Tushare 入库与市场看板

周期：

```text
3-5 周
```

实现：

```text
日线行情入库
估值指标入库
财务指标入库
指数行情入库
两融数据入库
公告元数据入库
Parquet 分区存储
DuckDB 批量计算
Dashboard 展示市场状态
发现候选扫描：行业强度和成交额异常
```

产出：

```text
流动性状态
行业强度排序
估值分位
发现候选池
市场 Dashboard
```

### 阶段 3：证据中心和 Review Queue

周期：

```text
1-2 个月
```

实现：

```text
公告原文下载
PDF/HTML 文本解析
关键词事件提取
review_items 人工确认队列
discovery_candidates 人工确认流程
证据中心列表和详情页
人工确认/驳回流程
证据关联产业和公司
```

产出：

```text
产业证据自动发现
产业发现候选闭环
风险事件提醒
公告证据链
人工确认工作流
```

### 阶段 4：产业详情和交易计划

周期：

```text
1-2 个月
```

实现：

```text
产业详情页
产业生命周期阶段历史
产业信号展示
领先指标展示
跨源信号展示
证伪条件管理
公司产业暴露展示
交易计划生成和复盘
每周复盘页面
```

产出：

```text
可日常使用的产业研究工作台
完整证据链到交易计划闭环
可追踪的退出和证伪条件
```

### 阶段 5：海外 IR / SEC

周期：

```text
1-2 个月
```

实现：

```text
海外龙头列表
SEC filings 拉取
XBRL 字段提取
CapEx 跟踪
全球产业证据入库
海外证据与 A 股市场信号对齐
```

产出：

```text
全球共振产业证据
海外 CapEx 变化
产业链映射依据
跨源产业信号
```

### 阶段 6：报告和高级分析

周期：

```text
2-4 周
```

实现：

```text
每日简报
每周研究报告
产业状态报告
候选交易计划报告
发现候选报告
证伪触发报告
估值分位分析
行业强度回看
交易计划复盘分析
```

产出：

```text
可持续复盘的研究报告体系
```

## 12. 自动化边界

适合自动化：

```text
行情更新
估值分位
财务指标更新
公告发现
原文下载
文本解析
关键词提取
CapEx 跟踪
行业强度计算
发现候选生成
跨源证据对齐
证伪条件触发提醒
周报生成
风险提醒
```

不适合完全自动化：

```text
政策含义判断
产业阶段最终确认
技术路线胜负判断
订单质量判断
公司公告真实性判断
是否重仓
是否退出
```

原则：

```text
程序负责发现和整理证据。
人负责判断证据含义。
```

## 13. 技术选型

推荐：

```text
Frontend：
  React / Next.js
  TypeScript
  TanStack Query
  ECharts

Backend：
  FastAPI
  SQLAlchemy / SQLModel
  Alembic
  Pydantic

Database：
  PostgreSQL
  JSONB
  full-text search

Analytics：
  DuckDB
  Parquet
  Polars

Tasks：
  APScheduler / Celery / RQ
  cron 可用于本地简化版

Storage：
  本地文件
  后续可切对象存储

Reports：
  Markdown / HTML 导出
```

不建议第一版使用：

```text
微服务
分布式任务
高频数据库
实时 Level2
全自动交易接口
复杂权限系统
移动端
```

## 14. 风险和难点

主要难点：

```text
数据源稳定性
公告解析质量
字段口径统一
产业映射准确性
人工判断一致性
回测口径真实度
过拟合分层规则
把故事误判为产业周期
```

控制方式：

```text
保留原文
保留证据链
保留人工结论
每周复盘
每季度校准产业阶段
不要让分层规则替代判断
不要过早自动交易
```

## 15. 最终形态

成熟后，系统应该形成：

```text
1. 产业周期库
2. 公司产业链映射库
3. 公告/财报/政策证据库
4. 全球龙头 CapEx 跟踪库
5. 行业强度和估值分位库
6. 人工判断和交易计划库
7. Review Queue 人工确认系统
8. Dashboard 和产业详情页
9. 每日/每周研究报告
10. 可复盘的交易和判断记录
```

最终价值：

```text
更早发现全球产业证据
更系统跟踪 A 股映射
更快验证资金是否开始定价
更少遗漏重大公告和风险
更稳定输出研究周报
更可复盘地改进交易框架
```

## 16. 一句话总结

实现时不要从交易系统开始。

正确路径是：

```text
先做主库和前端工作台，
再做数据入库，
再做证据链，
再做人工确认队列，
再做分层输出和看板，
再做交易计划，
最后才考虑自动执行。
```

系统的第一目标不是自动赚钱，而是：

```text
把产业周期研究从临时阅读，变成可积累、可查询、可验证、可复盘的研究资产。
```
