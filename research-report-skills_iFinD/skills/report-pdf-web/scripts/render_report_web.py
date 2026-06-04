#!/usr/bin/env python3
"""Render a Markdown report as a self-contained responsive HTML dashboard."""

from __future__ import annotations

import argparse
import html
import json
import re
from pathlib import Path
from typing import Any

import markdown


ICON_PATHS = {
    "arrow": '<path d="m7 17 10-10m-6 0h6v6"/>',
    "calendar": '<rect x="4" y="5" width="16" height="15" rx="2"/><path d="M8 3v4m8-4v4M4 10h16"/>',
    "chart": '<path d="M4 19V5m0 14h16"/><path d="m7 15 4-4 3 2 5-7"/>',
    "doc": '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v5h5M9 12h6m-6 4h6"/>',
    "download": '<path d="M12 3v11m0 0 4-4m-4 4-4-4"/><path d="M5 18v3h14v-3"/>',
    "menu": '<path d="M4 6h16M4 12h16M4 18h16"/>',
    "overview": '<rect x="4" y="4" width="6" height="6" rx="1"/><rect x="14" y="4" width="6" height="6" rx="1"/><rect x="4" y="14" width="6" height="6" rx="1"/><rect x="14" y="14" width="6" height="6" rx="1"/>',
    "price": '<path d="M12 2v20m5-16.5H9a3 3 0 0 0 0 6h6a3 3 0 0 1 0 6H7"/>',
    "report": '<path d="M5 3h14v18H5z"/><path d="M8 7h8m-8 4h8m-8 4h5"/>',
    "search": '<circle cx="11" cy="11" r="6"/><path d="m16 16 4 4"/>',
    "source": '<path d="M10 13a5 5 0 0 0 7.5.5l2-2a5 5 0 0 0-7-7l-1 1"/><path d="M14 11a5 5 0 0 0-7.5-.5l-2 2a5 5 0 0 0 7 7l1-1"/>',
    "star": '<path d="m12 3 2.8 5.7 6.2.9-4.5 4.4 1.1 6.2-5.6-2.9-5.6 2.9 1.1-6.2L3 9.6l6.2-.9z"/>',
    "valuation": '<circle cx="12" cy="12" r="9"/><path d="M8 15 15 8m-6 1h.01m6 6h.01"/>',
}


DEFAULT_METADATA = {
    "brand": "Alpha Research",
    "eyebrow": "RESEARCH REPORT",
    "subtitle": "结构化研究报告与关键结论看板",
    "company_name": "研究对象",
    "security_code": "未提供",
    "market": "证券研究",
    "industry": "行业待补充",
    "rating": "待评估",
    "rating_note": "请结合报告正文阅读",
    "target_price": "待测算",
    "current_price": "未提供",
    "quote_date": "未提供",
    "disclosure_period": "未提供",
    "report_date": "未提供",
    "disclaimer": "内容由 AI 生成，不构成投资建议",
}


def icon(name: str) -> str:
    path = ICON_PATHS.get(name, ICON_PATHS["doc"])
    return (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{path}</svg>'
    )


def read_json(path: str) -> dict[str, Any]:
    if not path:
        return {}
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("metadata JSON 顶层必须是对象。")
    return data


def clean_text(value: Any, fallback: str = "") -> str:
    if value is None:
        return fallback
    text = re.sub(r"<[^>]+>", "", str(value))
    return re.sub(r"\s+", " ", text).strip() or fallback


def first_heading(markdown_text: str) -> str:
    match = re.search(r"^#\s+(.+)$", markdown_text, flags=re.MULTILINE)
    return clean_text(match.group(1), "研究报告") if match else "研究报告"


def cover_subtitle(markdown_text: str) -> str:
    match = re.search(r'<div class="cover-subtitle">(.+?)</div>', markdown_text, flags=re.DOTALL)
    return clean_text(match.group(1)) if match else ""


def strip_leading_title(markdown_text: str) -> str:
    return re.sub(r"^#\s+.+$\n?", "", markdown_text, count=1, flags=re.MULTILINE).replace("[TOC]", "")


