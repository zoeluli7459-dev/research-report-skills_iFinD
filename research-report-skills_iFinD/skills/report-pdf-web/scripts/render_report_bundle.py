#!/usr/bin/env python3
"""Generate PDF, HTML, and an optional public static package from Markdown."""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit


SKILL_DIR = Path(__file__).resolve().parents[1]
PDF_RENDERER = SKILL_DIR / "scripts/render_report_pdf.py"
PDF_FALLBACK = SKILL_DIR / "scripts/render_report_pdf_reportlab.py"
WEB_RENDERER = SKILL_DIR / "scripts/render_report_web.py"
PDF_STYLE = SKILL_DIR / "assets/pdf_style.css"


def run(command: list[str]) -> None:
    print("+", " ".join(command))
    subprocess.run(command, check=True)


def ensure_pdf(markdown_path: Path, pdf_path: Path) -> None:
    run(
        [
            sys.executable,
            str(PDF_RENDERER),
            "--input",
            str(markdown_path),
            "--output",
            str(pdf_path),
            "--style",
            str(PDF_STYLE),
        ]
    )
    if pdf_path.exists() and pdf_path.stat().st_size > 0:
        return
    print("提示：浏览器 PDF 渲染不可用，尝试 ReportLab 兜底。")
    run([sys.executable, str(PDF_FALLBACK), "--input", str(markdown_path), "--output", str(pdf_path)])
    if not pdf_path.exists() or pdf_path.stat().st_size == 0:
        raise RuntimeError("PDF 生成失败。请安装 Chrome/Chromium，或安装 ReportLab 后重试。")


def render_web(markdown_path: Path, html_path: Path, pdf_path: Path, metadata: str) -> None:
    command = [
        sys.executable,
        str(WEB_RENDERER),
        "--input",
        str(markdown_path),
        "--output",
        str(html_path),
        "--pdf-href",
        pdf_path.name,
    ]
    if metadata:
        command.extend(["--metadata", metadata])
    run(command)


def unique_destination(directory: Path, source: Path) -> Path:
    candidate = directory / source.name
    if not candidate.exists():
        return candidate
    if candidate.read_bytes() == source.read_bytes():
        return candidate
    index = 2
    while True:
        candidate = directory / f"{source.stem}-{index}{source.suffix}"
        if not candidate.exists() or candidate.read_bytes() == source.read_bytes():
            return candidate
        index += 1


def is_remote_link(href: str) -> bool:
    return urlsplit(href).scheme.lower() in {"http", "https", "mailto", "tel", "javascript", "data"}


def stage_public_site(
    html_path: Path,
    pdf_path: Path,
    public_dir: Path,
    include_linked_sources: bool,
) -> None:
    public_dir.mkdir(parents=True, exist_ok=True)
    sources_dir = public_dir / "sources"
    warnings: list[str] = []
    html_text = html_path.read_text(encoding="utf-8")

    def replace_href(match: re.Match[str]) -> str:
        prefix, href, suffix = match.groups()
        if not href or href.startswith("#") or is_remote_link(href):
            return match.group(0)
        parts = urlsplit(href)
        relative_path = unquote(parts.path)
        if relative_path == pdf_path.name:
            return match.group(0)
        source = (html_path.parent / relative_path).resolve()
        if not source.exists() or not source.is_file():
            warnings.append(f"未找到本地引用：{href}")
            return match.group(0)
        if not include_linked_sources:
            warnings.append(f"未公开本地引用：{href}")
            return f'{prefix}#local-source-not-published{suffix}'
        sources_dir.mkdir(parents=True, exist_ok=True)
        destination = unique_destination(sources_dir, source)
        shutil.copy2(source, destination)
        public_href = f"sources/{quote(destination.name)}"
        if parts.fragment:
            public_href += f"#{parts.fragment}"
        return f"{prefix}{public_href}{suffix}"

    public_html = re.sub(r'(href=")([^"]+)(")', replace_href, html_text)
    forbidden = re.findall(r"(?:file://|/Users/)[^\"'<>\s]+", public_html)
    if forbidden:
        raise RuntimeError(f"公开网页仍包含本地绝对路径：{forbidden[0]}")

    (public_dir / "index.html").write_text(public_html, encoding="utf-8")
    shutil.copy2(pdf_path, public_dir / pdf_path.name)

    print(f"完成：已生成公开部署目录 {public_dir}")
    if warnings:
        print("提示：公开目录存在需要人工确认的引用：")
        for warning in sorted(set(warnings)):
            print(f"- {warning}")


def main() -> None:
    parser = argparse.ArgumentParser(description="一次生成报告 PDF、网页 HTML 和可选公开部署目录。")
    parser.add_argument("--input", required=True, help="输入 Markdown 报告")
    parser.add_argument("--output-dir", required=True, help="PDF 和 HTML 输出目录")
    parser.add_argument("--metadata", default="", help="可选网页元数据 JSON")
    parser.add_argument("--public-dir", default="", help="可选公开静态站点目录")
    parser.add_argument(
        "--include-linked-sources",
        action="store_true",
        help="公开目录中复制 Markdown 报告引用的本地文件；部署前必须人工检查。",
    )
    args = parser.parse_args()

    markdown_path = Path(args.input).resolve()
    output_dir = Path(args.output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = output_dir / f"{markdown_path.stem}.pdf"
    html_path = output_dir / f"{markdown_path.stem}.html"

    ensure_pdf(markdown_path, pdf_path)
    render_web(markdown_path, html_path, pdf_path, args.metadata)

    if args.public_dir:
        stage_public_site(
            html_path,
            pdf_path,
            Path(args.public_dir).resolve(),
            args.include_linked_sources,
        )

    print("交付物：")
    print(f"- PDF:  {pdf_path}")
    print(f"- HTML: {html_path}")


if __name__ == "__main__":
    main()
