# -*- coding: utf-8 -*-
"""Generate OpenClaw memory module summary (~10k chars) on Desktop."""
from __future__ import annotations

import re
from pathlib import Path

SRC = Path(r"c:\Users\Redmi\xwechat_files\wxid_2ulh3r8eqjag22_7176\msg\file\2026-06") / "\u5c0f\u9f99\u867e\u8be6\u89e3.md"
OUT = Path(r"C:\Users\Redmi\Desktop") / "OpenClaw\u8bb0\u5fc6\u6a21\u5757\u6df1\u5ea6\u5f52\u7eb3.md"
TARGET_LEN = 10000


def _extract(text: str, start: str, end: str) -> str:
    pat = re.escape(start) + r".*?(?=" + re.escape(end) + r")"
    m = re.search(pat, text, re.S)
    return m.group(0) if m else ""


def _toc(entries: list[tuple[str, str]]) -> str:
    lines = ["## \u76ee\u5f55\n"]
    for anchor, title in entries:
        lines.append(f"- [{title}](#{anchor})\n")
    lines.append("\n---\n\n")
    return "".join(lines)


def _section(anchor: str, heading: str, body: str) -> str:
    if not body.strip():
        return ""
    return f'<a id="{anchor}"></a>\n\n{heading}\n\n{body.strip()}\n\n---\n\n'


