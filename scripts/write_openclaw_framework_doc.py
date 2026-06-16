# -*- coding: utf-8 -*-
"""Generate OpenClaw framework diagram summary on Desktop."""
from __future__ import annotations

import re
from pathlib import Path

SRC = Path(r"c:\Users\Redmi\xwechat_files\wxid_2ulh3r8eqjag22_7176\msg\file\2026-06") / "\u5c0f\u9f99\u867e\u8be6\u89e3.md"
OUT = Path(r"C:\Users\Redmi\Desktop") / "OpenClaw\u6846\u67b6\u56fe\u5f52\u7eb3\u603b\u7ed3.md"


def _extract(text: str, start: str, end: str) -> str:
    pat = re.escape(start) + r".*?(?=" + re.escape(end) + r")"
    m = re.search(pat, text, re.S)
    return m.group(0).strip() if m else ""


def _mermaid(text: str, heading: str) -> str:
    pat = re.escape(heading) + r".*?```mermaid\n(.*?)```"
    m = re.search(pat, text, re.S)
    return m.group(1).strip() if m else ""


def _table_11(text: str) -> str:
    block = _extract(text, "### 1.1 \u5404\u6a21\u5757", "## \u6574\u4f53\u6d41\u7a0b\u56fe")
    return block.strip().removesuffix("---").strip() if block else ""


TOC = """## \u76ee\u5f55

- [0. \u9605\u8bfb\u6307\u5357](#sec-0)
- [1. \u6846\u67b6\u5168\u666f\u56fe\u89e3\u8bfb](#sec-1)
- [2. \u56fe\u2460 \u7cfb\u7edf\u5206\u5c42\u4e0e\u5916\u90e8\u89d2\u8272](#sec-2)
- [3. \u56fe\u2461 Gateway \u542f\u52a8\u987a\u5e8f](#sec-3)
- [4. \u56fe\u2462 WebSocket \u63e1\u624b\u4e0e\u4e1a\u52a1\u8bf7\u6c42](#sec-4)
- [5. \u56fe\u2463 \u5165\u7ad9\u6d88\u606f\u5168\u94fe\u8def](#sec-5)
- [6. \u56fe\u2464 Agent \u5355\u6b21\u8fd0\u884c](#sec-6)
- [7. \u56fe\u2465 \u63d2\u4ef6\u751f\u547d\u5468\u671f](#sec-7)
- [8. \u516d\u56fe\u5173\u8054\u4e0e\u6570\u636e\u6d41\u603b\u89c8](#sec-8)
- [9. \u6a21\u5757\u901f\u67e5\u8868\uff08\u00a71.1\uff09](#sec-9)
- [10. \u6392\u969c\u901f\u67e5\uff08\u6309\u56fe\u5b9a\u4f4d\uff09](#sec-10)
- [11. \u5b98\u65b9\u94fe\u63a5](#sec-11)

---

"""

INTRO = """<a id="sec-0"></a>

## 0. \u9605\u8bfb\u6307\u5357

\u672c\u6587\u6863\u4ee5\u300a\u5c0f\u9f99\u867e\u8be6\u89e3\u300b\u4e2d\u7684 **6 \u5f20 Mermaid \u6846\u67b6\u56fe** \u4e3a\u4e3b\u7ebf\uff0c\u5bf9 OpenClaw\uff08\u5c0f\u9f99\u867e\uff09\u67b6\u6784\u505a\u56fe\u89e3\u8bfb\u5f0f\u5f52\u7eb3\u3002

**\u600e\u4e48\u8bfb**\uff1a

1. \u5148\u770b **\u56fe\u2460 \u7cfb\u7edf\u5206\u5c42**\uff0c\u5efa\u7acb\u300c\u8c01\u5728\u54ea\u4e00\u5c42\u300d\u7684\u7a7a\u95f4\u611f\u3002
2. \u518d\u770b **\u56fe\u2461 \u542f\u52a8\u987a\u5e8f**\uff0c\u7406\u89e3 Gateway \u4e3a\u4f55\u5206\u9636\u6bb5\u5c31\u7eea\u3002
3. **\u56fe\u2462** \u8bb2\u63a7\u5236\u9762\u5ba2\u6237\u7aef\u5982\u4f55\u300c\u62d4\u53f7\u300d\u8fde\u4e0a Gateway\u3002
4. **\u56fe\u2463** \u662f\u6838\u5fc3\u4e1a\u52a1\u94fe\uff1a\u4ece IM \u6d88\u606f\u5230\u52a9\u624b\u56de\u590d\u3002
5. **\u56fe\u2464** \u653e\u5927 Agent \u5185\u90e8\u5faa\u73af\u3002
6. **\u56fe\u2465** \u8bf4\u660e\u6269\u5c55\u80fd\u529b\u5982\u4f55\u63d2\u5165\u3002

\u56fe\u7247\u53ef\u5728 VS Code / Cursor\u3001GitHub \u6216 [Mermaid Live Editor](https://mermaid.live) \u4e2d\u6e32\u67d3\u3002

---

"""

