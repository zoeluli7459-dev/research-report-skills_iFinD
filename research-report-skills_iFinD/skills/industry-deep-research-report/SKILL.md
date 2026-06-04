---
name: industry-deep-research-report
description: 生成中文行业或产业链深度研究报告。适用于 AI 算力、半导体、新能源、人形机器人等行业分析、市场空间、供需格局、政策与技术路线、产业链价值分配、A 股与境外上市公司映射、图表化数据说明、Markdown/PDF/HTML 交付；中国上市公司数据默认使用同花顺 iFind，最终交付配合 report-pdf-web。不要用于单一公司估值评级，个股报告使用 equity-deep-research-report。
---

# 行业深度研究报告

## 核心原则

生成纯行业研究报告，围绕行业景气、需求、供给、政策、技术、产业链价值分配和商业模式展开。除非用户明确要求，不写单一公司的投资评级、目标价或个股推荐。

中国 A 股相关上市公司、行业分类、行情、估值和财务数据统一使用同花顺 iFind MCP 或项目内 iFind 底稿。

最终输出优先为 Markdown。用户要求 PDF、网页、报告阅读器或可交付版本时，完成正文后读取并使用 `report-pdf-web`。

## 工作流

1. **定义行业边界。** 明确行业主题、地域范围、时间窗口、是否包含 A 股/港股/美股上市公司映射、是否需要投资机会或仅做中性行业分析。
2. **建立工作区。** 使用 `data/{行业主题}_行业/`，保留 `reports/`、`ifind_data/`、`industry_sources/`、`company_map/`、`manual_extracted/` 和 `source_manifest.csv`。
3. **收集资料。** 组合使用政策文件、行业机构、监管/协会、公司公告、同花顺 iFind、公开研究报告和用户文件。对中国金融数据优先同花顺 iFind。
4. **先写行业主线。** 形成一句话判断、需求驱动、供给瓶颈、价值转移、商业模式、周期位置和风险。
5. **图表化说明数据。** 凡涉及市场规模、增速、资本开支、渗透率、供需结构、能源约束、产业链价值分配和上市公司映射，优先使用图表或表格。
6. **补充上市公司映射。** 若行业涉及上市公司，按产业链环节列出 A 股代表公司；若境外上市公司在关键环节占据龙头地位，也必须列出。公司分析只用于行业环节定位，不默认给评级和目标价。
7. **起草报告。** 使用 `references/report-structure.md` 的默认结构；如用户提供样例报告，只参考格式、版式和表达组织，不迁移无关行业或公司内容。
8. **引用与来源。** 正文关键事实使用编号引用，文末列“资料来源”，`source_manifest.csv` 记录来源台账。
9. **交付。** 若需要 HTML/PDF，运行：

   ```bash
   python3 skills/report-pdf-web/scripts/render_report_bundle.py \
     --input data/{行业主题}_行业/reports/{行业主题}行业_深度研究报告.md \
     --output-dir data/{行业主题}_行业/reports \
     --metadata data/{行业主题}_行业/reports/{行业主题}行业_网页元数据.json
   ```

10. **检查。** 使用 `references/quality-checklist.md`；确认报告没有误写成某个个股主题，没有目标价/评级残留，HTML/PDF 均可打开。

## 报告边界

- 行业报告可以讨论上市公司，但默认只做产业链定位、环节代表性和经营指标跟踪。
- 如果用户要求“推荐标的、给评级、算目标价”，先说明这会切换为个股/策略口径，并按需要调用 `equity-deep-research-report`。
- 若行业关键环节由境外公司主导，不应只列 A 股公司；需补充 NVIDIA、AMD、Broadcom、TSMC、SK hynix、Micron、Arista 等相应海外龙头，并说明上市地和产业链角色。
- 涉及数据的部分必须使用图表或表格，不只写文字描述。

## 参考文件

- 起草章节结构时读取 `references/report-structure.md`。
- 处理产业链公司映射和图表时读取 `references/company-map-and-charts.md`。
- 交付前读取 `references/quality-checklist.md`。
