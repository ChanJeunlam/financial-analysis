---
name: financial-analysis
description: 金融分析师技能：获取美股数据、技术分析、基本面分析、生成 Word 报告（定时任务：每天 9 点推荐 3-5 只股票，画图、输出 Word）
---

# 金融分析师 (Financial Analyst)

该技能用于美股数据分析、技术分析、基本面分析，并生成专业的 Word 报告。

## 核心功能

1.  **数据获取**：获取美股实时和历史数据（价格、成交量、财务数据）
2.  **技术分析**：计算技术指标（MA、MACD、RSI 等）
3.  **基本面分析**：分析财务报表、估值指标
4.  **可视化**：生成股价走势图、技术指标图
5.  **Word 报告**：生成包含图表和分析结论的 Word 文档
6.  **定时推荐**：每天 9 点自动推荐 3-5 只美股

## 使用方式

### 手动运行分析

分析特定股票并生成报告：

```python
python scripts/analyze_stock.py \
  --symbol AAPL \
  --period 1y \
  --output stock_report.docx
```

分析多只股票：

```python
python scripts/batch_analyze.py \
  --symbols AAPL,MSFT,GOOGL,TSLA,NVDA \
  --output tech_stocks_report.docx
```

### 定时任务（每天 9 点推荐）

系统会自动在每天上午 9 点运行推荐任务：

```
每天 9:00 (GMT+8) → 推荐美股（3-5 只） → 分析 → 生成报告
```

## 输出报告格式

Word 报告包含：

1.  **摘要**
   - 股票代码、公司名称、当前价格、涨跌幅
   - 推荐理由、风险评级

2.  **技术面分析**
   - 股价走势图（K 线、成交量）
   - 技术指标（MA、MACD、RSI）
   - 支撑位和阻力位
   - 技术面结论

3.  **基本面分析**
   - 市值、PE、PB、PS
   - 营收增长、利润率
   - 基本面结论

4.  **投资建议**
   - 买入/持有/卖出/观望
   - 目标价位
   - 止损建议

## 依赖说明

需要安装的 Python 包：

```bash
pip install yfinance matplotlib python-docx
```

- **yfinance**：获取雅虎财经数据
- **matplotlib**：生成图表
- **python-docx**：生成 Word 文档

## 数据说明

使用雅虎财经 API 免费数据源，支持：

- 美股（纳斯达克、纽交所）
- 历史价格数据（日线、周线）
- 财务数据（快报、季报）
- 技术指标计算

## 文件结构

```
skills/financial-analysis/
├── SKILL.md              # 本文件
├── scripts/
│   ├── analyze_stock.py  # 单只股票分析
│   ├── batch_analyze.py  # 批量分析
│   ├── recommender.py     # 股票推荐
│   └── report_generator.py # Word 报告生成
├── templates/
│   └── report_template.docx # 报告模板
└── output/               # 生成的报告目录
```

## Cron 配置

自动推荐任务在 OpenClaw 中配置：

```bash
openclaw cron add \
  --name "Stock Recommendation" \
  --cron "0 9 * * *" \
  --tz "Asia/Shanghai" \
  --session isolated \
  --agent financial-analyst \
  --message "请执行每日美股推荐任务：分析市场数据、推荐 3-5 只股票、生成技术面和基本面分析报告"
```

## 注意事项

1. **数据延迟**：免费数据源可能有 15 分钟延迟
2. **市场时间**：美股交易时间注意时差（GMT+8 需考虑）
3. **风险提示**：所有分析仅供参考，不构成投资建议
4. **图表字体**：中文显示需要配置 SimHei 字体
