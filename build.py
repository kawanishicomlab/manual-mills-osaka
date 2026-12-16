# /// script
# requires-python = ">=3.11"
# dependencies = ["markdown", "weasyprint"]
# ///
"""Markdown を印刷用 A4 PDF に変換する: uv run build.py"""
import re
from pathlib import Path

import markdown
from weasyprint import HTML

ROOT = Path(__file__).parent
OUT = ROOT / "dist"
# MANUAL は「開店前 / 営業中 / 閉店後」を1枚ずつに分ける
PAGE_PER_H2 = {"MANUAL"}

CSS = """
@page { size: A4; margin: 14mm 15mm; @bottom-right { content: counter(page) " / " counter(pages); font-size: 9pt; color: #666; } }
body { font-family: "Noto Sans CJK JP", sans-serif; font-size: 13pt; line-height: 1.55; }
h1 { font-size: 20pt; margin: 0 0 6mm; padding-bottom: 2mm; border-bottom: 2pt solid #000; }
h2 { font-size: 16pt; margin: 7mm 0 2mm; padding: 1mm 3mm; background: #222; color: #fff; break-after: avoid; }
h3 { font-size: 13pt; margin: 4mm 0 1mm; border-bottom: 0.5pt solid #888; break-after: avoid; }
ul, ol { margin: 1mm 0; padding-left: 7mm; }
li { margin: 0.8mm 0; }
li.task { list-style: none; margin-left: -7mm; }
li.task::before { content: "☐"; font-size: 15pt; margin-right: 2mm; }
p { margin: 1.5mm 0; }
section { break-inside: avoid; }
.page-per-h2 section.h2 + section.h2 { break-before: page; }
"""


def sections(html: str) -> str:
    """h2 ごとに <section> で包み、途中で改ページされないようにする。"""
    parts = re.split(r"(?=<h2>)", html)
    return parts[0] + "".join(f'<section class="h2">{p}</section>' for p in parts[1:])


def build(src: Path) -> Path:
    text = src.read_text(encoding="utf-8")
    html = markdown.markdown(text, extensions=["sane_lists"])
    html = html.replace("<li>[ ] ", '<li class="task">')
    cls = "page-per-h2" if src.stem in PAGE_PER_H2 else ""
    doc = f'<html lang="ja"><head><meta charset="utf-8"><style>{CSS}</style></head><body class="{cls}">{sections(html)}</body></html>'
    out = OUT / f"{src.stem}.pdf"
    HTML(string=doc, base_url=str(ROOT)).write_pdf(out)
    return out


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name in ("MANUAL", "COOK", "MENU"):
        print(build(ROOT / f"{name}.md"))