SEC1 = """<a id="sec-1"></a>

## 1. \u6846\u67b6\u5168\u666f\u56fe\u89e3\u8bfb

OpenClaw \u7684\u6846\u67b6\u56fe\u4ece\u4e09\u4e2a\u7ef4\u5ea6\u63cf\u8ff0\u540c\u4e00\u5957\u7cfb\u7edf\uff1a

| \u7ef4\u5ea6 | \u5bf9\u5e94\u56fe | \u56de\u7b54\u7684\u95ee\u9898 |
|------|--------|--------------|
| **\u7a7a\u95f4\u5206\u5c42** | \u56fe\u2460 | \u8c01\u5728\u54ea\u4e00\u5c42\uff1f\u8c01\u8fde\u8c01\uff1f |
| **\u65f6\u95f4\u987a\u5e8f** | \u56fe\u2461\u2462 | \u542f\u52a8\u548c\u8fde\u63a5\u6309\u4ec0\u4e48\u987a\u5e8f\u53d1\u751f\uff1f |
| **\u4e1a\u52a1\u6d41\u7a0b** | \u56fe\u2463\u2464 | \u4e00\u6761\u7528\u6237\u6d88\u606f\u5982\u4f55\u53d8\u6210\u56de\u590d\uff1f |
| **\u6269\u5c55\u673a\u5236** | \u56fe\u2465 | \u65b0\u6e20\u9053/\u6a21\u578b\u600e\u4e48\u63a5\u8fdb\u6765\uff1f |

**\u6838\u5fc3\u4e00\u53e5\u8bdd**\uff1aGateway \u662f\u672c\u5730\u63a7\u5236\u5e73\u9762\uff1b\u5916\u90e8 IM \u4e0e LLM \u901a\u8fc7\u63d2\u4ef6\u5bf9\u63a5\uff1b\u7528\u6237\u6d88\u606f\u7ecf Turn \u7ba1\u7ebf\u5206\u6d41\u540e\uff0c\u7531 Agent \u6309 sessionKey \u4e32\u884c\u6267\u884c\u5e76\u56de\u590d\u3002

---

"""

