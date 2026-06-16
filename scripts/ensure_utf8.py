# -*- coding: utf-8 -*-
"""Convert entire project to UTF-8; fix headers and known corrupted files."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP = {"venv", ".venv", ".idea", "__pycache__", ".git", "node_modules"}
EXT = {".py", ".md", ".txt", ".yaml", ".yml", ".json", ".sql", ".env", ".example"}
EXTRA_NAMES = {".env", ".env.example", "docker-compose.yml"}

POLICY_ARCHIVE = [
    {
        "chunk_id": "pol_2023_confirm",
        "content": (
            "2023\u5e74\u5168\u56fd\u7855\u58eb\u7814\u7a76\u751f\u62db\u8003\u7f51\u4e0a\u786e\u8ba4\u65f6\u95f4\u4e3a"
            "2023\u5e7410\u670826\u65e5\u81f32023\u5e7411\u67089\u65e5\u3002"
            "\u903e\u671f\u4e0d\u518d\u8865\u529e\uff0c\u8003\u751f\u987b\u767b\u5f55\u7814\u62db\u7f51\u6838\u5bf9\u5e76\u786e\u8ba4\u62a5\u540d\u4fe1\u606f\u3002"
        ),
        "doc_type": "policy",
        "exam_year": 2023,
        "source_url": "https://yz.chsi.com.cn",
    },
    {
        "chunk_id": "pol_2024_confirm",
        "content": (
            "2024\u5e74\u5168\u56fd\u7855\u58eb\u7814\u7a76\u751f\u62db\u8003\u7f51\u4e0a\u786e\u8ba4\u65f6\u95f4\u4e3a"
            "2024\u5e7410\u670826\u65e5\u81f32024\u5e7411\u670811\u65e5\u3002"
            "\u5404\u7701\u5177\u4f53\u5b89\u6392\u4ee5\u7701\u7ea7\u6559\u80b2\u62db\u8003\u673a\u6784\u516c\u544a\u4e3a\u51c6\u3002"
        ),
        "doc_type": "policy",
        "exam_year": 2024,
        "source_url": "https://yz.chsi.com.cn",
    },
    {
        "chunk_id": "pol_2023_exam_date",
        "content": (
            "2023\u5e74\u5168\u56fd\u7855\u58eb\u7814\u7a76\u751f\u62db\u8003\u521d\u8bd5\u65f6\u95f4\u4e3a"
            "2022\u5e7412\u670824\u65e5\u81f312\u670825\u65e5\uff08\u90e8\u5206\u79d1\u76ee12\u670826\u65e5\uff09\u3002"
        ),
        "doc_type": "policy",
        "exam_year": 2023,
        "source_url": "https://yz.chsi.com.cn",
    },
    {
        "chunk_id": "pol_2024_exam_date",
        "content": (
            "2024\u5e74\u5168\u56fd\u7855\u58eb\u7814\u7a76\u751f\u62db\u8003\u521d\u8bd5\u65f6\u95f4\u4e3a"
            "2023\u5e7412\u670823\u65e5\u81f312\u670824\u65e5\uff08\u90e8\u5206\u79d1\u76ee12\u670825\u65e5\uff09\u3002"
        ),
        "doc_type": "policy",
        "exam_year": 2024,
        "source_url": "https://yz.chsi.com.cn",
    },
    {
        "chunk_id": "pol_2023_transfer",
        "content": (
            "2023\u5e74\u8c03\u5242\u7cfb\u7edf\u5f00\u653e\u65f6\u95f4\u4e00\u822c\u4e3a3\u6708\u4e2d\u4e0b\u65ec\u81f34\u6708\u5e95\u3002"
            "\u8003\u751f\u987b\u767b\u5f55\u7814\u62db\u7f51\u8c03\u5242\u670d\u52a1\u7cfb\u7edf\u586b\u62a5\u8c03\u5242\u5fd7\u613f\uff0c\u6bcf\u6b21\u53ef\u586b\u62a53\u4e2a\u5e73\u884c\u8c03\u5242\u5fd7\u613f\u3002"
        ),
        "doc_type": "policy",
        "exam_year": 2023,
        "source_url": "https://yz.chsi.com.cn",
    },
    {
        "chunk_id": "pol_2024_transfer",
        "content": (
            "2024\u5e74\u8c03\u5242\u670d\u52a1\u7cfb\u7edf\u4e8e3\u670828\u65e5\u5f00\u901a\u3002"
            "\u8c03\u5242\u89c4\u5219\u4ee5\u5f53\u5e74\u300a\u5168\u56fd\u7855\u58eb\u7814\u7a76\u751f\u62db\u8003\u5de5\u4f5c\u7ba1\u7406\u89c4\u5b9a\u300b"
            "\u53ca\u62db\u751f\u5355\u4f4d\u516c\u544a\u4e3a\u51c6\u3002"
        ),
        "doc_type": "policy",
        "exam_year": 2024,
        "source_url": "https://yz.chsi.com.cn",
    },
    {
        "chunk_id": "sch_nju_cs_2023",
        "content": (
            "\u5357\u4eac\u5927\u5b662023\u5e74\u8ba1\u7b97\u673a\u79d1\u5b66\u4e0e\u6280\u672f\u5b66\u7855\u590d\u8bd5\u91c7\u7528\u7ebf\u4e0b\u5f62\u5f0f\uff0c"
            "\u590d\u8bd5\u5185\u5bb9\u5305\u62ec\u4e13\u4e1a\u8bfe\u7b14\u8bd5\u3001\u673a\u8bd5\u548c\u9762\u8bd5\u3002"
        ),
        "doc_type": "school",
        "exam_year": 2023,
        "university_name": "\u5357\u4eac\u5927\u5b66",
        "source_url": "https://yz.nju.edu.cn",
    },
    {
        "chunk_id": "sch_nju_cs_2024",
        "content": (
            "\u5357\u4eac\u5927\u5b662024\u5e74\u8ba1\u7b97\u673a\u79d1\u5b66\u4e0e\u6280\u672f\u5b66\u7855\u590d\u8bd5\u603b\u5206\u7ebf\u53ca\u590d\u8bd5\u540d\u5355"
            "\u4ee5\u7814\u7a76\u751f\u9662\u5b98\u7f51\u516c\u793a\u4e3a\u51c6\u3002"
        ),
        "doc_type": "school",
        "exam_year": 2024,
        "university_name": "\u5357\u4eac\u5927\u5b66",
        "source_url": "https://yz.nju.edu.cn",
    },
    {
        "chunk_id": "pol_2023_photo",
        "content": (
            "2023\u5e74\u7814\u62db\u7f51\u62a5\u540d\u7167\u7247\u8981\u6c42\uff1a\u8fd1\u671f\u514d\u51a0\u5f69\u8272\u8bc1\u4ef6\u7167\uff0c"
            "\u767d\u5e95\u6216\u84dd\u5e95\uff0cJPG/JPEG\u683c\u5f0f\u3002"
        ),
        "doc_type": "policy",
        "exam_year": 2023,
        "source_url": "https://yz.chsi.com.cn",
    },
    {
        "chunk_id": "pol_2024_photo",
        "content": (
            "2024\u5e74\u7814\u62db\u7f51\u62a5\u540d\u7167\u7247\u987b\u4e3a\u767d\u5e95\u8bc1\u4ef6\u7167\uff0c"
            "\u4e0d\u5f97\u4f69\u6234\u5e3d\u5b50\u3001\u58a8\u955c\uff0c\u5177\u4f53\u8981\u6c42\u4ee5\u7814\u62db\u7f51\u7f51\u62a5\u516c\u544a\u4e3a\u51c6\u3002"
        ),
        "doc_type": "policy",
        "exam_year": 2024,
        "source_url": "https://yz.chsi.com.cn",
    },
]


def read_text(path: Path) -> tuple[str, str]:
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]
    for enc in ("utf-8", "utf-8-sig", "gbk", "gb18030", "cp936"):
        try:
            return raw.decode(enc), enc
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace"), "replace"


def normalize_text(text: str) -> str:
    if text.startswith("# -*- coding: utf-8\n") and not text.startswith("# -*- coding: utf-8 -*-"):
        text = "# -*- coding: utf-8 -*-\n" + text[len("# -*- coding: utf-8\n") :]
    return text.replace("\r\n", "\n").replace("\r", "\n")


def should_process(path: Path) -> bool:
    if not path.is_file() or any(p in SKIP for p in path.parts):
        return False
    if path.name in EXTRA_NAMES:
        return True
    return path.suffix.lower() in EXT


def rewrite_known_files() -> None:
    archive = ROOT / "data" / "sample" / "policy_archive.json"
    archive.parent.mkdir(parents=True, exist_ok=True)
    archive.write_text(
        json.dumps(POLICY_ARCHIVE, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert project to UTF-8")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()

    if not args.verify:
        rewrite_known_files()

    converted = 0
    from_gbk = 0
    bad: list[str] = []

    for path in sorted(ROOT.rglob("*")):
        if not should_process(path):
            continue
        text, src = read_text(path)
        if src not in ("utf-8", "utf-8-sig"):
            from_gbk += 1
        text = normalize_text(text)
        if "\ufffd" in text or "??" in text:
            bad.append(str(path.relative_to(ROOT)))
        if args.verify:
            continue
        path.write_text(text, encoding="utf-8", newline="\n")
        converted += 1

    if args.verify:
        print(f"Files with possible corruption: {len(bad)}")
        for p in bad[:30]:
            print(f"  ! {p}")
        sys.exit(1 if bad else 0)

    print(f"UTF-8 done: {converted} files converted, {from_gbk} from GBK/CP936")
    if bad:
        print(f"Still suspicious ({len(bad)}):")
        for p in bad[:10]:
            print(f"  ! {p}")
    log = ROOT / "utf8_conversion.log"
    log.write_text(
        f"converted={converted}\nfrom_gbk={from_gbk}\nsuspicious={len(bad)}\n"
        + "\n".join(bad[:50]),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
