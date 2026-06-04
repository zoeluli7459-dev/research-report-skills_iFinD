#!/usr/bin/env python3
"""将 Markdown 深度研究报告直接渲染为 PDF。"""

from __future__ import annotations

import argparse
import base64
import contextlib
import html
import io
import json
import re
import shutil
import socket
import subprocess
import tempfile
import time
import urllib.request
from pathlib import Path

import markdown
import websocket


DEFAULT_CSS = """
body {
  font-family: "PingFang SC", "Microsoft YaHei", "Noto Sans CJK SC", Arial, sans-serif;
  color: #1f2933;
  font-size: 14px;
  line-height: 1.62;
  max-width: 920px;
  margin: 36px auto;
  padding: 0 24px;
}
h1 { color: #0f2f4a; border-bottom: 2px solid #1f5d8f; padding-bottom: 8px; }
h2 { color: #153e63; border-left: 4px solid #2b7bb9; padding-left: 8px; margin-top: 28px; }
h3 { color: #244761; margin-top: 20px; }
table { width: 100%; border-collapse: collapse; margin: 12px 0 18px; font-size: 13px; }
th, td { border: 1px solid #cdd7e1; padding: 7px 8px; vertical-align: top; }
th { background: #e8f1f8; color: #173b57; }
blockquote { border-left: 4px solid #6aa1cf; background: #f4f8fb; padding: 8px 12px; }
code { background: #f2f4f7; padding: 1px 3px; border-radius: 3px; }
.citation { color: #1f5d8f; font-weight: 600; }
"""


def load_css(style: str | None) -> str:
    if style:
        path = Path(style)
        if path.exists():
            return path.read_text(encoding="utf-8")
    return DEFAULT_CSS


def extract_title(markdown_text: str) -> str:
    match = re.search(r"^#\s+(.+)$", markdown_text, flags=re.MULTILINE)
    if not match:
        return "深度研究报告"
    return re.sub(r"[\\/:*?\"<>|]+", "_", match.group(1)).strip()[:80] or "深度研究报告"


def markdown_to_html(markdown_text: str, css: str, title: str) -> str:
    body = markdown.markdown(
        markdown_text,
        extensions=["tables", "fenced_code", "toc", "sane_lists"],
        output_format="html5",
    )
    body = strip_local_pdf_links(body)
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <title>{html.escape(title)}</title>
  <style>{css}</style>