SYNTHESIS_BLOCKS = {
    "sec-11": (
        "## 11. \u56db\u5c42\u8bb0\u5fc6\u6a21\u578b\u901f\u67e5\u8868\n\n"
        "| \u5c42\u7ea7 | \u540d\u79f0 | \u6838\u5fc3\u804c\u8d23 |\n"
        "|------|------|----------|\n"
        "| L0 | Transcript | sessionKey \u843d\u76d8\u3001\u4e32\u884c\u3001\u5199\u9501 |\n"
        "| L1 | Context Engine | assemble/ingest/compact/afterTurn |\n"
        "| L2 | Skills | \u542f\u52a8\u5feb\u7167\u6ce8\u5165 system |\n"
        "| L3 | Memory \u63d2\u4ef6 | MEMORY.md\u3001search/get\u3001wiki/lancedb |"
    ),
    "sec-12": (
        "## 12. \u5b98\u65b9 Memory \u8865\u5145\uff08docs.openclaw.ai/concepts/memory\uff09\n\n"
        "### 12.1 \u843d\u76d8\u54f2\u5b66\n\n"
        "\u6a21\u578b\u53ea\u300c\u8bb0\u5f97\u300d\u5199\u5165\u78c1\u76d8\u7684\u5185\u5bb9\uff0c\u65e0\u9690\u85cf\u72b6\u6001\u3002"
        "\u7528\u6237\u53ef\u76f4\u63a5\u8bf4 Remember that...\uff0cAgent \u5199\u5165 MEMORY.md \u6216 daily notes\u3002\n\n"
        "### 12.2 \u6587\u4ef6\u5206\u5de5\n\n"
        "- **MEMORY.md**\uff1a\u957f\u671f curated\uff1bDM bootstrap \u52a0\u8f7d\uff1b\u8d85 budget \u622a\u65ad\u6ce8\u5165\u526f\u672c\u3002\n"
        "- **memory/YYYY-MM-DD.md**\uff1a\u5de5\u4f5c\u5c42\u65e5\u8bb0\uff1bindexed \u4f9b search\uff1b\u4e0d\u6bcf\u8f6e\u5168\u91cf\u6ce8\u5165\u3002\n"
        "- **DREAMS.md**\uff1aDreaming \u4eba\u5ba1\u6458\u8981\u3002\n\n"
        "### 12.3 \u5de5\u5177\u4e0e\u540e\u7aef\n\n"
        "- memory_search\uff1a\u8bed\u4e49/hybrid \u68c0\u7d22\uff1bmemory_get \u8bfb\u6587\u4ef6\u3002\n"
        "- \u9ed8\u8ba4 memory-core\uff1aSQLite + hybrid\u3002\n"
        "- memory-wiki\uff1awiki vault + wiki_* \u5de5\u5177\u3002\n"
        "- memory-lancedb\uff1aauto-recall/capture\u3002\n"
        "- QMD / Honcho \u7b49\u53ef\u9009\u540e\u7aef\u3002\n\n"
        "### 12.4 Action-sensitive \u4e0e Commitments\n\n"
        "\u884c\u4e3a\u8fb9\u754c\u8bb0\u5fc6\uff1a\u5ba1\u6279\u3001\u8fc7\u671f\u3001\u8de8 session \u4ea4\u63a5\u7b49\u3002"
        "Memory \u4e0d enforce \u7b56\u7565\uff0c\u786c\u63a7\u5236\u9760 approval/\u6c99\u7bb1/\u5b9a\u65f6\u4efb\u52a1\u3002\n"
        "Inferred commitments \u8d70 heartbeat\uff1b\u7cbe\u786e\u63d0\u9192\u7528 scheduled tasks\u3002\n\n"
        "### 12.5 Dreaming \u4e0e memory flush\n\n"
        "Dreaming opt-in\uff1bcron sweep\uff1b\u4ec5 deep promotion \u5199 MEMORY.md\u3002\n"
        "compact \u524d **memory flush** \u9ed8\u8ba4\u9759\u9ed8 turn \u4fc3\u843d\u76d8\uff1b\u53ef\u6307\u5b9a flush \u4e13\u7528\u672c\u5730\u6a21\u578b\u3002\n\n"
        "### 12.6 CLI\n\n"
        "```bash\nopenclaw memory status\nopenclaw memory search \"query\"\nopenclaw memory index --force\n```"
    ),
    "sec-13": (
        "## 13. Context Engine \u63d2\u4ef6\u8981\u70b9\uff08\u5b98\u65b9 context-engine\uff09\n\n"
        "\u751f\u547d\u5468\u671f\uff1aingest \u2192 assemble \u2192 compact \u2192 afterTurn\u3002\n\n"
        "- assemble \u53ef\u8fd4\u56de systemPromptAddition\uff08buildMemorySystemPromptAddition\uff09\u3002\n"
        "- ownsCompaction=true \u65f6\u5f15\u64ce\u62e5\u6709 compact\u3002\n"
        "- delegateCompactionToRuntime \u59d4\u6258\u6838\u5fc3\u843d\u76d8\u683c\u5f0f\u3002\n"
        "- \u5f15\u64ce\u5931\u8d25 quarantine \u2192 \u56de\u9000 legacy\u3002\n"
        "- \u5b50 Agent \u5171\u7528 resolveContextEngine\u3002"
    ),
    "sec-14": (
        "## 14. \u5355\u8f6e DM \u65f6\u5e8f\u793a\u4f8b\n\n"
        "```\nT0 \u6e20\u9053\u6536\u6d88\u606f\nT1 Turn+resolveAgentRoute \u2192 sessionKey\nT2 \u961f\u5217+\u5199\u9501\nT3 L0 \u8ffd\u52a0 user\nT4 L1 assemble\nT5 L2 skills \u5728 system\nT6 \u6a21\u578b+memory_search\nT7 \u6d41\u5f0f\u8f93\u51fa\nT8 afterTurn/ingest\nT9 L0 \u6301\u4e45\u5316\nT10 \u51fa\u7ad9\n```\n\n"
        "\u82e5 compact\uff1aT4 \u524d\u63d2\u5165 memory flush turn\u3002"
    ),
    "sec-15": (
        "## 15. \u4e0e\u4f20\u7edf Agent / \u5de5\u4e1a RAG \u5bf9\u7167\n\n"
        "| \u7ef4\u5ea6 | \u4f20\u7edf | OpenClaw | \u5de5\u4e1a RAG |\n"
        "|------|------|----------|----------|\n"
        "| \u5386\u53f2 | \u5185\u5b58 messages | \u843d\u76d8+\u9501 | DB |\n"
        "| \u4e0a\u4e0b\u6587 | \u622a N \u8f6e | Context Engine | memory_fetch |\n"
        "| \u957f\u671f | \u53ef\u9009 RAG | Markdown+\u63d2\u4ef6 | Milvus+CRAG |\n"
        "| \u9759\u6001 | \u5de8 prompt | Skills | prompts/*.txt |"
    ),
    "sec-16": (
        "## 16. \u914d\u7f6e\u901f\u67e5\n\n"
        "```json5\n{\n  plugins: {\n    slots: { contextEngine: \"legacy\", memory: \"memory-core\" }\n  },\n"
        "  agents: { defaults: { memorySearch: { provider: \"openai\" } } }\n}\n```\n\n"
        "\u8def\u5f84\uff1a~/.openclaw/openclaw.json\uff1bagents/<agentId>/\uff1bworkspace \u8bb0\u5fc6\u6587\u4ef6\u3002"
    ),
    "sec-17": (
        "## 17. \u5b9e\u8df5\u4e0e FAQ\n\n"
        "**\u6392\u969c**\uff1aL0 transcript \u2192 L1 assemble \u2192 L2 skill \u2192 L3 search\u3002\n\n"
        "**Q**\uff1a\u6709\u5355\u4e00 MemoryService\uff1f **A**\uff1a\u65e0\uff0c\u56db\u5c42+memory slot\u3002\n\n"
        "**Q**\uff1aSkills \u7b97\u8bb0\u5fc6\uff1f **A**\uff1a\u9759\u6001\u77e5\u8bc6\uff0c\u975e\u5bf9\u8bdd\u5386\u53f2\u3002\n\n"
        "**Q**\uff1a\u538b\u7f29\u4f1a\u4e22\u5417\uff1f **A**\uff1a\u9ed8\u8ba4 flush \u5728 compact \u524d\u4fc3\u843d\u76d8\u3002"
    ),
    "sec-18": (
        "## 18. \u5b98\u65b9\u94fe\u63a5\n\n"
        "- https://docs.openclaw.ai/concepts/memory\n"
        "- https://docs.openclaw.ai/concepts/context-engine\n"
        "- https://docs.openclaw.ai/concepts/agent-loop\n"
        "- https://docs.openclaw.ai/concepts/compaction"
    ),
}