SYNTH = {
    "sec-2": (
        "## 2. \u56fe\u2460 \u7cfb\u7edf\u5206\u5c42\u4e0e\u5916\u90e8\u89d2\u8272\n\n"
        "### 2.1 \u539f\u56fe\n\n```mermaid\n{diagram}\n```\n\n"
        "### 2.2 \u5206\u5c42\u89e3\u8bfb\n\n"
        "| \u5c42\u7ea7 | \u7ec4\u4ef6 | \u804c\u8d23\u6458\u8981 |\n|------|------|----------|\n"
        "| **\u63a7\u5236\u9762\u5ba2\u6237\u7aef** | CLI / WebUI / macOS App | operator \u89d2\u8272\uff1b\u53d1 health\u3001agent\u3001status \u7b49 RPC\uff1b\u4e0d\u76f4\u63a5\u8fde IM |\n"
        "| **\u8bbe\u5907\u8282\u70b9** | iOS / Android / headless | node \u89d2\u8272\uff1b\u8bed\u97f3\u3001\u76f8\u673a\u3001Canvas \u7b49\u8bbe\u5907\u80fd\u529b |\n"
        "| **Gateway \u8fdb\u7a0b** | WSS+HTTP / ChannelManager / RPC / dedupe | \u672c\u5730\u603b\u8c03\u5ea6\uff1b\u7ef4\u6301\u6e20\u9053\u957f\u8fde\u63a5\uff1b\u7edf\u4e00\u9274\u6743\u4e0e\u4e8b\u4ef6\u5e7f\u64ad |\n"
        "| **\u63d2\u4ef6\u5c42** | Channel \u63d2\u4ef6 / Provider \u63d2\u4ef6 | \u6e20\u9053\u9002\u914d\u5404\u5bb6 IM API\uff1bProvider \u9002\u914d\u5404\u5bb6\u6a21\u578b API |\n"
        "| **\u5916\u90e8\u7cfb\u7edf** | IM \u5382\u5546 / \u6a21\u578b API | Telegram\u3001WhatsApp \u7b49\uff1bOpenAI\u3001Anthropic \u7b49 |\n\n"
        "### 2.3 \u5173\u952e\u6570\u636e\u6d41\n\n"
        "- **\u4e0b\u884c\u63a7\u5236**\uff1aclients/nodes \u2192 WSS \u2192 RPC\uff08\u4e0b\u53d1 agent/send \u7b49\uff09\u3002\n"
        "- **\u6e20\u9053\u94fe\u8def**\uff1aCHM \u2192 Channel \u63d2\u4ef6 \u2192 IM \u5382\u5546\uff08\u6536\u53d1\u6d88\u606f\uff09\u3002\n"
        "- **\u6a21\u578b\u94fe\u8def**\uff1aRPC \u2192 Provider \u63d2\u4ef6 \u2192 LLM API\uff08\u63a8\u7406\u8bf7\u6c42\uff09\u3002\n\n"
        "### 2.4 \u8bb0\u4f4f\u7684\u6982\u5ff5\n\n"
        "- Gateway **\u4e0d\u662f** \u5927\u6a21\u578b\uff0c\u662f\u63a7\u5236\u5e73\u9762\u3002\n"
        "- \u7528\u6237\u611f\u77e5\u7684\u300c\u52a9\u624b\u300d\u7531 Gateway + Agent + \u63d2\u4ef6\u534f\u540c\u5b8c\u6210\u3002\n"
        "- \u5355\u4e3b\u673a\u901a\u5e38 **\u4e00\u4e2a Gateway \u8fdb\u7a0b**\uff0c\u5185\u90e8\u6302\u591a\u6e20\u9053\u3001\u591a Agent\u3002"
    ),
    "sec-3": (
        "## 3. \u56fe\u2461 Gateway \u542f\u52a8\u987a\u5e8f\n\n"
        "### 3.1 \u539f\u56fe\n\n```mermaid\n{diagram}\n```\n\n"
        "### 3.2 \u9636\u6bb5\u89e3\u8bfb\n\n"
        "| \u9636\u6bb5 | \u5185\u5bb9 | \u82e5\u8df3\u8fc7\u7684\u540e\u679c |\n|------|------|-------------|\n"
        "| A | \u914d\u7f6e\u5feb\u7167 + auth/secrets | \u53ef\u80fd\u5728\u9519\u8bef\u7b56\u7565\u4e0b listen \u6216\u7528\u534a\u4efd\u914d\u7f6e\u5efa\u8fde |\n"
        "| B | \u63d2\u4ef6 bootstrap \u5143\u6570\u636e | \u51b7\u542f\u52a8\u6162\u3001\u5185\u5b58\u5cf0\u503c\u9ad8\uff1b\u65e0\u6cd5\u77e5\u9053\u6709\u54ea\u4e9b\u6e20\u9053\u53ef\u7528 |\n"
        "| C | ChannelManager | \u6e20\u9053\u542f\u505c\u65e0\u7edf\u4e00\u5165\u53e3\uff0c\u6613\u7ade\u6001\u4e0e\u6cc4\u6f0f |\n"
        "| D | HTTP/WSS/TLS/dedupe/clients | \u5916\u90e8\u65e0\u6cd5\u8fde\u63a5\u6216\u91cd\u590d\u8bf7\u6c42\u672a\u53bb\u91cd |\n"
        "| E | Node \u4f1a\u8bdd\u6865 live state | \u8bbe\u5907\u8282\u70b9\u72b6\u6001\u4e0d\u540c\u6b65 |\n"
        "| F | listen + post-attach \u542f\u6e20\u9053 | \u4e8b\u4ef6\u5faa\u73af\u672a\u8f6c\u8d77\u5c31\u542f\u52a8\u957f\u8fde\u63a5\uff0c\u6613\u9996\u5305\u5931\u8d25 |\n\n"
        "### 3.3 \u8bbe\u8ba1\u610f\u56fe\n\n"
        "\u542f\u52a8\u987a\u5e8f\u662f **\u56e0\u679c\u94fe**\uff0c\u975e\u968f\u673a\u5217\u8868\uff1a\u5148\u6709\u53ef\u4fe1\u914d\u7f6e\u89c6\u56fe\uff0c\u518d\u6302\u8f7d\u63d2\u4ef6\u5143\u6570\u636e\uff0c\u518d\u5f00\u653e\u7f51\u7edc\u9762\u3002"
        "\u542f\u52a8\u671f\u672a\u5c31\u7eea\u7684 RPC \u8fd4\u56de **UNAVAILABLE + retryable**\uff0c\u907f\u514d\u5ba2\u6237\u7aef\u8bef\u5224\u6545\u969c\u3002"
    ),
    "sec-4": (
        "## 4. \u56fe\u2462 WebSocket \u63e1\u624b\u4e0e\u4e1a\u52a1\u8bf7\u6c42\n\n"
        "### 4.1 \u539f\u56fe\n\n```mermaid\n{diagram}\n```\n\n"
        "### 4.2 \u4ea4\u4e92\u6b65\u9aa4\n\n"
        "1. **connect**\uff1a\u5ba2\u6237\u7aef\u9996\u5e27\u5fc5\u987b\u662f connect\uff0c\u643a\u5e26\u9274\u6743/\u914d\u5bf9\u4fe1\u606f\u3002\n"
        "2. **hello-ok**\uff1aGateway \u786e\u8ba4\u89d2\u8272\uff08operator \u6216 node\uff09\u4e0e\u534f\u8bae\u7248\u672c\u3002\n"
        "3. **req/res**\uff1a\u4e1a\u52a1\u8bf7\u6c42\u5e26 id + method + params\uff1b\u6709\u526f\u4f5c\u7528\u65b9\u6cd5\u9700 idempotency key\u3002\n"
        "4. **authorize \u2192 handle \u2192 scope**\uff1a\u9274\u6743\u3001\u542f\u52a8\u671f\u53ef\u7528\u6027\u68c0\u67e5\u3001\u5199\u9650\u6d41\u540e\u8fdb\u5165\u5177\u4f53 handler\u3002\n"
        "5. **event**\uff1aAgent \u8fd0\u884c\u8fc7\u7a0b\u4e2d\u53ef\u6301\u7eed\u63a8\u9001 lifecycle/assistant/tool \u4e8b\u4ef6\u3002\n\n"
        "### 4.3 \u6846\u67b6\u542b\u4e49\n\n"
        "- \u6240\u6709\u63a7\u5236\u9762\u64cd\u4f5c\uff08CLI\u3001WebUI\u3001App\uff09\u5171\u7528\u540c\u4e00\u5957 WS \u534f\u8bae\u3002\n"
        "- TypeBox schema \u751f\u6210 JSON Schema\uff0c\u4fdd\u8bc1\u5ba2\u6237\u7aef\u4e0e\u670d\u52a1\u7aef\u5951\u7ea6\u4e00\u81f4\u3002\n"
        "- `agent` RPC \u662f\u5f02\u6b65\u7684\uff1a\u5148\u8fd4\u56de runId\uff0c\u7ed3\u679c\u901a\u8fc7\u4e8b\u4ef6\u6d41 + `agent.wait` \u83b7\u53d6\u3002"
    ),
    "sec-5": (
        "## 5. \u56fe\u2463 \u5165\u7ad9\u6d88\u606f\u5168\u94fe\u8def\n\n"
        "### 5.1 \u539f\u56fe\n\n```mermaid\n{diagram}\n```\n\n"
        "### 5.2 \u6f0f\u6597\u5404\u9636\u6bb5\n\n"
        "| \u9636\u6bb5 | \u804c\u8d23 | \u53ef\u80fd\u7ed3\u5c40 |\n|------|------|----------|\n"
        "| **ingest** | \u89e3\u6790\u539f\u59cb\u4e8b\u4ef6\u4e3a\u5185\u90e8\u683c\u5f0f | \u7a7a/\u975e\u6cd5 \u2192 admission drop |\n"
        "| **classify** | \u5224\u65ad\u662f\u5426\u542f\u52a8\u4e00\u8f6e\u5bf9\u8bdd | \u4e0d\u542f\u4e00\u8f6e \u2192 handled |\n"
        "| **preflight** | \u914d\u5bf9\u3001\u6743\u9650\u3001\u5b89\u5168\u68c0\u67e5 | \u62d2\u6536 \u2192 drop handled |\n"
        "| **resolveTurn** | \u62fc\u63a5\u672c\u8f6e\u4e0a\u4e0b\u6587 | \u2014 |\n"
        "| **resolveAgentRoute** | \u5339\u914d bindings \u2192 agentId + sessionKey | \u2014 |\n"
        "| **\u4f1a\u8bdd\u961f\u5217+\u5199\u9501** | \u540c sessionKey \u4e32\u884c | busy \u6216\u7b49\u5f85 |\n"
        "| **assemble** | Context Engine \u7ec4\u88c5\u672c\u8f6e\u6a21\u578b\u8f93\u5165 | \u2014 |\n"
        "| **pi-agent-core** | \u6a21\u578b + \u5de5\u5177\u5faa\u73af | \u2014 |\n"
        "| **reply pipeline** | durable deliver \u2192 \u6e20\u9053\u51fa\u7ad9 | \u2014 |\n\n"
        "### 5.3 \u6846\u67b6\u8981\u70b9\n\n"
        "- **Turn \u662f\u6536\u4ef6\u53e3\u7684\u6807\u51c6\u5316**\uff1a\u5404\u5bb6 IM \u5916\u5305\u5728 Channel \u63d2\u4ef6\u5185\u6495\u6389\uff0c\u5185\u90e8\u8d70\u540c\u4e00\u5957\u6f0f\u6597\u3002\n"
        "- **\u5148\u8def\u7531\u540e assemble**\uff1a\u786e\u5b9a sessionKey \u540e\u518d\u51b3\u5b9a\u672c\u8f6e\u7ed9\u6a21\u578b\u770b\u4ec0\u4e48\u3002\n"
        "- \u56fe\u4e2d\u6bcf\u4e2a\u5206\u652f\u90fd\u662f\u6709\u610f\u8bbe\u8ba1\u7684\u201c\u6536\u53e3\u201d\uff0c\u907f\u514d\u65e0\u6548\u6d88\u606f\u8fdb\u5165 Agent\u3002"
    ),
    "sec-6": (
        "## 6. \u56fe\u2464 Agent \u5355\u6b21\u8fd0\u884c\n\n"
        "### 6.1 \u539f\u56fe\n\n```mermaid\n{diagram}\n```\n\n"
        "### 6.2 \u4e24\u4e2a\u5b50\u56fe\u89e3\u8bfb\n\n"
        "**\u5de6\u4fa7 accept\uff08\u5f02\u6b65\u53d7\u7406\uff09**\n"
        "- `agent` RPC \u6536\u5230\u8bf7\u6c42\u540e **\u7acb\u5373\u8fd4\u56de runId**\uff0c\u4e0d\u963b\u585e\u5ba2\u6237\u7aef\u3002\n\n"
        "**\u53f3\u4fa7 run\uff08\u540c sessionKey \u4e32\u884c\uff09**\n"
        "- `runEmbeddedPiAgent` \u6309 sessionKey \u6392\u961f\uff0c\u540c\u4e00\u4f1a\u8bdd\u4e0d\u5e76\u884c\u6539 transcript\u3002\n"
        "- skills \u5feb\u7167 \u2192 \u6a21\u578b \u2194 \u5de5\u5177 \u2192 \u6d41\u5f0f\u8f93\u51fa \u2192 \u6301\u4e45\u5316\u3002\n\n"
        "**agent.wait**\uff1a\u865a\u7ebf\u8868\u793a\u5ba2\u6237\u7aef\u53ef\u7b49\u5f85 lifecycle \u7ed3\u675f\u540e\u518d\u6536\u53e3\u3002\n\n"
        "### 6.3 \u6846\u67b6\u8981\u70b9\n\n"
        "- Agent \u5faa\u73af\u57fa\u4e8e **pi-agent-core**\uff0c\u5de5\u5177\u7ed3\u679c\u56de\u704c\u6a21\u578b\u76f4\u5230\u751f\u6210\u6700\u7ec8\u56de\u590d\u3002\n"
        "- \u6587\u4ef6\u5199\u9501\u4fdd\u8bc1 transcript \u6570\u636e\u5b8c\u6574\u6027\uff08\u7ea6 60s \u8d85\u65f6\uff09\u3002\n"
        "- \u6d41\u5f0f\u8f93\u51fa\u4e0e\u6301\u4e45\u5316\u89e3\u8026\uff1a\u7528\u6237\u53ef\u8fb9\u770b\u8fb9\u843d\u76d8\u3002"
    ),
    "sec-7": (
        "## 7. \u56fe\u2465 \u63d2\u4ef6\u751f\u547d\u5468\u671f\n\n"
        "### 7.1 \u539f\u56fe\n\n```mermaid\n{diagram}\n```\n\n"
        "### 7.2 \u56db\u9636\u6bb5\n\n"
        "| \u9636\u6bb5 | \u505a\u4ec0\u4e48 | \u6846\u67b6\u610f\u4e49 |\n|------|--------|----------|\n"
        "| **manifest** | `openclaw.plugin.json` \u58f0\u660e id\u3001\u80fd\u529b\u3001\u4f9d\u8d56 | \u6838\u5fc3\u4e0d\u5199\u6b7b\u63d2\u4ef6 ID |\n"
        "| **discovery** | \u626b\u63cf\u5185\u7f6e\u4e0e\u7528\u6237\u5b89\u88c5\u76ee\u5f55 | \u53ef\u6269\u5c55\u800c\u975e\u786c\u7f16 |\n"
        "| **validation + activation** | \u6821\u9a8c\u5951\u7ea6\u3001\u51b3\u5b9a\u542f\u7528\u54ea\u4e9b\u63d2\u4ef6 | \u914d\u7f6e\u9a71\u52a8\u6fc0\u6d3b |\n"
        "| **runtime load** | \u6309\u9700\u52a0\u8f7d\u63d2\u4ef6\u4ee3\u7801 | \u51b7\u542f\u52a8\u6027\u80fd\u4f18\u5316 |\n"
        "| **register** | registerChannel / registerProvider / hooks | \u6302\u5230 Gateway \u4e0e Agent \u7ba1\u7ebf |\n"
        "| **USE** | Gateway \u4e0e Agent \u6d88\u8d39\u80fd\u529b | \u4e1a\u52a1\u94fe\u8def\u5f00\u59cb\u4f7f\u7528\u63d2\u4ef6 |\n\n"
        "### 7.3 \u6846\u67b6\u8981\u70b9\n\n"
        "- **extensions/** \u662f\u5b98\u65b9\u63d2\u4ef6\u5b9e\u73b0\uff1b**plugin-sdk** \u662f\u5f00\u53d1\u5951\u7ea6\u3002\n"
        "- Hooks \u53ef\u5728 before_model_resolve\u3001before_tool_call \u7b49\u8282\u70b9\u62e6\u622a\u6216\u589e\u5f3a\u3002\n"
        "- \u7f3a\u5c11\u63d2\u4ef6 **\u4e0d\u4f1a\u81ea\u52a8\u5b89\u88c5**\uff1b\u9700 `openclaw plugins install` + \u91cd\u542f Gateway\u3002"
    ),
}

