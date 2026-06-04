---
name: deep-research-report
description: 旧版深度研报兼容入口。用户泛称“深度研究报告”“深度研报”但未明确是个股还是行业时使用；触发后先判断任务类型：单一上市公司、个股估值、评级和财务预测转用 equity-deep-research-report；行业、产业链、主题研究转用 industry-deep-research-report；已有 Markdown 只需生成 PDF/HTML 时转用 report-pdf-web。中国金融数据默认同花顺 iFind。
---

# 深度研究报告兼容入口

## 分流规则

本 skill 仅保留为旧版兼容入口。触发后不要直接套旧模板，先判断用户真实意图：

| 用户意图 | 使用 skill |
|---|---|
| 单一上市公司、公司深度、个股估值、投资评级、财务预测、目标价 | `equity-deep-research-report` |
| 行业、产业链、赛道、主题研究、行业上市公司映射、市场空间与竞争格局 | `industry-deep-research-report` |
| 已有 Markdown 报告，要求 PDF、HTML、报告阅读器、网页部署目录 | `report-pdf-web` |

如果用户同时要求“写报告 + 生成 PDF/网页”，先使用对应研究 skill 完成 Markdown，再使用 `report-pdf-web` 渲染交付物。

## 数据源原则

涉及中国 A 股、基金、债券、指数、宏观、新闻和公告等金融数据时，统一使用同花顺 iFind MCP 或项目内 iFind 底稿。

## 旧资源使用

本目录下保留的脚本和参考文件仅用于维护历史项目。新报告优先使用：

- `skills/equity-deep-research-report/`
- `skills/industry-deep-research-report/`
- `skills/report-pdf-web/`

若必须沿用旧脚本，先检查其数据源、目录名和输出文件是否仍符合当前项目口径。