def main() -> None:
    text = SRC.read_text(encoding="utf-8")

    ex_11 = _extract(text, "## 1.1 \u5404\u6a21\u5757", "---")
    ex_8 = _extract(text, "## 8. \u4e0a\u4e0b\u6587\u3001\u8bb0\u5fc6\u4e0e Skills", "## 9.")
    ex_53 = _extract(text, "### 5.3 \u7ba1\u9053", "### 5.4")
    ex_54 = _extract(text, "### 5.4 \u5e76\u53d1\u4e0e\u4e00\u81f4\u6027", "### 5.5")
    ex_56 = _extract(text, "### 5.6 \u515c\u5e95\u4e0e\u5bb9\u9519", "## 6.")
    ex_73 = _extract(text, "### 7.3 \u8def\u7531", "### 7.4")
    ex_74 = _extract(text, "### 7.4 Turn \u7ba1\u7ebf", "### 7.5")
    ex_77 = _extract(text, "### 7.7 \u515c\u5e95\u4e0e\u5bb9\u9519", "## 8.")
    ex_112 = _extract(text, "### 11.2 Prompt cache", "### 11.3")
    ex_13 = _extract(text, "## 13. \u5c0f\u7ed3", "**\u53c2\u8003\u94fe\u63a5**")

    toc_entries: list[tuple[str, str]] = [
        ("sec-0", "0. \u9605\u8bfb\u5730\u56fe"),
        ("sec-1", "1. \u6a21\u5757\u5bf9\u7167\u8868\uff08\u00a71.1\uff09"),
        ("sec-2", "2. \u6458\u5f55 \u00a78 \u539f\u6587\uff1a\u4e0a\u4e0b\u6587\u3001\u8bb0\u5fc6\u4e0e Skills"),
        ("sec-3", "3. \u6458\u5f55 \u00a75.3 Agent \u7ba1\u9053\uff08\u8bb0\u5fc6\u76f8\u5173\u6b65\u9aa4\uff09"),
        ("sec-4", "4. \u6458\u5f55 \u00a75.4 \u5e76\u53d1\u4e0e transcript \u5199\u9501"),
        ("sec-5", "5. \u6458\u5f55 \u00a75.6 Agent \u5faa\u73af\u515c\u5e95\uff08\u538b\u7f29/\u5199\u9501\uff09"),
        ("sec-6", "6. \u6458\u5f55 \u00a77.3 \u8def\u7531\u4e0e sessionKey"),
        ("sec-7", "7. \u6458\u5f55 \u00a77.4 Turn \u7ba1\u7ebf\uff08assemble \u524d\u540e\u987a\u5e8f\uff09"),
        ("sec-8", "8. \u6458\u5f55 \u00a77.7 \u8def\u7531+Turn \u515c\u5e95"),
        ("sec-9", "9. \u6458\u5f55 \u00a711.2 \u4e0e transcript \u5b57\u8282\u4fdd\u7559"),
        ("sec-10", "10. \u6458\u5f55 \u00a713 \u5c0f\u7ed3\uff08Gateway/\u8def\u7531/Context\uff09"),
        ("sec-11", "11. \u56db\u5c42\u8bb0\u5fc6\u6a21\u578b\u901f\u67e5\u8868"),
        ("sec-12", "12. \u5b98\u65b9 Memory \u8865\u5145"),
        ("sec-13", "13. Context Engine \u63d2\u4ef6\u8981\u70b9"),
        ("sec-14", "14. \u5355\u8f6e DM \u65f6\u5e8f\u793a\u4f8b"),
        ("sec-15", "15. \u4e0e\u4f20\u7edf Agent / \u5de5\u4e1a RAG \u5bf9\u7167"),
        ("sec-16", "16. \u914d\u7f6e\u901f\u67e5"),
        ("sec-17", "17. \u5b9e\u8df5\u4e0e FAQ"),
        ("sec-18", "18. \u5b98\u65b9\u94fe\u63a5"),
    ]

    intro_map = (
        "**L0** Transcript \u2192 **L1** Context Engine \u2192 **L2** Skills \u2192 **L3** Memory \u63d2\u4ef6\u3002\n\n"
        "\u6838\u5fc3\u987a\u5e8f\uff1a\u5148\u8def\u7531\u5f97 sessionKey\uff0c\u518d assemble\uff1b\u957f\u671f\u56de\u5fc6\u9760\u5de5\u5177\uff0c\u9759\u6001\u9760 Skills \u5feb\u7167\u3002"
    )

    parts: list[str] = []
    parts.append("# OpenClaw\uff08\u5c0f\u9f99\u867e\uff09\u8bb0\u5fc6\u6a21\u5757\u6df1\u5ea6\u5f52\u7eb3\n\n")
    parts.append(
        "> **\u6587\u6863\u8bf4\u660e**\uff1a\u57fa\u4e8e\u300a\u5c0f\u9f99\u867e\u8be6\u89e3\u300b\u8bb0\u5fc6\u76f8\u5173\u7ae0\u8282"
        "\u6458\u5f55 + \u5f52\u7eb3\u89e3\u8bfb + OpenClaw \u5b98\u65b9 memory/context-engine \u8865\u5145\u3002\n"
    )
    parts.append("> **\u5168\u6587\u7ea6\u4e00\u4e07\u5b57**\u3002\n\n---\n\n")
    parts.append(_toc(toc_entries))

    parts.append(_section("sec-0", "## 0. \u9605\u8bfb\u5730\u56fe", intro_map))
    parts.append(_section("sec-1", "## 1. \u6a21\u5757\u5bf9\u7167\u8868\uff08\u00a71.1\uff09", ex_11))
    parts.append(_section("sec-2", "## 2. \u6458\u5f55 \u00a78 \u539f\u6587\uff1a\u4e0a\u4e0b\u6587\u3001\u8bb0\u5fc6\u4e0e Skills", ex_8))
    parts.append(_section("sec-3", "## 3. \u6458\u5f55 \u00a75.3 Agent \u7ba1\u9053\uff08\u8bb0\u5fc6\u76f8\u5173\u6b65\u9aa4\uff09", ex_53))
    parts.append(_section("sec-4", "## 4. \u6458\u5f55 \u00a75.4 \u5e76\u53d1\u4e0e transcript \u5199\u9501", ex_54))
    parts.append(_section("sec-5", "## 5. \u6458\u5f55 \u00a75.6 Agent \u5faa\u73af\u515c\u5e95\uff08\u538b\u7f29/\u5199\u9501\uff09", ex_56))
    parts.append(_section("sec-6", "## 6. \u6458\u5f55 \u00a77.3 \u8def\u7531\u4e0e sessionKey", ex_73))
    parts.append(_section("sec-7", "## 7. \u6458\u5f55 \u00a77.4 Turn \u7ba1\u7ebf\uff08assemble \u524d\u540e\u987a\u5e8f\uff09", ex_74))
    parts.append(_section("sec-8", "## 8. \u6458\u5f55 \u00a77.7 \u8def\u7531+Turn \u515c\u5e95", ex_77))
    parts.append(_section("sec-9", "## 9. \u6458\u5f55 \u00a711.2 \u4e0e transcript \u5b57\u8282\u4fdd\u7559", ex_112))
    parts.append(_section("sec-10", "## 10. \u6458\u5f55 \u00a713 \u5c0f\u7ed3\uff08Gateway/\u8def\u7531/Context\uff09", ex_13))

    for key in ("sec-11", "sec-12", "sec-13", "sec-14", "sec-15", "sec-16", "sec-17", "sec-18"):
        block = SYNTHESIS_BLOCKS[key]
        heading, body = block.split("\n\n", 1)
        parts.append(_section(key, heading, body))

    parts.append(
        "\n*\u6587\u6863\u5b8c\u3002\u5168\u6587\u7ea6\u4e00\u4e07\u5b57\uff0c"
        "\u542b\u5c0f\u9f99\u867e\u539f\u6587\u6458\u5f55\u4e0e\u5b98\u65b9\u6587\u6863\u8865\u5145\u3002*\n"
    )

    body = "".join(parts)
    OUT.write_text(body, encoding="utf-8")
    print("OK", OUT, "len=", len(body))


if __name__ == "__main__":
    main()