SEC8 = """<a id="sec-8"></a>

## 8. \u516d\u56fe\u5173\u8054\u4e0e\u6570\u636e\u6d41\u603b\u89c8

```mermaid
flowchart TB
  subgraph boot["\u542f\u52a8\u9636\u6bb5 \u56fe\u2461"]
    B1["\u914d\u7f6e+auth"] --> B2["\u63d2\u4ef6 bootstrap"]
    B2 --> B3["ChannelManager+WSS"]
    B3 --> B4["post-attach \u542f\u6e20\u9053"]
  end
  subgraph runtime["\u8fd0\u884c\u9636\u6bb5"]
    IM["IM \u6d88\u606f"] --> TURN["Turn \u6f0f\u6597 \u56fe\u2463"]
    TURN --> AGT["Agent \u5faa\u73af \u56fe\u2464"]
    AGT --> OUT["\u6e20\u9053\u51fa\u7ad9"]
  end
  subgraph ctrl["\u63a7\u5236\u9762 \u56fe\u2462"]
    CLI["CLI/WebUI"] --> WS["connect+req"]
    WS --> RPC["agent/send RPC"]
    RPC --> AGT
  end
  boot --> runtime
  PLUG["\u63d2\u4ef6 \u56fe\u2465"] -.-> B2
  PLUG -.-> TURN
  PLUG -.-> AGT
```

### 8.1 \u56fe\u4e0e\u56fe\u4e4b\u95f4\u7684\u5173\u7cfb

| \u5173\u7cfb | \u8bf4\u660e |
|------|------|
| \u2461 \u2192 \u2463 | \u542f\u52a8\u5b8c\u6210\u540e\uff0cChannel \u63d2\u4ef6\u624d\u80fd\u6536\u5230 IM \u4e8b\u4ef6\u5e76\u8fdb\u5165 Turn |
| \u2462 \u2192 \u2464 | \u63a7\u5236\u9762\u901a\u8fc7 agent RPC \u89e6\u53d1\u540c\u6837\u7684 Agent \u5faa\u73af |
| \u2463 \u2192 \u2464 | Turn \u7ed3\u675f\u5206\u6d41\u540e\u8fdb\u5165 runEmbeddedPiAgent |
| \u2465 \u2192 \u5168\u90e8 | \u63d2\u4ef6\u5728 bootstrap \u65f6\u6ce8\u518c\uff0c\u5728 Turn/Agent \u4e2d\u88ab\u6d88\u8d39 |
| \u2460 \u2192 \u5168\u90e8 | \u5206\u5c42\u56fe\u5b9a\u4e49\u4e86\u5404\u56fe\u4e2d\u6bcf\u4e2a\u65b9\u5757\u7684\u5f52\u5c5e\u5c42\u7ea7 |

### 8.2 \u4e00\u6761\u6d88\u606f\u7684\u6846\u67b6\u7ea7\u8def\u5f84\uff08\u6587\u5b57\u7248\uff09

```
\u7528\u6237\u5728 Telegram \u53d1\u6d88\u606f
  \u2193 \u3010\u56fe\u2460\u3011Channel \u63d2\u4ef6 \u2190 IM \u5382\u5546
  \u2193 \u3010\u56fe\u2463\u3011ingest \u2192 classify \u2192 preflight \u2192 resolveTurn
  \u2193 \u3010\u56fe\u2463\u3011resolveAgentRoute \u2192 agentId + sessionKey
  \u2193 \u3010\u56fe\u2463\u3011\u4f1a\u8bdd\u961f\u5217 + \u5199\u9501
  \u2193 \u3010\u56fe\u2463\u3011contextEngine.assemble
  \u2193 \u3010\u56fe\u2464\u3011pi-agent: \u6a21\u578b \u2194 \u5de5\u5177\uff08\u3010\u56fe\u2460\u3011Provider \u2192 LLM\uff09
  \u2193 \u3010\u56fe\u2464\u3011\u6d41\u5f0f\u56de\u590d + transcript \u843d\u76d8
  \u2193 \u3010\u56fe\u2463\u3011durable deliver \u2192 \u6e20\u9053\u51fa\u7ad9
```

\u82e5\u7528 CLI \u624b\u52a8\u89e6\u53d1\uff0c\u5219\u4ece **\u3010\u56fe\u2462\u3011connect \u2192 agent RPC** \u8fdb\u5165\u540c\u6837\u7684 **\u3010\u56fe\u2464\u3011** \u5faa\u73af\u3002

---

"""