</head>
<body>
{body}
</body>
</html>
"""


def strip_local_pdf_links(html_text: str) -> str:
    """Keep public links clickable, but avoid embedding local file paths in PDFs."""

    def replace(match: re.Match[str]) -> str:
        href = html.unescape(match.group(1)).strip()
        extra_attrs = match.group(2)
        inner_html = match.group(3)
        if href.startswith(("http://", "https://", "mailto:", "#")):
            return match.group(0)
        return f'<span class="citation"{extra_attrs}>{inner_html}</span>'

    return re.sub(
        r'<a\s+href="([^"]+)"([^>]*)>(.*?)</a>',
        replace,
        html_text,
        flags=re.IGNORECASE | re.DOTALL,
    )


def try_weasyprint(html_text: str, output_pdf: Path, css_text: str) -> bool:
    try:
        capture = io.StringIO()
        with contextlib.redirect_stdout(capture), contextlib.redirect_stderr(capture):
            from weasyprint import CSS, HTML  # type: ignore
            from weasyprint.text.fonts import FontConfiguration  # type: ignore
    except Exception as exc:
        reason = str(exc).splitlines()[0]
        if len(reason) > 180:
            reason = reason[:177] + "..."
        print(f"警告：WeasyPrint 不可用：{reason}")
        return False

    try:
        output_pdf.parent.mkdir(parents=True, exist_ok=True)
        font_config = FontConfiguration()
        HTML(string=html_text).write_pdf(
            str(output_pdf),
            stylesheets=[CSS(string=css_text, font_config=font_config)],
            font_config=font_config,
        )
        print(f"完成：已生成 PDF {output_pdf}")
        return True
    except Exception as exc:
        reason = str(exc).splitlines()[0]
        if len(reason) > 180:
            reason = reason[:177] + "..."
        print(f"警告：PDF 渲染失败：{reason}")
        return False


def find_chrome() -> str | None:
    candidates = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        shutil.which("google-chrome"),
        shutil.which("google-chrome-stable"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
        shutil.which("chrome"),
    ]
    for candidate in candidates:
        if candidate and Path(candidate).exists():
            return str(candidate)
    return None


def try_chrome_print(html_path: Path, output_pdf: Path) -> bool:
    chrome = find_chrome()
    if not chrome:
        print("警告：未找到 Chrome/Chromium，无法使用浏览器打印 PDF。")
        return False

    output_pdf.parent.mkdir(parents=True, exist_ok=True)
    port = find_free_port()
    with tempfile.TemporaryDirectory(prefix="deep_research_chrome_") as user_data_dir:
        command = [
            chrome,
            "--headless=new",
            "--disable-gpu",
            "--no-first-run",
            "--no-default-browser-check",
            "--remote-allow-origins=*",
            f"--remote-debugging-port={port}",
            f"--user-data-dir={user_data_dir}",
            html_path.resolve().as_uri(),
        ]
        proc = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            if print_pdf_with_devtools(port, output_pdf):
                print(f"完成：已生成 PDF {output_pdf}")
                return True
        except Exception as exc:
            reason = str(exc).splitlines()[0]
            print(f"警告：Chrome 打印 PDF 失败：{reason}")
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                proc.kill()

    return False


def find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def fetch_json(url: str, timeout: float = 1.0):
    with urllib.request.urlopen(url, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def wait_for_debug_target(port: int, timeout: float = 10.0) -> str:
    deadline = time.time() + timeout
    last_error = ""
    while time.time() < deadline:
        try:
            targets = fetch_json(f"http://127.0.0.1:{port}/json/list")
            for target in targets:
                if target.get("type") == "page" and target.get("webSocketDebuggerUrl"):
                    return target["webSocketDebuggerUrl"]
        except Exception as exc:
            last_error = str(exc)
        time.sleep(0.15)
    raise RuntimeError(f"等待 Chrome DevTools 目标超时：{last_error}")


def print_pdf_with_devtools(port: int, output_pdf: Path) -> bool:
    websocket_url = wait_for_debug_target(port)
    ws = websocket.create_connection(websocket_url, timeout=10)
    try:
        def call(method: str, params: dict | None = None):
            call.counter += 1
            ws.send(json.dumps({"id": call.counter, "method": method, "params": params or {}}))
            while True:
                message = json.loads(ws.recv())
                if message.get("id") == call.counter:
                    if "error" in message:
                        raise RuntimeError(message["error"].get("message", str(message["error"])))
                    return message.get("result", {})

        call.counter = 0
        call("Page.enable")
        call("Runtime.evaluate", {"expression": "document.fonts ? document.fonts.ready : Promise.resolve()", "awaitPromise": True})

        footer_template = """
        <div style="width:100%; box-sizing:border-box; padding:0 16mm; text-align:center; color:#667085; font-size:7px; line-height:1.25; font-family:Arial, sans-serif;">
          <div style="height:9px;">第 <span class="pageNumber"></span> 页 / 共 <span class="totalPages"></span> 页</div>
          <div style="height:9px;">内容由AI生成，不构成投资建议</div>
        </div>
        """
        result = call(
            "Page.printToPDF",
            {
                "printBackground": True,
                "displayHeaderFooter": True,
                "headerTemplate": "<span></span>",
                "footerTemplate": footer_template,
                "preferCSSPageSize": True,
                "marginTop": 0.35,
                "marginBottom": 0.45,
                "marginLeft": 0.0,
                "marginRight": 0.0,
            },
        )
        data = result.get("data")
        if not data:
            return False
        output_pdf.write_bytes(base64.b64decode(data))
        return output_pdf.exists() and output_pdf.stat().st_size > 0
    finally:
        ws.close()


def write_html(path: Path, html_text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html_text, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="将 Markdown 深度研究报告渲染为 PDF。")
    parser.add_argument("--input", required=True, help="输入 Markdown 文件")
    parser.add_argument("--output", default="", help="输出 PDF 文件")
    parser.add_argument("--style", default="", help="CSS 样式文件")
    parser.add_argument("--html-output", default="", help="可选 HTML 输出路径；不传则不保留中间 HTML")
    args = parser.parse_args()

    input_path = Path(args.input)
    markdown_text = input_path.read_text(encoding="utf-8")
    title = extract_title(markdown_text)
    css = load_css(args.style)
    html_text = markdown_to_html(markdown_text, css, title)

    output_pdf = Path(args.output) if args.output else input_path.with_suffix(".pdf")

    if try_weasyprint(html_text, output_pdf, css):
        if args.html_output:
            write_html(Path(args.html_output), html_text)
        return

    if args.html_output:
        html_output = Path(args.html_output)
        write_html(html_output, html_text)
        if try_chrome_print(html_output, output_pdf):
            return
        print(f"完成：已生成 HTML 兜底文件 {html_output}")
        return

    with tempfile.TemporaryDirectory(prefix="deep_research_pdf_") as temp_dir:
        html_output = Path(temp_dir) / f"{output_pdf.stem}.html"
        write_html(html_output, html_text)
        if try_chrome_print(html_output, output_pdf):
            return

    fallback_html = output_pdf.with_suffix(".html")
    write_html(fallback_html, html_text)
    print(f"完成：已生成 HTML 兜底文件 {fallback_html}")
    print("请安装 WeasyPrint 系统依赖，或安装 Chrome/Chromium 后重新运行。")


if __name__ == "__main__":
    main()
