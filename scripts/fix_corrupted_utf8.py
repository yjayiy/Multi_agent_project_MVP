# -*- coding: utf-8 -*-
"""Fix known corrupted UTF-8 files by rewriting from Unicode strings."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP = {"venv", ".venv", ".idea", "__pycache__", ".git", "node_modules"}


def _c(*parts: str) -> str:
    return "".join(parts)


POLICY_ARCHIVE = [
    {
        "chunk_id": "pol_2023_confirm",
        "content": _c(
            "2023\u5e74\u5168\u56fd\u7855\u58eb\u7814\u7a76\u751f\u62db\u8003\u7f51\u4e0a\u786e\u8ba4\u65f6\u95f4\u4e3a",
            "2023\u5e7410\u670826\u65e5\u81f32023\u5e7411\u67089\u65e5\u3002",
            "\u903e\u671f\u4e0d\u518d\u8865\u529e\uff0c\u8003\u751f\u987b\u767b\u5f55\u7814\u62db\u7f51\u6838\u5bf9\u5e76\u786e\u8ba4\u62a5\u540d\u4fe1\u606f\u3002",
        ),
        "doc_type": "policy",
        "exam_year": 2023,
        "source_url": "https://yz.chsi.com.cn",
    },
    {
        "chunk_id": "pol_2024_confirm",
        "content": _c(
            "2024\u5e74\u5168\u56fd\u7855\u58eb\u7814\u7a76\u751f\u62db\u8003\u7f51\u4e0a\u786e\u8ba4\u65f6\u95f4\u4e3a",
            "2024\u5e7410\u670826\u65e5\u81f32024\u5e7411\u670811\u65e5\u3002",
            "\u5404\u7701\u5177\u4f53\u5b89\u6392\u4ee5\u7701\u7ea7\u6559\u80b2\u62db\u8003\u673a\u6784\u516c\u544a\u4e3a\u51c6\u3002",
        ),
        "doc_type": "policy",
        "exam_year": 2024,
        "source_url": "https://yz.chsi.com.cn",
    },
    {
        "chunk_id": "pol_2023_transfer",
        "content": _c(
            "2023\u5e74\u8c03\u5242\u7cfb\u7edf\u5f00\u653e\u65f6\u95f4\u4e00\u822c\u4e3a3\u6708\u4e2d\u4e0b\u65ec\u81f34\u6708\u5e95\u3002",
            "\u8003\u751f\u987b\u767b\u5f55\u7814\u62db\u7f51\u8c03\u5242\u670d\u52a1\u7cfb\u7edf\u586b\u62a5\u8c03\u5242\u5fd7\u613f\u3002",
        ),
        "doc_type": "policy",
        "exam_year": 2023,
        "source_url": "https://yz.chsi.com.cn",
    },
    {
        "chunk_id": "pol_2024_transfer",
        "content": _c(
            "2024\u5e74\u8c03\u5242\u670d\u52a1\u7cfb\u7edf\u4e8e3\u670828\u65e5\u5f00\u901a\u3002",
            "\u8c03\u5242\u89c4\u5219\u4ee5\u5f53\u5e74\u300a\u5168\u56fd\u7855\u58eb\u7814\u7a76\u751f\u62db\u8003\u5de5\u4f5c\u7ba1\u7406\u89c4\u5b9a\u300b",
            "\u53ca\u62db\u751f\u5355\u4f4d\u516c\u544a\u4e3a\u51c6\u3002",
        ),
        "doc_type": "policy",
        "exam_year": 2024,
        "source_url": "https://yz.chsi.com.cn",
    },
]


def fix_coding_headers() -> int:
    count = 0
    for path in ROOT.rglob("*.py"):
        if any(p in SKIP for p in path.parts):
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if text.startswith("# -*- coding: utf-8\n") and not text.startswith("# -*- coding: utf-8 -*-"):
            path.write_text(
                "# -*- coding: utf-8 -*-\n" + text[len("# -*- coding: utf-8\n") :],
                encoding="utf-8",
                newline="\n",
            )
            count += 1
    return count


def main() -> None:
    archive_path = ROOT / "data" / "sample" / "policy_archive.json"
    archive_path.write_text(
        json.dumps(POLICY_ARCHIVE, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    headers = fix_coding_headers()
    subprocess.run([sys.executable, str(ROOT / "scripts" / "ensure_utf8.py")], cwd=str(ROOT))
    print(f"UTF-8 fix done: policy_archive rewritten, {headers} coding headers normalized")


if __name__ == "__main__":
    main()