def assign_heading_ids(body: str) -> tuple[str, list[tuple[str, str]]]:
    headings: list[tuple[str, str]] = []
    used: set[str] = set()
    counter = 0

    def replace(match: re.Match[str]) -> str:
        nonlocal counter
        counter += 1
        heading_text = clean_text(match.group(1), f"章节 {counter}")
        heading_id = "sources" if heading_text == "资料来源" else f"chapter-{counter}"
        while heading_id in used:
            heading_id = f"{heading_id}-{counter}"
        used.add(heading_id)
        headings.append((heading_id, heading_text))
        return f'<h2 id="{heading_id}">{match.group(1)}</h2>'

    return re.sub(r'<h2(?:\s+id="[^"]*")?>(.*?)</h2>', replace, body), headings


def nav_html(headings: list[tuple[str, str]]) -> str:
    links = []
    for index, (heading_id, title) in enumerate(headings):
        css = " active" if index == 0 else ""
        links.append(
            f'<a class="nav-link{css}" data-section href="#{heading_id}">'
            f'{icon("report")}<span>{html.escape(title)}</span></a>'
        )
    return "\n".join(links)


def overview_items(metadata: dict[str, Any]) -> list[dict[str, str]]:
    provided = metadata.get("overview")
    if isinstance(provided, list) and provided:
        return [
            {
                "label": clean_text(item.get("label"), "指标"),
                "value": clean_text(item.get("value"), "未提供"),
                "detail": clean_text(item.get("detail"), ""),
            }
            for item in provided[:6]
            if isinstance(item, dict)
        ]
    return [
        {"label": "证券代码", "value": metadata["security_code"], "detail": f'{metadata["market"]} · {metadata["industry"]}'},
        {"label": "投资评级", "value": metadata["rating"], "detail": metadata["rating_note"]},
        {"label": "目标价区间", "value": metadata["target_price"], "detail": f'当前价 {metadata["current_price"]}'},
        {"label": "行情日期", "value": metadata["quote_date"], "detail": "行情口径以报告为准"},
        {"label": "最新披露期", "value": metadata["disclosure_period"], "detail": "财务口径以报告为准"},
    ]


def overview_html(metadata: dict[str, Any]) -> str:
    cells = []
    for index, item in enumerate(overview_items(metadata)):
        primary = " overview-cell-primary" if index == 0 else ""
        cells.append(
            f'<div class="overview-cell{primary}">'
            f'<span class="overview-label">{html.escape(item["label"])}</span>'
            f'<strong>{html.escape(item["value"])}</strong>'
            f'<small>{html.escape(item["detail"])}</small>'
            "</div>"
        )
    return "".join(cells)


def metric_items(metadata: dict[str, Any]) -> list[dict[str, str]]:
    provided = metadata.get("metrics")
    if isinstance(provided, list) and provided:
        return [
            {
                "label": clean_text(item.get("label"), "关键指标"),
                "value": clean_text(item.get("value"), "未提供"),
                "badge": clean_text(item.get("badge"), "报告口径"),
                "foot": clean_text(item.get("foot"), ""),
                "tone": " red" if item.get("tone") == "red" else "",
                "icon": clean_text(item.get("icon"), "chart"),
            }
            for item in provided[:8]
            if isinstance(item, dict)
        ]
    return [
        {"label": "证券代码", "value": metadata["security_code"], "badge": metadata["market"], "foot": metadata["industry"], "tone": "", "icon": "chart"},
        {"label": "投资评级", "value": metadata["rating"], "badge": "研究判断", "foot": metadata["rating_note"], "tone": "", "icon": "star"},
        {"label": "目标价区间", "value": metadata["target_price"], "badge": "估值结果", "foot": f'当前价 {metadata["current_price"]}', "tone": "", "icon": "valuation"},
        {"label": "最新披露期", "value": metadata["disclosure_period"], "badge": "财务口径", "foot": f'报告日期 {metadata["report_date"]}', "tone": "", "icon": "calendar"},
    ]


def metrics_html(metadata: dict[str, Any]) -> str:
    cards = []
    for item in metric_items(metadata):
        cards.append(
            '<article class="card kpi"><div class="card-body">'
            f'<div class="kpi-top"><span class="icon-badge">{icon(item["icon"])}</span>'
            f'<span class="delta{item["tone"]}">{html.escape(item["badge"])}</span></div>'
            f'<div class="kpi-label">{html.escape(item["label"])}</div>'
            f'<div class="kpi-value">{html.escape(item["value"])}</div>'
            f'<div class="kpi-foot">{html.escape(item["foot"])}</div>'
            "</div></article>"
        )
    return "".join(cards)


