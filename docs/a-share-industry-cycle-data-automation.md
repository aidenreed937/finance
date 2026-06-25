# A 股产业周期量化数据采集与自动化方案

## 1. 核心结论

产业周期量化需要自己采集一部分数据，但不应该全靠人工。

合理边界是：

```text
原文采集自动化
结构化提取半自动
产业阶段判断人工确认
交易决策人工确认
```

程序负责：

```text
发现信息
下载原文
解析文本
提取关键词和字段
计算市场信号
生成待确认事项
输出周报
```

人负责：

```text
判断政策含义
确认产业阶段
识别技术路线变化
判断公告质量
决定交易动作
```

目标不是做一个全自动交易机器人，而是做：

```text
产业发现系统 + 证据采集系统 + 市场验证系统 + 人工决策工作台
```

数据自动化的第一职责是发现异常，第二职责才是整理证据。不能只围绕已有产业做采集，否则会错过新主线。

## 2. 数据层分工

### 2.1 Tushare Pro

定位：

```text
结构化市场数据库
```

适合覆盖：

```text
A 股日线行情
复权因子
指数行情
行业/概念基础数据
每日指标：PE、PB、PS、市值、换手率
财务报表
财务指标
分红送股
龙虎榜
融资融券
沪深港通
基金/ETF 基础数据
部分宏观数据
部分公告元数据
```

可支持：

```text
市场流动性状态
行业/概念相对强度
成交额变化
估值分位
财务质量过滤
股息率/分红过滤
融资余额变化
指数趋势
个股候选池
```

不足：

```text
全球龙头 CapEx
海外公司财报指引
产业链订单
产品价格
库存
产能利用率
渗透率
行业协会月度数据
政策文件语义
公司调研纪要质量
供应链客户认证
```

结论：

```text
Tushare Pro 能覆盖 60%-70% 的基础结构化数据。
产业证据和全球证据需要额外补充。
```

### 2.2 巨潮/交易所

定位：

```text
A 股公告和财报原文来源
```

重点采集：

```text
年报
半年报
季报
业绩预告
业绩快报
重大合同
定增
减持
回购
并购重组
风险提示
投资者关系活动记录
```

主要来源：

```text
巨潮资讯
上交所公告
深交所公告
北交所公告
Tushare Pro 公告接口
AkShare 部分公告接口
```

自动化程度：

```text
公告列表：高
原文下载：高
公告类型识别：中高
关键内容提取：中
公告质量判断：人工确认
```

### 2.3 海外 IR / SEC

定位：

```text
全球产业周期证据来源
```

重点采集：

```text
10-K
10-Q
8-K
年报
XBRL 财务字段
收入分部
资本开支
经营现金流
库存
管理层讨论
财报电话会摘要
Investor Presentation
Shareholder Letter
```

重点跟踪公司：

```text
AI：
  Nvidia、Microsoft、Meta、Google、Amazon、AMD、Broadcom

半导体：
  TSMC、ASML、Applied Materials、Lam Research、Samsung

新能源：
  Tesla、宁德时代、比亚迪、隆基、通威、阳光电源

消费电子：
  Apple、立讯精密、歌尔股份、舜宇光学、京东方
```

CapEx 相关字段：

```text
Capital Expenditures
Payments to Acquire Property, Plant, and Equipment
Property and Equipment Additions
Purchase of Property and Equipment
```

自动化程度：

```text
SEC filings：高
XBRL 字段提取：高
海外 IR 页面：中
财报电话会文字：中
财报指引语义判断：人工或 LLM 辅助
```

### 2.4 手工表

定位：

```text
主观判断数据库
```

必须保留人工维护，因为以下内容不适合完全自动化：

```text
政策含义判断
产业路线变化
公司公告可信度
订单质量
收入和利润兑现能力
产业阶段确认
交易状态确认
```

建议字段：

```text
产业名称
当前阶段
核心驱动
关键领先指标
A 股受益环节
代表公司
估值锚
最新证据
主要风险
交易状态：观察/试仓/主仓/减仓/退出
人工结论
更新时间
```

## 3. 自动化采集流程

### 3.1 每周产业发现流程

产业发现流程用于回答“本周哪些方向值得新建观察假设”。

```text
更新全市场行情、行业指数和概念指数
  ↓
计算行业相对强度和成交额占比变化
  ↓
抓取政策文件、公告关键词、海外龙头财报和 CapEx 变化
  ↓
生成 discovery_candidates
  ↓
按异常来源和跨源匹配程度排序
  ↓
进入人工确认队列
  ↓
确认后进入产业观察池
```

