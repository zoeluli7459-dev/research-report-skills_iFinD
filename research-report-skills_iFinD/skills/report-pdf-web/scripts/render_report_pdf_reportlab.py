#!/usr/bin/env python3
"""用 ReportLab 将中文 Markdown 深度研究报告渲染为 PDF。"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.platypus import (
    ListFlowable,
    ListItem,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


def clean_inline(text: str) -> str:
    text = text.strip()
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"`([^`]+)`", r"<font name='STSong-Light'>\1</font>", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1（\2）", text)
    text = text.replace("&", "&amp;").replace("<b>", "<b>").replace("</b>", "</b>")
    return text


def is_table_block(lines: list[str], idx: int) -> bool:
    if idx + 1 >= len(lines):
        return False
    return "|" in lines[idx] and re.match(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?\s*$", lines[idx + 1])


def parse_table(lines: list[str], start: int):
    rows = []
    i = start
    while i < len(lines) and "|" in lines[i] and lines[i].strip():
        if not re.match(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?\s*$", lines[i]):
            cells = [clean_inline(c.strip()) for c in lines[i].strip().strip("|").split("|")]
            rows.append(cells)
        i += 1
    return rows, i


def make_styles():
    pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"))
    pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"))
    base = getSampleStyleSheet()
    styles = {
        "title": ParagraphStyle(
            "title",
            parent=base["Title"],
            fontName="STSong-Light",
            fontSize=19,
            leading=25,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#0f2f4a"),
            spaceAfter=8,
        ),
        "h1": ParagraphStyle(
            "h1",
            parent=base["Heading1"],
            fontName="STSong-Light",
            fontSize=15,
            leading=21,
            textColor=colors.HexColor("#123b5d"),
            spaceBefore=12,
            spaceAfter=8,
        ),
        "h2": ParagraphStyle(
            "h2",
            parent=base["Heading2"],
            fontName="STSong-Light",
            fontSize=12.5,
            leading=18,
            textColor=colors.HexColor("#244761"),
            spaceBefore=8,
            spaceAfter=6,
        ),
        "body": ParagraphStyle(
            "body",
            parent=base["BodyText"],
            fontName="STSong-Light",
            fontSize=9.5,
            leading=15,
            alignment=TA_JUSTIFY,
            firstLineIndent=14,
            spaceAfter=5,
            wordWrap="CJK",
        ),
        "quote": ParagraphStyle(
            "quote",
            parent=base["BodyText"],
            fontName="STSong-Light",
            fontSize=9,
            leading=14,
            leftIndent=10,
            rightIndent=6,
            textColor=colors.HexColor("#31475a"),
            backColor=colors.HexColor("#f4f8fb"),
            borderColor=colors.HexColor("#6aa1cf"),
            borderWidth=0.8,
            borderPadding=6,
            spaceAfter=6,
            wordWrap="CJK",
        ),
        "bullet": ParagraphStyle(
            "bullet",
            parent=base["BodyText"],
            fontName="STSong-Light",
            fontSize=9.2,
            leading=14,
            leftIndent=8,
            wordWrap="CJK",
        ),
        "table": ParagraphStyle(
            "table",
            parent=base["BodyText"],
            fontName="STSong-Light",
            fontSize=7.6,
            leading=10,
            wordWrap="CJK",
        ),
    }
    return styles


def build_story(markdown_text: str):
    styles = make_styles()
    story = []
    lines = markdown_text.splitlines()
    i = 0
    bullet_items = []

    def flush_bullets():
        nonlocal bullet_items
        if bullet_items:
            story.append(ListFlowable(bullet_items, bulletType="bullet", leftIndent=14, bulletFontName="STSong-Light"))
            story.append(Spacer(1, 3))
            bullet_items = []

    while i < len(lines):
        line = lines[i].rstrip()
        stripped = line.strip()
        if not stripped:
            flush_bullets()
            i += 1
            continue

        if stripped == "---":
            flush_bullets()
            story.append(Spacer(1, 6))
            i += 1
            continue

        if is_table_block(lines, i):
            flush_bullets()
            rows, i = parse_table(lines, i)
            if rows:
                max_cols = max(len(r) for r in rows)
                for row in rows:
                    row += [""] * (max_cols - len(row))
                data = [[Paragraph(cell, styles["table"]) for cell in row] for row in rows]
                available_width = A4[0] - 32 * mm
                col_widths = [available_width / max_cols] * max_cols
                table = Table(data, colWidths=col_widths, repeatRows=1, hAlign="LEFT")
                table.setStyle(
                    TableStyle(
                        [
                            ("FONTNAME", (0, 0), (-1, -1), "STSong-Light"),
                            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8f1f8")),
                            ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#173b57")),
                            ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#cdd7e1")),
                            ("VALIGN", (0, 0), (-1, -1), "TOP"),
                            ("LEFTPADDING", (0, 0), (-1, -1), 3),
                            ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                            ("TOPPADDING", (0, 0), (-1, -1), 3),
                            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                        ]
                    )
                )
                story.append(table)
                story.append(Spacer(1, 7))
            continue

        if stripped.startswith("# "):
            flush_bullets()
            if story:
                story.append(PageBreak())
            story.append(Paragraph(clean_inline(stripped[2:]), styles["title"]))
            i += 1
            continue
        if stripped.startswith("## "):
            flush_bullets()
            story.append(Paragraph(clean_inline(stripped[3:]), styles["h1"]))
            i += 1
            continue
        if stripped.startswith("### "):
            flush_bullets()
            story.append(Paragraph(clean_inline(stripped[4:]), styles["h2"]))
            i += 1
            continue
        if stripped.startswith(">"):
            flush_bullets()
            story.append(Paragraph(clean_inline(stripped.lstrip("> ")), styles["quote"]))
            i += 1
            continue
        if re.match(r"^[-*]\s+", stripped):
            bullet_text = re.sub(r"^[-*]\s+", "", stripped)
            bullet_items.append(ListItem(Paragraph(clean_inline(bullet_text), styles["bullet"])))
            i += 1
            continue

        flush_bullets()
        para_lines = [stripped]
        i += 1
        while i < len(lines):
            nxt = lines[i].strip()
            if not nxt or nxt.startswith("#") or nxt.startswith(">") or re.match(r"^[-*]\s+", nxt) or is_table_block(lines, i) or nxt == "---":
                break
            para_lines.append(nxt)
            i += 1
        story.append(Paragraph(clean_inline(" ".join(para_lines)), styles["body"]))

    flush_bullets()
    return story


def add_page_number(canvas, doc):
    canvas.saveState()
    canvas.setFont("STSong-Light", 8)
    canvas.setFillColor(colors.HexColor("#667085"))
    canvas.drawCentredString(A4[0] / 2, 10 * mm, f"第 {doc.page} 页")
    canvas.restoreState()


def render(input_path: Path, output_path: Path):
    text = input_path.read_text(encoding="utf-8")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        leftMargin=16 * mm,
        rightMargin=16 * mm,
        topMargin=16 * mm,
        bottomMargin=18 * mm,
        title=input_path.stem,
        author="Codex",
    )
    story = build_story(text)
    doc.build(story, onFirstPage=add_page_number, onLaterPages=add_page_number)


def main():
    parser = argparse.ArgumentParser(description="用 ReportLab 生成中文深度研究 PDF。")
    parser.add_argument("--input", required=True, help="输入 Markdown 文件")
    parser.add_argument("--output", required=True, help="输出 PDF 文件")
    args = parser.parse_args()
    render(Path(args.input), Path(args.output))
    print(f"完成：已生成 PDF {args.output}")


if __name__ == "__main__":
    main()