SEC10 = """<a id="sec-10"></a>

## 10. \u6392\u969c\u901f\u67e5\uff08\u6309\u56fe\u5b9a\u4f4d\uff09

| \u73b0\u8c61 | \u5148\u770b\u54ea\u5f20\u56fe | \u5e38\u89c1\u539f\u56e0 |
|------|-------------|----------|
| CLI \u8fde\u4e0d\u4e0a | \u2461 \u542f\u52a8 / \u2462 WS | Gateway \u672a\u542f\u52a8\u3001TLS/token \u9519\u3001\u672a\u5c31\u7eea |
| Telegram \u6536\u4e0d\u5230\u56de\u590d | \u2463 \u5165\u7ad9 | \u6e20\u9053\u672a\u542f\u52a8\u3001preflight \u62d2\u6536\u3001\u8def\u7531\u672a\u5339\u914d |
| \u540c\u4e00\u4f1a\u8bdd\u5361\u4f4f | \u2464 Agent | \u5199\u9501\u7ade\u4e89\u3001\u524d\u4e00\u8f6e\u672a\u7ed3\u675f |
| \u6a21\u578b\u8c03\u7528\u5931\u8d25 | \u2460 Provider \u5c42 | Provider \u63d2\u4ef6\u914d\u7f6e\u3001API key |
| \u65b0\u6e20\u9053\u4e0d\u51fa\u73b0 | \u2465 \u63d2\u4ef6 | \u672a install\u3001\u672a\u5728\u914d\u7f6e\u4e2d\u6fc0\u6d3b\u3001\u672a\u91cd\u542f |
| \u957f\u4f1a\u8bdd\u622a\u65ad\u5f02\u5e38 | \u2463 assemble | Context Engine \u56de\u9000 legacy\u3001\u7a97\u53e3\u7206\u6ee1 |

---

"""

