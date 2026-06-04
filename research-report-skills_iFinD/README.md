# 深度研究报告同花顺 iFind 项目

本项目用于生成中文投研深度报告，并将 Markdown 报告渲染为可交付的 HTML 网页和 PDF。当前主流程围绕同花顺 iFind 数据口径设计，支持两类研究任务：

- **个股深度研报**：上市公司基本面、行业、财务预测、估值、风险、催化剂。
- **行业深度研报**：行业空间、供需格局、技术路线、产业链价值分配、A 股与境外上市公司映射。

报告交付统一使用 `report-pdf-web`，可生成带目录、搜索、指标卡片、资料来源和 PDF 下载按钮的响应式 HTML。

## 目录结构

```text
.
├── skills/
│   ├── equity-deep-research-report/      # 个股深度研报 skill
│   ├── industry-deep-research-report/    # 行业深度研报 skill
│   ├── report-pdf-web/                   # Markdown -> HTML/PDF 渲染 skill
│   ├── deep-research-report/             # 旧版兼容分流入口
│   └── SKILL_TRIGGER_GUIDE.md            # skill 触发边界说明
├── data/
│   ├── {公司名}_{证券代码}/              # 个股研究工作区
│   └── {行业主题}_行业/                  # 行业研究工作区
├── dist/
│   └── research-report-skills_2026-06-04.zip
└── README.md
```

## 核心 Skills

| Skill | 用途 | 典型请求 |
|---|---|---|
| `equity-deep-research-report` | 生成单一上市公司深度研报 | “写一份立讯精密深度研究报告” |
| `industry-deep-research-report` | 生成行业/产业链深度研报 | “给我一份人形机器人产业链深度研报” |
| `report-pdf-web` | 将完成稿生成 HTML/PDF | “把这份研报导出成网页和 PDF” |
| `deep-research-report` | 兼容入口，只做分流 | 用户只说“深度研报”但对象不清楚 |

更完整的触发边界见 [skills/SKILL_TRIGGER_GUIDE.md](skills/SKILL_TRIGGER_GUIDE.md)。

## 数据源口径

- 中国 A 股、基金、债券、指数、宏观、新闻等金融数据统一使用**同花顺 iFind MCP 或 iFind 底稿**。
- 公司公告、交易所披露、定期报告、监管文件和官方资料优先级高于第三方数据。
- 正式报告必须区分事实、预测和研究判断。
- 当前股价、市值、管理层、政策、订单、财务披露期等易变化信息，写入报告前必须核验。
- 数据缺失时应说明缺口和置信度影响，不得凭空补齐。

## 生成个股深度研报

推荐目录：

```text
data/{公司名}_{证券代码}/
├── reports/
├── ifind_data/
├── company_reports/
├── industry_reports/
├── competitor_data/
├── manual_extracted/
└── source_manifest.csv
```

典型流程：

1. 使用 `equity-deep-research-report` 明确公司、代码、市场、报告基准日和最新披露期。
2. 收集同花顺 iFind 底稿、公司公告、定期报告、行业资料和可比公司资料。
3. 在 `source_manifest.csv` 记录关键资料来源。
4. 起草 `data/{公司名}_{证券代码}/reports/{公司名}_{证券代码}_深度研究报告.md`。
5. 如需网页/PDF，使用 `report-pdf-web` 渲染。

示例渲染命令：

```bash
python3 skills/report-pdf-web/scripts/render_report_bundle.py \
  --input data/华勤技术_603296/reports/华勤技术_603296_深度研究报告.md \
  --output-dir data/华勤技术_603296/reports \
  --metadata data/华勤技术_603296/reports/华勤技术_603296_网页元数据.json
```

## 生成行业深度研报

推荐目录：

```text
data/{行业主题}_行业/
├── reports/
├── ifind_data/
├── industry_sources/
├── company_map/
├── manual_extracted/
└── source_manifest.csv
```

典型流程：

1. 使用 `industry-deep-research-report` 定义行业边界、地域范围、研究周期和是否需要上市公司映射。
2. 收集政策文件、行业机构、公司公开资料、同花顺 iFind 底稿和技术资料。
3. 用图表说明市场空间、渗透率、供需结构、产业链价值传导和上市公司映射。
4. A 股、港股和境外上市公司按产业链环节定位，不默认给评级或目标价。
5. 使用 `report-pdf-web` 输出 HTML/PDF。

示例渲染命令：

```bash
python3 skills/report-pdf-web/scripts/render_report_bundle.py \
  --input data/人形机器人_行业/reports/人形机器人行业_深度研究报告.md \
  --output-dir data/人形机器人_行业/reports \
  --metadata data/人形机器人_行业/reports/人形机器人行业_网页元数据.json
```

## 交付物

每份报告通常包含：

```text
reports/
├── xxx_深度研究报告.md
├── xxx_深度研究报告.html
├── xxx_深度研究报告.pdf
└── xxx_网页元数据.json
source_manifest.csv
```

当前已有示例：

- `data/华勤技术_603296/reports/华勤技术_603296_深度研究报告.html`
- `data/AI算力_行业/reports/AI算力行业_深度研究报告.html`
- `data/人形机器人_行业/reports/人形机器人行业_深度研究报告.html`

## 交付检查

交付前至少检查：

1. Markdown、HTML、PDF 均已生成，PDF 文件大小大于 0。
2. HTML/PDF 中没有 `/Users/`、`file://` 等本地绝对路径。
3. 网页元数据没有其他公司或其他行业残留。
4. 正文引用编号与文末资料来源一一对应。
5. 个股报告的股价、市值、估值、财务披露期口径一致。
6. 行业报告没有单一公司评级、目标价或买卖建议残留。
7. 图表有标题、来源、口径和解读。

常用检查命令：

```bash
rg -n "file://|/Users/|目标价区间|A 股目标价" data/{工作区}/reports/*.html data/{工作区}/reports/*.md
strings data/{工作区}/reports/*.pdf | rg -n "file://|/Users/"
```

## Skills 打包

当前推荐交付包：

```text
dist/research-report-skills_2026-06-04.zip
```

该包包含：

- `equity-deep-research-report`
- `industry-deep-research-report`
- `report-pdf-web`
- `deep-research-report` 兼容分流入口
- `SKILL_TRIGGER_GUIDE.md`

如需重新打包：

```bash
rm -f dist/research-report-skills_2026-06-04.zip
zip -qr dist/research-report-skills_2026-06-04.zip \
  skills/equity-deep-research-report \
  skills/industry-deep-research-report \
  skills/report-pdf-web \
  skills/deep-research-report/SKILL.md \
  skills/deep-research-report/agents/openai.yaml \
  skills/SKILL_TRIGGER_GUIDE.md
```

## 注意事项

- 不要发布完整研究工作区、内部底稿、未审阅原始资料或本地个人路径。
- 如果要生成可公开部署目录，使用 `report-pdf-web` 的 `--public-dir`，并只发布公开目录。
- 若报告引用本地资料，公开部署前需确认资料可以对外分享。
- 本项目产出的报告均应保留“内容由 AI 生成，不构成投资建议”的免责声明。