def highlight_items(metadata: dict[str, Any]) -> list[dict[str, str]]:
    provided = metadata.get("highlights")
    if isinstance(provided, list) and provided:
        return [
            {
                "title": clean_text(item.get("title"), "关键判断"),
                "detail": clean_text(item.get("detail"), ""),
            }
            for item in provided[:5]
            if isinstance(item, dict)
        ]
    return [
        {"title": "先读结论", "detail": "从评级、目标价和核心逻辑开始，再进入正文核验。"},
        {"title": "区分事实与判断", "detail": "当前数据、预测假设和估值判断应分别阅读。"},
        {"title": "关注证伪条件", "detail": "重点检查报告中的风险、催化剂和跟踪指标。"},
    ]


def highlights_html(metadata: dict[str, Any]) -> str:
    rows = []
    for index, item in enumerate(highlight_items(metadata), start=1):
        rows.append(
            '<div class="thesis-item">'
            f'<span class="thesis-no">{index}</span>'
            f'<div class="thesis-copy"><strong>{html.escape(item["title"])}</strong>'
            f'<span>{html.escape(item["detail"])}</span></div></div>'
        )
    return "".join(rows)


def page_meta_items(metadata: dict[str, Any]) -> list[dict[str, str]]:
    provided = metadata.get("page_meta")
    if isinstance(provided, list) and provided:
        return [
            {
                "label": clean_text(item.get("label"), "标签"),
                "value": clean_text(item.get("value"), "未提供"),
            }
            for item in provided[:4]
            if isinstance(item, dict)
        ]
    return [
        {"label": "评级", "value": metadata["rating"]},
        {"label": "目标价", "value": metadata["target_price"]},
        {"label": "更新", "value": metadata["report_date"]},
    ]


def page_meta_html(metadata: dict[str, Any]) -> str:
    return "".join(
        f'<span class="pill"><strong>{html.escape(item["label"])}</strong> {html.escape(item["value"])}</span>'
        for item in page_meta_items(metadata)
    )


def reading_items(metadata: dict[str, Any]) -> list[dict[str, str]]:
    provided = metadata.get("reading_items")
    if isinstance(provided, list) and provided:
        return [
            {
                "title": clean_text(item.get("title"), f"{index:02d}"),
                "label": clean_text(item.get("label"), "阅读项"),
                "detail": clean_text(item.get("detail"), ""),
            }
            for index, item in enumerate(provided[:4], start=1)
            if isinstance(item, dict)
        ]
    return [
        {"title": "01", "label": "投资结论", "detail": "评级、目标价、核心逻辑"},
        {"title": "02", "label": "证据链", "detail": "财务、行业、业务验证"},
        {"title": "03", "label": "风险面", "detail": "负面证据与证伪条件"},
        {"title": "04", "label": "跟踪表", "detail": "催化剂、指标、时间窗口"},
    ]


def reading_items_html(metadata: dict[str, Any]) -> str:
    return "".join(
        f'<div class="reading-item"><strong>{html.escape(item["title"])}</strong>'
        f'<span>{html.escape(item["label"])}</span><small>{html.escape(item["detail"])}</small></div>'
        for item in reading_items(metadata)
    )


def render(args: argparse.Namespace) -> None:
    input_path = Path(args.input)
    output_path = Path(args.output)
    metadata = {**DEFAULT_METADATA, **read_json(args.metadata)}
    source_text = input_path.read_text(encoding="utf-8")
    title = first_heading(source_text)
    metadata["company_name"] = clean_text(metadata.get("company_name"), title)
    metadata["subtitle"] = cover_subtitle(source_text) or clean_text(metadata.get("subtitle"), DEFAULT_METADATA["subtitle"])
    for key, value in list(metadata.items()):
        if isinstance(value, str):
            metadata[key] = clean_text(value)

    css = Path(args.style).read_text(encoding="utf-8")
    js = Path(args.script).read_text(encoding="utf-8")
    report_markdown = strip_leading_title(source_text)
    report_body = markdown.markdown(
        report_markdown,
        extensions=["tables", "fenced_code", "toc", "sane_lists"],
        output_format="html5",
    )
    report_body, headings = assign_heading_ids(report_body)
    source_action = f'<a class="button" href="#sources">{icon("source")}<span>资料来源</span></a>' if any(
        heading_id == "sources" for heading_id, _ in headings
    ) else ""
    pdf_action = (
        f'<a class="button" href="{html.escape(args.pdf_href, quote=True)}" download>'
        f'{icon("download")}<span>下载 PDF</span></a>'
        if args.pdf_href
        else ""
    )

    page = f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)} | Research Dashboard</title>
  <style>{css}</style>
