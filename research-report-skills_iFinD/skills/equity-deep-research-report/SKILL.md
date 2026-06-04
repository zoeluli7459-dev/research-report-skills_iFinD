---
name: equity-deep-research-report
description: 生成中文上市公司个股深度研究报告。适用于 A 股、港股、美股、中概等公司研究、公司深度、投资价值分析、估值与评级、财务预测、股权治理、客户供应链、可比公司、催化剂、风险矩阵、Markdown/PDF/HTML 交付；中国金融数据默认使用同花顺 iFind，最终交付配合 report-pdf-web。不要用于纯行业主题报告，纯行业报告使用 industry-deep-research-report。
---

# 个股深度研报

## 核心原则

生成可用于投研决策的中文上市公司深度报告，而不是公司百科。所有关键数字必须可回溯到公告、定期报告、同花顺 iFind、交易所披露、公司官网、行业机构或用户提供材料。

中国 A 股相关行情、财务、估值、新闻、公告和可比公司数据统一使用同花顺 iFind MCP 或项目内 iFind 底稿。

最终输出优先为 Markdown。用户要求 PDF、网页、报告阅读器或可交付版本时，完成正文后读取并使用 `report-pdf-web`。

## 工作流

1. **确定研究对象。** 识别公司名称、证券代码、市场、报告基准日、最新可用披露期和输出格式。若公司或代码无法可靠判断，简短询问一次。
2. **建立工作区。** 使用 `data/{公司名}_{证券代码}/`，保留 `reports/`、`ifind_data/`、`company_reports/`、`industry_reports/`、`competitor_data/`、`manual_extracted/` 和 `source_manifest.csv`。
3. **锁定口径。** 在写作前固定报告日期、股价/市值基准日、财务披露期、估值口径和单位。不要混用不同日期的股价、市值和估值倍数。
4. **收集与审计资料。** 优先使用公司公告、定期报告、同花顺 iFind、交易所披露和用户文件。记录来源台账；数据缺失时在报告中降级说明，不要猜。
5. **建立投资主线。** 先形成一句话判断、三条核心逻辑、三条风险、6-12 个月催化剂、估值方法和目标价逻辑，再扩写正文。
6. **起草报告。** 使用 `references/report-structure.md` 的默认结构；如用户要求参考某篇报告格式，只吸收格式和表达组织，不挪用无关公司内容。
7. **图表化数据。** 财务复盘、盈利预测、估值、可比公司、产业链、营运资本、现金流、风险矩阵和催化剂优先使用表格或图表说明。
8. **引用与免责声明。** 正文关键事实使用编号引用，文末列“资料来源”。PDF 页脚保留“内容由AI生成，不构成投资建议”。
9. **交付。** 若需要 HTML/PDF，运行：

   ```bash
   python3 skills/report-pdf-web/scripts/render_report_bundle.py \
     --input data/{公司名}_{证券代码}/reports/{公司名}_{证券代码}_深度研究报告.md \
     --output-dir data/{公司名}_{证券代码}/reports \
     --metadata data/{公司名}_{证券代码}/reports/{公司名}_{证券代码}_网页元数据.json
   ```

10. **检查。** 使用 `references/quality-checklist.md`；确认无其他公司残留、无 `/Users/` 或 `file://` 泄露、引用完整、PDF/HTML 均存在且可打开。

## 报告边界

- 个股报告可以包含行业分析，但必须服务于该公司的投资判断、估值和风险收益比。
- 若用户只要求行业研究，不写个股评级、目标价或公司治理章节，改用 `industry-deep-research-report`。
- 若用户要求短期走势，只能作为“短期情景”，不得替代基本面结论、财务预测或目标价。
- 涉及境外上市公司作为可比公司时，说明市场、币种、流动性、估值口径和与 A 股可比性的限制。

## 参考文件

- 起草章节结构时读取 `references/report-structure.md`。
- 收集数据和管理来源时读取 `references/data-and-source-rules.md`。
- 交付前读取 `references/quality-checklist.md`。
