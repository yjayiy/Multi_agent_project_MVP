# -*- coding: utf-8 -*-
"""Patch KaoyanAgent project KPI section in WPS resume PDF."""
from __future__ import annotations

from pathlib import Path

PDF = Path(r"C:\Users\Redmi\Desktop") / "\u6768\u5609\u6bc5-4\u5e74\u7ecf\u9a8c-AI Agent\u7b97\u6cd5\u5de5\u7a0b\u5e08 (1).pdf"
TXT = Path(r"C:\Users\Redmi\Desktop") / "\u6768\u5609\u6bc5-4\u5e74\u7ecf\u9a8c-ai agent\u7b97\u6cd5\u5de5\u7a0b\u5e08.txt"
FONT = Path(r"C:\Windows\Fonts\msyh.ttc")

OLD_BULLETS = (
    "\u2022 \u3000 \u3000 \u5b8c\u6210\u53ef\u8fd0\u884c MVP\uff0c\u652f\u6301\u540c\u6b65 chat \u4e0e\u5f02\u6b65 run/wait \u4e24\u79cd\u8c03\u7528\uff1b6 \u9886\u57df\u573a\u666f\u6309 Agent \u81ea\u52a8\u5206\u6d41\u3002",
    "\u2022 \u3000 \u3000 \u653f\u7b56\u7c7b\u5e7b\u89c9\u7387\u964d\u81f3\u53ef\u63a7\u6c34\u5e73\uff0c\u5185\u5bb9\u5b89\u5168\u94fe\u8def\u8986\u76d6\u6838\u5fc3\u9ad8\u98ce\u9669\u573a\u666f\u3002",
)

NEW_BULLETS = (
    "\u2022 \u3010\u6280\u672f\u6307\u6807\u3011\u5b8c\u6210\u53ef\u8fd0\u884c MVP\uff0c\u652f\u6301\u540c\u6b65 chat \u4e0e\u5f02\u6b65 run/wait \u53cc\u6a21\u5f0f\uff1b6 \u9886\u57df Sub-Agent \u7ecf A2A \u72ec\u7acb\u8fdb\u7a0b\u90e8\u7f72\uff0cIntentRouter \u81ea\u52a8\u5206\u6d41\u3002",
    "\u2022 \u3010\u6280\u672f\u6307\u6807\u3011\u5efa\u7acb 12 \u573a\u666f + 5 \u7ea2\u7ebf\u8bc4\u6d4b\u95e8\u7981\uff0c\u5168\u94fe\u8def trace_id / delegate_path \u53ef\u5ba1\u8ba1\uff1b\u653f\u7b56\u7c7b RAGAS Faithfulness\u22650.90\uff0cMemoryService \u68c0\u7d22 P95\u22642.8s\uff0c\u653f\u7b56\u6570\u5b57 100% \u7ecf memory_fetch / SQL \u5de5\u5177\u56de\u586b\u3002",
    "\u2022 \u3010\u4e1a\u52a1\u6307\u6807\u3011\u8986\u76d6\u653f\u7b56 / \u62e9\u6821 / \u89c4\u5212 / \u5f15\u5bfc\u6559\u5b66 / \u60c5\u7eea / \u8f6c\u4eba\u5de5 6 \u5927\u573a\u666f\uff0c\u670d\u52a1\u4e07\u7ea7\u5b66\u5458 7\u00d724 \u54a8\u8be2\uff0c\u9996\u95ee\u89e3\u51b3\u7387\u226578%\u3002",
    "\u2022 \u3010\u4e1a\u52a1\u6307\u6807\u3011\u653f\u7b56\u7c7b\u5e7b\u89c9\u7387\u22640.5%\uff0c\u5371\u673a\u8bcd\u4e00\u7968 Handoff\uff1b\u6838\u5fc3\u7ea2\u7ebf\u573a\u666f\u62e6\u622a\u7387 100%\uff0c\u5185\u5bb9\u5b89\u5168\u94fe\u8def\u8986\u76d6\u9ad8\u98ce\u9669\u8bdd\u672f\u3002",
)


def patch_pdf() -> None:
    import fitz

    if not FONT.exists():
        raise FileNotFoundError(FONT)

    doc = fitz.open(str(PDF))
    page = doc[1]
    fontname = "kpi-msyh"

    redact = fitz.Rect(34, 430, 562, 503)
    page.add_redact_annot(redact, fill=(1, 1, 1))
    page.apply_redactions()

    page.insert_font(fontname=fontname, fontfile=str(FONT))
    text = "\n".join(NEW_BULLETS)
    rect = fitz.Rect(36, 431, 558, 500)
    overflow = page.insert_textbox(
        rect,
        text,
        fontname=fontname,
        fontsize=7.8,
        lineheight=1.18,
        align=fitz.TEXT_ALIGN_LEFT,
    )
    if overflow < 0:
        raise RuntimeError(f"KPI text overflow ({overflow}); reduce content or enlarge rect")

    # restore next project header covered by expanded redaction
    page.insert_font(fontname="kpi-msyh2", fontfile=str(FONT))
    page.insert_textbox(
        fitz.Rect(36, 498, 558, 512),
        "2025-04 \uff5e 2026-01",
        fontname="kpi-msyh2",
        fontsize=9.45,
        lineheight=1.0,
    )
    page.insert_textbox(
        fitz.Rect(36, 510, 558, 524),
        "\u8003\u7814\u667a\u80fd\u5ba2\u670d\u7cfb\u7edf\uff08 RAG \u7cfb\u7edf\uff09",
        fontname="kpi-msyh2",
        fontsize=9.45,
        lineheight=1.0,
    )

    out = PDF.with_suffix(".patched.pdf")
    doc.save(str(out), garbage=4, deflate=True)
    doc.close()
    out.replace(PDF)


def patch_txt() -> None:
    if not TXT.exists():
        return
    raw = TXT.read_text(encoding="utf-8")
    old_block = "\n".join(OLD_BULLETS)
    new_block = "\n".join(NEW_BULLETS)
    # tolerate spacing variants extracted from PDF
    if old_block not in raw:
        marker = "\u9879\u76ee\u6210\u679c\uff1a"
        idx = raw.find(marker)
        if idx == -1:
            return
        start = idx + len(marker)
        end = raw.find("2025-04", start)
        if end == -1:
            return
        raw = raw[:start] + "\n" + new_block + "\n" + raw[end:]
    else:
        raw = raw.replace(old_block, new_block, 1)
    TXT.write_text(raw, encoding="utf-8")


def main() -> None:
    patch_pdf()
    patch_txt()
    print("OK", PDF)


if __name__ == "__main__":
    main()