扫描清单：

```text
行业强度：
  相对沪深 300 强度排名进入前 10%
  或新进入前 20%

成交额异常：
  行业成交额占比较 20 日均值上升 50%
  或单周成交额占比翻倍

全球证据：
  海外龙头 CapEx 指引上修
  收入分部或订单指引改善
  库存去化或价格改善

政策证据：
  近一个月政策文件主题聚类频次上升
  有财政、项目、采购或试点落地

A 股公告：
  “首次”“新客户”“新产线”“重大合同”“认证通过”等关键词集中出现
```

发现候选不等于交易候选。发现候选只说明需要建立观察假设，必须经过证据验证和市场验证。

### 3.2 公告采集流程

```text
每天定时拉公告列表
  ↓
按公司、行业、关键词过滤
  ↓
下载 PDF/HTML 原文
  ↓
解析标题、日期、公司、公告类型
  ↓
提取关键句
  ↓
写入本地数据库
  ↓
生成需要人工阅读的队列
```

重点关键词：

```text
订单
合同
产能
扩产
客户
认证
毛利率
价格
库存
资本开支
海外
国产替代
AI
算力
机器人
低空
储能
半导体设备
创新药
出海
首次
新客户
新产线
重大合同
认证通过
```

### 3.3 海外数据采集流程

```text
定时拉 SEC filings / 公司 IR
  ↓
识别 10-K、10-Q、8-K、Investor Presentation
  ↓
提取 CapEx、收入分部、库存、现金流
  ↓
提取管理层展望和风险描述
  ↓
映射到产业链环节
  ↓
形成全球产业证据
  ↓
进入人工确认队列
```

### 3.4 手工表更新流程

```text
程序生成候选证据
  ↓
人工阅读重点原文
  ↓
更新产业阶段、估值锚、交易状态
  ↓
系统重新生成产业分层结论
  ↓
输出周报和交易观察清单
```

### 3.5 跨源证据对齐流程

单条事件只进入证据库，不直接升级为产业信号。产业信号需要跨源对齐。

```text
单条公告：
  某公司公告 AI 服务器订单
  -> 只作为公司级证据

跨源对齐：
  海外云厂商 CapEx 上修
  + 多家 A 股公司同周公告订单或产能扩张
  + 行业成交额占比突破
  + 龙头相对强度转正
  -> 升级为产业级信号
```

对齐维度：

```text
时间窗口：
  同一周、同一月、同一财报季

来源数量：
  至少 2 类来源，优先 3 类以上

证据方向：
  资料侧、市场侧、公司侧方向一致

产业链覆盖：
  上游、中游、下游至少 2 个环节出现变化
```

## 4. 系统模块设计

整体结构：

```text
source_registry
  数据源配置：巨潮、交易所、SEC、政策网站、公司 IR

document_fetcher
  抓公告、财报、政策、IR 文件

document_store
  保存原文 PDF/HTML/TXT

parser
  提取标题、日期、公司、公告类型、正文

extractor
  提取关键词、财务字段、CapEx、订单、产能、客户、风险

mapper
  映射到产业、公司、A 股标的

review_queue
  生成待人工确认事项

signal_table
  形成产业证据和市场信号

weekly_report
  输出周报
```

## 5. 本地数据表设计

最小表结构：

```text
documents
  id
  source
  title
  url
  publish_date
  company
  doc_type
  raw_path
  text_path
  hash

document_events
  doc_id
  event_type
  company
  industry
  keyword
  extracted_value
  confidence

industry_watchlist
  industry
  stage
  valuation_anchor
  manual_status
  updated_at
  notes

company_industry_map
  symbol
  company
  industry
  segment
  revenue_exposure
  confidence

industry_signals
  date
  industry
  signal_type
  value
  source
  note

review_items
  id
  priority
  industry
  company
  reason
  status
  decision

discovery_candidates
  id
  candidate_name
  source_type
  trigger_reason
  related_industry
  related_company
  signal_date
  status
  decision

leading_indicators
  id
  industry
  indicator_name
  source
  frequency
  lead_time
  direction
  latest_value
  updated_at

cross_source_signals
  id
  industry
  signal_name
  evidence_refs
  source_count
  time_window
  conclusion
  confidence
  created_at

falsification_rules
  id
  industry
  rule_name
  trigger_condition
  action
  status
```

## 6. MVP 版本

第一版不要做复杂爬虫和大平台。MVP 目标是把信息流跑通。

### 6.1 数据源