</head>
<body>
<div class="app-shell">
  <aside class="sidebar">
    <div class="brand"><span class="brand-mark">{icon("arrow")}</span><span>{html.escape(metadata["brand"])}</span></div>
    <label class="sidebar-search">{icon("search")}<input data-report-search type="search" placeholder="搜索报告内容..."><kbd>⌘ K</kbd></label>
    <div class="nav-scroll">
      <div class="nav-group">
        <div class="nav-label">Overview</div>
        <a class="nav-link" data-section href="#dashboard">{icon("overview")}<span>研究看板</span></a>
      </div>
      <div class="nav-group">
        <div class="nav-label">Research Report</div>
        {nav_html(headings)}
      </div>
    </div>
  </aside>

  <main class="main">
    <header class="topbar">
      <div class="breadcrumbs">
        <button class="button mobile-menu" data-sidebar-toggle aria-label="打开导航">{icon("menu")}</button>
        <span>研究中心</span><i>/</i><strong>报告阅读器</strong>
      </div>
      <div class="top-actions">
        {source_action}
        {pdf_action}
        <button class="button" data-print>{icon("download")}<span>打印网页</span></button>
        <button class="button primary" data-scroll-report>{icon("report")}<span>阅读全文</span></button>
      </div>
    </header>

    <div class="page">
      <section class="page-header">
        <div class="page-heading">
          <div class="eyebrow">{html.escape(metadata["eyebrow"])}</div>
          <h1 class="page-title">{html.escape(title)}</h1>
          <p class="page-subtitle">{html.escape(metadata["subtitle"])}</p>
          <div class="company-overview" aria-label="{html.escape(metadata["company_name"])}概览">
            {overview_html(metadata)}
          </div>
        </div>
        <div class="page-meta">
          {page_meta_html(metadata)}
        </div>
      </section>

      <section class="dashboard-grid" id="dashboard">
        {metrics_html(metadata)}
        <article class="card reading-card">
          <div class="card-head">
            <div><h2 class="card-title">报告阅读提示</h2><div class="card-caption">将关键结论、证据和风险分开阅读</div></div>
            <span class="filter-chip">结构化阅读</span>
          </div>
          <div class="reading-layout">
            {reading_items_html(metadata)}
          </div>
        </article>
        <article class="card thesis-card generic-thesis">
          <div class="card-head">
            <div><h2 class="card-title">阅读重点</h2><div class="card-caption">进入正文前先锁定研究主线</div></div>
          </div>
          <div class="thesis-list">{highlights_html(metadata)}</div>
        </article>
      </section>

      <section class="card report-shell" id="report">
        <div class="report-toolbar">
          <div><h2>完整报告</h2><p>点击左侧章节快速导航，使用顶部按钮下载 PDF 或打印网页。</p></div>
          <span class="filter-chip">最新披露期：{html.escape(metadata["disclosure_period"])}</span>
        </div>
        <article class="report-content">{report_body}</article>
      </section>
      <footer class="footer">{html.escape(metadata["disclaimer"])} · 报告日期 {html.escape(metadata["report_date"])}</footer>
    </div>
  </main>
</div>
<script>{js}</script>
</body>
</html>
"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(page, encoding="utf-8")
    print(f"完成：已生成响应式 HTML {output_path}")


def main() -> None:
    skill_dir = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description="将 Markdown 报告渲染为响应式网页。")
    parser.add_argument("--input", required=True, help="输入 Markdown 报告")
    parser.add_argument("--output", required=True, help="输出 HTML 文件")
    parser.add_argument("--metadata", default="", help="可选网页元数据 JSON")
    parser.add_argument("--pdf-href", default="", help="网页下载 PDF 的相对或绝对链接")
    parser.add_argument("--style", default=str(skill_dir / "assets/web_style.css"), help="网页 CSS 文件")
    parser.add_argument("--script", default=str(skill_dir / "assets/web_script.js"), help="网页交互脚本")
    render(parser.parse_args())


if __name__ == "__main__":
    main()
