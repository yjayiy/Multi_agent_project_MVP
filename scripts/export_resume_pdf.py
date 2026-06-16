# -*- coding: utf-8 -*-
"""Export resume markdown to PDF (Chinese font)."""
from __future__ import annotations

import re
from pathlib import Path

MD = Path(r"C:\Users\Redmi\Desktop") / "\u6768\u5609\u6bc5_\u7b80\u5386_2026\u65b0\u9636\u6bb5.md"
OUT = Path(r"C:\Users\Redmi\Desktop") / "\u6768\u5609\u6bc5_\u7b80\u5386_2026\u65b0\u9636\u6bb5.pdf"

FONT_CANDIDATES = [
    Path(r"C:\Windows\Fonts\msyh.ttc"),
    Path(r"C:\Windows\Fonts\msyhbd.ttc"),
    Path(r"C:\Windows\Fonts\simhei.ttf"),
    Path(r"C:\Windows\Fonts\simsun.ttc"),
]


def _find_font() -> Path:
    for p in FONT_CANDIDATES:
        if p.exists():
            return p
    raise FileNotFoundError("No Chinese font found under C:\\Windows\\Fonts")


def _strip_md(text: str) -> str:
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = text.replace("`", "")
    return text.strip()


def _parse_sections(md: str) -> list[tuple[str, str, list[str]]]:
    """Return list of (level, title, lines). level: title|h2|h3|body|bullet"""
    items: list[tuple[str, str, list[str]]] = []
    lines = md.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if not line or line == "---":
            i += 1
            continue
        if line.startswith("# "):
            items.append(("title", _strip_md(line[2:]), []))
        elif line.startswith("## "):
            items.append(("h2", _strip_md(line[3:]), []))
        elif line.startswith("### "):
            items.append(("h3", _strip_md(line[4:]), []))
        elif line.startswith("|") and i + 1 < len(lines) and "---" in lines[i + 1]:
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                if "---" not in lines[i]:
                    cells = [c.strip() for c in lines[i].strip("|").split("|")]
                    rows.append(cells)
                i += 1
            items.append(("table", "", rows))
            continue
        elif line.startswith("- "):
            items.append(("bullet", _strip_md(line[2:]), []))
        elif re.match(r"^\d+\.\s", line):
            items.append(("num", _strip_md(re.sub(r"^\d+\.\s", "", line)), []))
        elif line.startswith("*") and line.endswith("*"):
            i += 1
            continue
        else:
            items.append(("body", _strip_md(line), []))
        i += 1
    return items


def build_pdf() -> None:
    from fpdf import FPDF

    font_path = _find_font()
    md_text = MD.read_text(encoding="utf-8")
    sections = _parse_sections(md_text)

    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.add_font("cn", "", str(font_path))
    pdf.add_font("cn", "B", str(font_path))

    page_w = pdf.w - pdf.l_margin - pdf.r_margin

    def write_line(text: str, size: int = 10, style: str = "", lh: float = 6.0) -> None:
        pdf.set_font("cn", style=style, size=size)
        pdf.multi_cell(page_w, lh, text)

    for kind, title, extra in sections:
        if kind == "title":
            pdf.ln(2)
            write_line(title, size=18, style="B", lh=8)
            pdf.ln(1)
        elif kind == "h2":
            pdf.ln(3)
            write_line(title, size=13, style="B", lh=7)
            pdf.set_draw_color(180, 180, 180)
            pdf.line(pdf.l_margin, pdf.get_y(), pdf.w - pdf.r_margin, pdf.get_y())
            pdf.ln(2)
        elif kind == "h3":
            pdf.ln(2)
            write_line(title, size=11, style="B", lh=6.5)
        elif kind == "bullet":
            write_line("\u2022 " + title, size=9.5, lh=5.5)
        elif kind == "num":
            write_line(title, size=9.5, lh=5.5)
        elif kind == "body":
            if title:
                write_line(title, size=9.5, lh=5.5)
        elif kind == "table":
            rows: list[list[str]] = extra  # type: ignore[assignment]
            if not rows:
                continue
            pdf.set_font("cn", size=9)
            col_w = page_w / 4
            for r_idx, row in enumerate(rows):
                x0 = pdf.l_margin
                y0 = pdf.get_y()
                max_h = 0
                texts = []
                for c_idx, cell in enumerate(row[:4]):
                    while len(cell) < (4 - len(row)):
                        pass
                    texts.append(cell)
                while len(texts) < 4:
                    texts.append("")
                for c_idx, cell in enumerate(texts):
                    pdf.set_xy(x0 + c_idx * col_w, y0)
                    pdf.multi_cell(col_w, 5, cell, border=0)
                    max_h = max(max_h, pdf.get_y() - y0)
                pdf.set_y(y0 + max(max_h, 5) + 1)
            pdf.ln(1)

    pdf.output(str(OUT))
    print("OK", OUT, "size=", OUT.stat().st_size)


if __name__ == "__main__":
    build_pdf()
