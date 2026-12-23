# -*- coding: utf-8 -*-
"""把第四周报告 md 打印成 PDF

md -> HTML（markdown 扩展：tables / fenced_code）-> Edge headless 打印
"""

import os
import re
import subprocess
import sys

import markdown

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(BASE, "邢喜栋_组三_2025040015_第四周.md")
HTML = os.path.join(BASE, "_report_tmp.html")
PDF = os.path.join(BASE, "邢喜栋_组三_2025040015_第四周.pdf")

CSS = """
@page { size: A4; margin: 18mm 16mm; }
* { box-sizing: border-box; }
body {
  font-family: "Microsoft YaHei", "SimSun", sans-serif;
  font-size: 10.5pt; line-height: 1.75; color: #1a1a1a;
  margin: 0; padding: 0;
}
h1 { font-size: 19pt; text-align: center; margin: 0 0 6px; letter-spacing: 1px; }
h2 {
  font-size: 14pt; margin: 22px 0 10px; padding-left: 9px;
  border-left: 4px solid #c0392b; page-break-after: avoid;
}
h3 { font-size: 12pt; margin: 18px 0 8px; color: #111; page-break-after: avoid; }
h4 { font-size: 11pt; margin: 14px 0 6px; color: #333; page-break-after: avoid; }
p { margin: 7px 0; text-align: justify; }
ul, ol { margin: 7px 0 7px 0; padding-left: 22px; }
li { margin: 3px 0; }
strong { font-weight: 700; }
code {
  font-family: Consolas, "Microsoft YaHei", monospace;
  background: #f2f3f5; padding: 1px 4px; border-radius: 3px;
  font-size: 9.5pt; color: #b03a2e;
}
pre {
  background: #f7f8fa; border: 1px solid #dcdfe6; border-radius: 4px;
  padding: 9px 11px; margin: 9px 0; page-break-inside: avoid;
  white-space: pre-wrap; word-break: break-all;
}
pre code {
  background: none; padding: 0; color: #24292e;
  font-family: Consolas, "Microsoft YaHei", monospace;
  font-size: 9pt; line-height: 1.55;
}
table {
  border-collapse: collapse; width: 100%; margin: 10px 0;
  font-size: 9.5pt; page-break-inside: avoid;
}
th, td { border: 1px solid #b8bcc4; padding: 5px 7px; text-align: left; vertical-align: top; }
th { background: #eef0f3; font-weight: 700; }
tr:nth-child(even) td { background: #fafbfc; }
img {
  max-width: 92%; max-height: 148mm; display: block; margin: 10px auto;
  border: 1px solid #e0e0e0; page-break-inside: avoid;
}
th:first-child, td:first-child { white-space: nowrap; }
blockquote { margin: 8px 0; padding: 6px 12px; border-left: 3px solid #ccc; color: #555; }
"""


def main():
    with open(MD, encoding="utf-8") as f:
        text = f.read()

    # 抬头三行各自成段
    for key in ("**小组**", "**学号**"):
        text = text.replace("\n" + key, "\n\n" + key, 1)

    body = markdown.markdown(
        text,
        extensions=["tables", "fenced_code", "sane_lists"],
        output_format="html5",
    )

    html = (
        "<!DOCTYPE html><html lang=\"zh-CN\"><head><meta charset=\"utf-8\">"
        f"<title>邢喜栋 组三 2025040015 第四周实验报告</title>"
        f"<style>{CSS}</style></head><body>{body}</body></html>"
    )
    with open(HTML, "w", encoding="utf-8") as f:
        f.write(html)

    edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    if not os.path.exists(edge):
        sys.exit("找不到 Edge")

    cmd = [
        edge,
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        "--run-all-compositor-stages-before-draw",
        "--virtual-time-budget=12000",
        f"--print-to-pdf={PDF}",
        "file:///" + HTML.replace("\\", "/"),
    ]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    print("exit", r.returncode)
    if r.stderr:
        print(r.stderr[-800:])

    if not os.path.exists(PDF):
        sys.exit("PDF 没生成")
    print("PDF:", PDF, os.path.getsize(PDF), "bytes")


if __name__ == "__main__":
    main()