```text
Tushare Pro：
  公告元数据、行情、估值、财务、指数、两融、ETF

巨潮/交易所：
  下载重点公告原文

SEC EDGAR：
  拉全球龙头 filings 和 XBRL 字段

手工 CSV/YAML：
  产业阶段、政策判断、关键产业指标
```

### 6.2 本地存储

```text
DuckDB
Parquet
Markdown
CSV/YAML
```

### 6.3 输出

每日简报：

```text
新增发现候选
新增重点公告
重点产业证据
异常成交额行业
龙头强度变化
需要人工确认事项
```

每周周报：

```text
本周市场状态
流动性状态
新增产业发现候选
跨源证据对齐结果
升温产业
退潮产业
产业阶段变化
领先指标变化
证伪条件触发
候选股票
持仓风险
需要人工确认的交易动作
```

示例：

```text
本周新增产业证据：
  AI 算力：Nvidia CapEx 指引上修，A 股光模块龙头成交额放大。
  机器人：多家公司公告新订单，但收入占比仍低。

需要人工确认：
  某公司公告“大模型服务器订单”，需确认订单金额和利润率。
  某政策文件提到低空经济，需判断是否有财政/订单落地。

交易状态建议：
  AI 算力：阶段 2，继续跟踪主仓。
  低空经济：阶段 1，观察/小仓。
```

## 7. 自动化边界

适合自动化：

```text
公告发现
原文下载
文本解析
关键词提取
财务字段提取
CapEx 跟踪
行业强度计算
估值分位计算
周报生成
```

不适合完全自动化：

```text
政策含义判断
产业阶段最终确认
技术路线胜负
公司公告真实性判断
订单质量判断
是否重仓
是否退出
```

## 8. 推荐技术选型

```text
语言：
  Python

数据处理：
  Polars
  DuckDB
  Parquet

文档解析：
  PDF 文本提取
  HTML 解析
  正则 + 关键词
  后续可加 LLM 摘要

任务调度：
  cron
  APScheduler

报告：
  Markdown

看板：
  Streamlit
  或后续接入现有本地面板
```

## 9. 和研究框架的关系

这套数据自动化系统服务于产业周期量化框架。

对应关系：

```text
Tushare Pro：
  支撑市场状态、估值、财务、行业强度。

巨潮/交易所：
  支撑 A 股公司证据、订单、产能、风险事件。

海外 IR/SEC：
  支撑全球共振产业周期和 CapEx 证据。

手工表：
  承载产业阶段、政策判断、估值锚、交易状态。
```

最终目标：

```text
让程序低成本覆盖大量信息，
让人工只处理真正需要判断的关键证据。
```

## 10. 下一步实施清单

第一步：建立本地目录。

```text
data/raw_documents/
data/parsed_documents/
data/parquet/
research/industries/
reports/daily/
reports/weekly/
config/sources.yaml
config/industry_watchlist.yaml
```

第二步：接入 Tushare Pro。

```text
拉取 A 股日线
拉取每日估值指标
拉取财务指标
拉取指数行情
拉取两融数据
拉取公告元数据
```

第三步：做公告原文下载。

```text
按公告元数据下载 PDF/HTML
保存 hash，避免重复下载
提取文本
按关键词打标签
生成 review_items
```

第四步：接 SEC EDGAR。

```text
维护海外公司列表
定时拉 filings
提取 CapEx、收入、现金流、库存
生成全球产业证据
```

第五步：建立产业手工表。

```text
产业名称
阶段
估值锚
核心指标
领先指标
A 股映射
证伪条件
交易状态
人工结论
```

第六步：建立发现和跨源对齐规则。

```text
行业强度异常规则
成交额占比异常规则
公告关键词聚合规则
海外 CapEx 变化规则
跨源证据升级规则
证伪条件触发规则
```

第七步：生成第一版周报。

```text
市场状态
流动性状态
新增发现候选
新增证据
跨源信号
升温产业
退潮产业
领先指标变化
证伪提醒
人工确认队列
候选交易计划
```

## 11. 最终原则

```text
不要把自动化理解成自动交易。
先把自动化用于信息发现、证据整理和风险提示。
产业阶段和交易动作必须保留人工确认。
```

这套系统的价值是：

```text
更早发现全球产业证据
更系统跟踪 A 股映射
更快验证资金是否开始定价
更少遗漏重大公告和风险
更稳定输出研究周报
```

长期目标：

```text
把产业研究从临时阅读，变成可积累、可回溯、可复盘、可程序化辅助的研究系统。
```
