---
name: report-pdf-web
description: 将 Markdown 报告一次生成可交付 PDF、响应式 HTML 网页和可选公开部署目录。用户要求把报告、研报、分析文档、Markdown 内容输出为 PDF 和网页双版本，制作带导航、关键指标卡片、表格和打印功能的报告阅读器，或准备可供 Netlify 等静态托管服务发布的网站目录时使用。
---

# 报告 PDF 与网页生成

## 概述

将已完成的 Markdown 报告统一渲染为 PDF 和响应式网页。网页采用研究仪表盘布局，包含侧栏目录、搜索、概览表格、关键指标卡片、PDF 下载、网页打印和正文表格适配。

## 快速开始

先确认 Markdown 正文已经完成，再运行：

```bash
python skills/report-pdf-web/scripts/render_report_bundle.py \
  --input path/to/report.md \
  --output-dir path/to/output
```

生成：

- `path/to/output/report.pdf`
- `path/to/output/report.html`

PDF 渲染优先使用 WeasyPrint，系统依赖不可用时尝试 Chrome/Chromium，最后使用 ReportLab 兜底。

## 网页元数据

需要展示公司代码、评级、目标价、行情日期、披露期、指标卡片或阅读重点时，传入元数据 JSON：

```bash
python skills/report-pdf-web/scripts/render_report_bundle.py \
  --input path/to/report.md \
  --output-dir path/to/output \
  --metadata path/to/report-metadata.json
```

读取 `references/metadata-schema.md` 获取字段说明和样例。未传元数据时，网页仍可生成，但看板使用“未提供”占位符，不得自行猜测事实数据。

## 公开部署目录

用户要求生成可分享网页、公开网址或部署静态站点时，先生成独立公开目录：

```bash
python skills/report-pdf-web/scripts/render_report_bundle.py \
  --input path/to/report.md \
  --output-dir path/to/output \
  --metadata path/to/report-metadata.json \
  --public-dir path/to/public-site
```

若报告引用的本地资料已经确认可以公开，再增加：

```bash
--include-linked-sources
```

该参数会将正文链接指向的本地文件复制到 `public-site/sources/`，并改写公开网页链接。部署前检查 `public-site/`，只发布该目录。不要发布研究工作区、原始抓数文件、内部提示词或未审阅资料。

用户要求公开网址时，读取 Netlify 部署 skill 并使用 Netlify 发布 `public-site/`。创建新站点前必须向用户确认；已有站点则优先更新，不重复创建。

## 单独生成网页

只需要 HTML 时运行：

```bash
python skills/report-pdf-web/scripts/render_report_web.py \
  --input path/to/report.md \
  --output path/to/report.html \
  --metadata path/to/report-metadata.json \
  --pdf-href report.pdf
```

## 交付检查

生成后必须检查：

1. PDF 文件存在且大小大于 0。
2. HTML 中不存在意外的 `file://`、`/Users/` 等本地绝对路径。
3. 网页标题、概览表格和指标卡片没有其他公司的残留数据。
4. 正文目录链接、资料来源链接和 PDF 下载链接有效。
5. 公开目录仅包含允许对外分享的 HTML、PDF 和已审阅来源文件。
6. 对本地网页做显著样式调整后，使用本地 HTTP 服务和 Browser skill 打开网页验证布局。

## 脚本

- `scripts/render_report_bundle.py`：统一生成 PDF、HTML 和可选公开部署目录。
- `scripts/render_report_web.py`：生成自包含响应式 HTML 网页。
- `scripts/render_report_pdf.py`：使用 WeasyPrint 或 Chrome/Chromium 生成 PDF。
- `scripts/render_report_pdf_reportlab.py`：浏览器链路不可用时的 PDF 兜底。

## 资源

- `assets/pdf_style.css`：PDF 打印样式。
- `assets/web_style.css`：网页仪表盘样式。
- `assets/web_script.js`：网页导航、搜索、打印和表格适配交互。
- `references/metadata-schema.md`：网页元数据字段和样例。
- `references/example-metadata.json`：可直接复制修改的网页元数据样例。