SEC11 = """<a id="sec-11"></a>

## 11. \u5b98\u65b9\u94fe\u63a5

- \u6e90\u6587\u6863\uff1a\u300a\u5c0f\u9f99\u867e\u8be6\u89e3\u300b\u00a7\u6574\u4f53\u6d41\u7a0b\u56fe
- https://docs.openclaw.ai/concepts/architecture
- https://docs.openclaw.ai/concepts/agent-loop
- https://docs.openclaw.ai/gateway/protocol
- https://docs.openclaw.ai/plugins/architecture
- https://github.com/openclaw/openclaw

---

*\u6587\u6863\u5b8c\u3002\u57fa\u4e8e\u5c0f\u9f99\u867e\u6846\u67b6\u56fe\u7684\u56fe\u89e3\u8bfb\u5f52\u7eb3\u3002*

"""


def main() -> None:
    text = SRC.read_text(encoding="utf-8")

    diagrams = {
        "sec-2": _mermaid(text, "### \u7cfb\u7edf\u5206\u5c42\u4e0e\u5916\u90e8\u89d2\u8272"),
        "sec-3": _mermaid(text, "### Gateway \u542f\u52a8\u987a\u5e8f\uff08\u7b80\u56fe\uff09"),
        "sec-4": _mermaid(text, "### \u63a7\u5236\u9762\uff1aWebSocket \u63e1\u624b\u4e0e\u4e1a\u52a1\u8bf7\u6c42"),
        "sec-5": _mermaid(text, "### \u5165\u7ad9\u6d88\u606f\uff1aProvider \u2192 Turn \u2192 \u8def\u7531 \u2192 Agent \u2192 \u51fa\u7ad9"),
        "sec-6": _mermaid(text, "### Agent \u5355\u6b21\u8fd0\u884c\uff08\u4e0e agent-loop \u6587\u6863\u4e00\u81f4\uff09"),
        "sec-7": _mermaid(text, "### \u63d2\u4ef6\u751f\u547d\u5468\u671f\uff08\u63a7\u5236\u9762 \u2192 \u8fd0\u884c\u9762\uff09"),
    }

    parts: list[str] = []
    parts.append("# OpenClaw\uff08\u5c0f\u9f99\u867e\uff09\u6846\u67b6\u56fe\u5f52\u7eb3\u603b\u7ed3\n\n")
    parts.append(
        "> \u57fa\u4e8e\u300aOpenClaw \u67b6\u6784\u4e0e\u5b9e\u73b0\u539f\u7406\uff08\u6df1\u5ea6\u5206\u6790\u300b"
        "\u4e2d\u7684 **6 \u5f20 Mermaid \u6846\u67b6\u56fe** \u6574\u7406\uff0c\u9644\u56fe\u89e3\u8bfb\u4e0e\u5173\u8054\u603b\u89c8\u3002\n\n"
    )
    parts.append("---\n\n")
    parts.append(TOC)
    parts.append(INTRO)
    parts.append(SEC1)

    anchor_map = {
        "sec-2": "sec-2",
        "sec-3": "sec-3",
        "sec-4": "sec-4",
        "sec-5": "sec-5",
        "sec-6": "sec-6",
        "sec-7": "sec-7",
    }
    for key in ("sec-2", "sec-3", "sec-4", "sec-5", "sec-6", "sec-7"):
        anchor = anchor_map[key]
        tmpl = SYNTH[key]
        diagram = diagrams.get(key, "")
        body = tmpl.format(diagram=diagram)
        heading_line = body.split("\n", 1)[0]
        rest = body.split("\n", 1)[1]
        parts.append(f'<a id="{anchor}"></a>\n\n{heading_line}\n{rest}\n\n---\n\n')

    parts.append(SEC8)

    table = _table_11(text)
    parts.append('<a id="sec-9"></a>\n\n## 9. \u6a21\u5757\u901f\u67e5\u8868\uff08\u00a71.1\uff09\n\n')
    parts.append(table)
    parts.append("\n\n---\n\n")

    parts.append(SEC10)
    parts.append(SEC11)

    body = "".join(parts)
    OUT.write_text(body, encoding="utf-8")
    print("OK", OUT, "len=", len(body))


if __name__ == "__main__":
    main()
