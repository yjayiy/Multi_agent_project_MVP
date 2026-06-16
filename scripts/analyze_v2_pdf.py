# -*- coding: utf-8 -*-
from pathlib import Path

import fitz

p = Path(r"C:\Users\Redmi\Downloads") / "\u6768\u5609\u6bc5 - Agent\u5f00\u53d1\u5de5\u7a0b\u5e08\uff084\u5e74\uff09.pdf"
doc = fitz.open(str(p))
out = []
for pi in range(doc.page_count):
    page = doc[pi]
    out.append(f"=== page {pi + 1} ===")
    for b in page.get_text("dict")["blocks"]:
        if b.get("type") != 0:
            continue
        for line in b.get("lines", []):
            for s in line.get("spans", []):
                bold = "Bold" in s["font"] or "bd" in s["font"].lower()
                out.append(
                    f"size={s['size']:.1f} bold={bold} y={s['bbox'][1]:.1f} text={s['text']!r}"
                )
doc.close()
Path(r"C:\Users\Redmi\Desktop\agent_project_MVP\scripts\_pdf_v2_layout.txt").write_text(
    "\n".join(out), encoding="utf-8"
)
print("ok")
