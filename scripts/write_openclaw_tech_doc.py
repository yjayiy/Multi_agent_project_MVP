# -*- coding: utf-8 -*-
"""Generate OpenClaw tech summary (~10k chars) on Desktop."""
from __future__ import annotations

import re
from pathlib import Path

SRC = Path(r"c:\Users\Redmi\xwechat_files\wxid_2ulh3r8eqjag22_7176\msg\file\2026-06") / "\u5c0f\u9f99\u867e\u8be6\u89e3.md"
OUT = Path(r"C:\Users\Redmi\Desktop") / "OpenClaw\u6280\u672f\u5f52\u7eb3\u603b\u7ed3.md"
TARGET = 10000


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


# Synthesis sections (ordered)
SYNTH = {
    "sec-2": (
        "## 2. \u9879\u76ee\u5b9a\u4f4d\uff08\u5f52\u7eb3\uff09\n\n"
        "**OpenClaw\uff08\u5c0f\u9f99\u867e\uff09** \u662f **local-first** \u4e2a\u4eba AI \u52a9\u624b\u8fd0\u884c\u65f6\u3002\n\n"
        "- \u7528\u6237\u611f\u77e5\u7684\u662f\u300c\u52a9\u624b\u300d\uff0c\u6280\u672f\u6838\u5fc3\u662f **Gateway \u5e38\u9a7b\u8fdb\u7a0b**\uff08\u63a7\u5236\u5e73\u9762\uff09\u3002\n"
        "- \u901a\u8fc7 Telegram/WhatsApp/Discord \u7b49 **IM \u6e20\u9053** \u804a\u5929\uff1b\u53ef\u914d macOS/iOS/Android **\u8282\u70b9** \u6269\u5c55\u8bed\u97f3\u3001\u76f8\u673a\u3001Canvas\u3002\n"
        "- \u5355\u4e3b\u673a\u901a\u5e38 **\u4e00\u4e2a Gateway**\uff1b\u540c\u8fdb\u7a0b\u5185\u591a\u6e20\u9053\u3001\u591a **Agent \u4eba\u683c** \u9694\u79bb\u3002"
    ),
    "sec-3": (
        "## 3. \u4ed3\u5e93\u4e0e\u67b6\u6784\u7ea2\u7ebf\n\n"
        "| \u533a\u57df | \u8def\u5f84 | \u804c\u8d23 |\n|------|------|------|\n"
        "| \u6838\u5fc3 | `src/` | CLI\u3001Gateway\u3001\u8def\u7531\u3001Agent \u5faa\u73af\u3001\u63d2\u4ef6\u52a0\u8f7d\u5668 |\n"
        "| \u63d2\u4ef6 | `extensions/` | \u6e20\u9053\u3001Provider\u3001\u5de5\u5177\u7b49 **\u539f\u751f\u63d2\u4ef6** |\n"
        "| SDK | `src/plugin-sdk/` | \u63d2\u4ef6\u5f00\u53d1\u5951\u7ea6 API |\n"
        "| UI | `ui/` | Web \u63a7\u5236\u754c\u9762 |\n"
        "| \u539f\u751f\u5e94\u7528 | `apps/` | macOS/iOS/Android |\n\n"
        "**\u7ea2\u7ebf**\uff1a\n"
        "1. Core \u4e0d\u5199\u6b7b\u63d2\u4ef6 ID\uff1b\u901a\u8fc7 manifest+registry \u52a0\u8f7d\u3002\n"
        "2. \u63d2\u4ef6\u53ea\u80fd\u901a\u8fc7 plugin-sdk+manifest \u4e0e\u6838\u5fc3\u4ea4\u4e92\u3002\n"
        "3. \u5386\u53f2\u914d\u7f6e\u8d70 `doctor --fix`\uff0c\u70ed\u8def\u5f84\u4fdd\u6301 canonical \u5f62\u6001\u3002\n\n"
        "**extensions vs SDK vs Agent**\uff1a\n"
        "- extensions = \u63d2\u4ef6\u5b9e\u73b0\u4ee3\u7801\uff08\u5b98\u65b9\u968f\u5e93\u53d1\u5e03\u4e3a\u4e3b\uff09\n"
        "- SDK = \u5199\u63d2\u4ef6\u7684\u63a5\u53e3\uff08registerChannel \u7b49\uff09\n"
        "- Agent = \u4e00\u5957\u52a9\u624b\u4eba\u683c\uff08workspace+sessions+binding\uff09"
    ),
    "sec-4": (
        "## 4. Gateway \u63a7\u5236\u5e73\u9762\n\n"
        "**\u804c\u8d23**\uff1a\u957f\u9a7b\u8fdb\u7a0b\uff1b\u7ef4\u6301\u6e20\u9053\u8fde\u63a5\uff1b\u63d0\u4f9b WebSocket API\uff1b\u9a71\u52a8 Agent\uff1b\u53ef\u9009 HTTP \u9762\uff08Canvas \u7b49\uff09\u3002\n\n"
        "**WebSocket \u534f\u8bae\u8981\u70b9**\uff1a\n"
        "- \u9996\u5e27\u5fc5\u987b `connect`\uff1b\u89d2\u8272 operator / node\n"
        "- \u5e27\u7c7b\u578b\uff1areq / res / event\n"
        "- \u6709\u526f\u4f5c\u7528\u65b9\u6cd5\u8981 idempotency key + dedupe\n"
        "- TypeBox schema \u2192 JSON Schema \u2192 \u5ba2\u6237\u7aef\u4ee3\u7801\u751f\u6210\n\n"
        "**\u542f\u52a8\u987a\u5e8f**\uff1a\u914d\u7f6e\u5feb\u7167 \u2192 auth/secrets \u2192 \u63d2\u4ef6 bootstrap \u2192 ChannelManager \u2192 HTTP/WSS \u2192 post-attach \u542f\u6e20\u9053\u3002\n\n"
        "**\u8bf7\u6c42\u94fe\u8def**\uff1aconnect \u2192 authorizeGatewayMethod \u2192 handleGatewayRequest \u2192 withPluginRuntimeGatewayRequestScope \u2192 coreGatewayHandlers\u3002\n\n"
        "**\u515c\u5e95**\uff1a\u672a\u5c31\u7eea UNAVAILABLE+retryable\uff1b\u9274\u6743\u5931\u8d25\u660e\u786e\u62d2\u7edd\uff1b\u5199\u9650\u6d41\uff1bTLS \u914d\u9519 fail-fast\u3002"
    ),
    "sec-5": (
        "## 5. Agent \u6267\u884c\u8def\u5f84\n\n"
        "**Agent Loop**\uff1a\u63a5\u5165 \u2192 \u4e0a\u4e0b\u6587\u7ec4\u88c5 \u2192 \u6a21\u578b \u2192 \u5de5\u5177 \u2192 \u6d41\u5f0f \u2192 \u6301\u4e45\u5316\u3002\n\n"
        "**\u6b65\u9aa4**\uff1a\n"
        "1. `agent` RPC \u7acb\u5373\u8fd4\u56de runId\uff08\u5f02\u6b65\uff09\n"
        "2. `runEmbeddedPiAgent` \u540c sessionKey **\u4e32\u884c**\n"
        "3. skills \u5feb\u7167 + assemble + \u6a21\u578b + \u5de5\u5177\u5faa\u73af\n"
        "4. \u6d41\u5f0f\u8f93\u51fa + transcript \u843d\u76d8\n"
        "5. `agent.wait` \u7b49\u5f85\u751f\u547d\u5468\u671f\u7ed3\u675f\n\n"
        "**\u5e76\u53d1**\uff1a\u4f1a\u8bdd\u961f\u5217 + **\u6587\u4ef6\u5199\u9501**\uff08~60s \u8d85\u65f6\uff09\u3002\n\n"
        "**\u515c\u5e95**\uff1a\u8865\u53d1 lifecycle\uff1b\u538b\u7f29\u540e retry \u6e05\u7f13\u51b2\uff1b\u5de5\u5177\u5931\u8d25 fallback \u56de\u590d\uff1bNO_REPLY \u8fc7\u6ee4\u3002"
    ),
    "sec-6": (
        "## 6. \u63d2\u4ef6\u7cfb\u7edf\n\n"
        "**\u56db\u5c42\u751f\u547d\u5468\u671f**\uff1a\n"
        "1. Manifest+discovery \u2192 2. Validation+activation \u2192 3. Runtime load \u2192 4. Registry+hooks\n\n"
        "**\u80fd\u529b**\uff1aregisterProvider\u3001registerChannel\u3001registerSpeechProvider\u3001hooks \u7b49\u3002\n\n"
        "**Hooks \u793a\u4f8b**\uff1abefore_model_resolve\u3001before_prompt_build\u3001before_tool_call\u3001message_* \u3002\n\n"
        "**\u515c\u5e95**\uff1ablock:true \u4e0d\u88ab\u540e\u7eed false \u64a4\u9500\uff1bContext \u5f15\u64ce\u5931\u8d25\u56de\u9000 legacy\u3002\n\n"
        "**\u5b89\u88c5**\uff1a\u6838\u5fc3\u5305\u5185\u7f6e + \u5b98\u65b9\u5916\u90e8\u5305 `openclaw plugins install` + ClawHub/npm\u3002"
    ),
    "sec-7": (
        "## 7. \u901a\u9053\u3001\u8def\u7531\u4e0e\u5165\u7ad9\n\n"
        "**Turn \u6f0f\u6597**\uff1aingest \u2192 classify \u2192 preflight \u2192 resolveTurn \u2192 dispatch\n\n"
        "**\u8def\u7531 resolveAgentRoute**\uff1a\u6309 bindings tier\uff08peer\u2192guild\u2192account\u2192default\uff09\u2192 agentId + sessionKey\u3002\n\n"
        "**sessionKey**\uff1a\u5bf9\u8bdd\u7ebf\u6392\u961f\u5206\u6876\uff1bdmScope\u3001identityLinks \u5f52\u4e00\u540c\u4eba\u3002\n\n"
        "**\u591a Agent**\uff1a\u72ec\u7acb agentDir/sessions\uff1bbinding \u6620\u5c04\u6e20\u9053\u2192agentId\u3002\n\n"
        "**\u5b89\u5168**\uff1aDM pairing \u9ed8\u8ba4\uff1b\u964c\u751f\u4eba\u5148\u914d\u5bf9\u7801\u3002"
    ),
    "sec-8": (
        "## 8. \u4e0a\u4e0b\u6587\u3001\u8bb0\u5fc6\u4e0e Skills\n\n"
        "**Context Engine**\uff1aassemble/ingest/compact/afterTurn\uff1b\u5148\u8def\u7531\u540e assemble\uff1blegacy \u9ed8\u8ba4\u900f\u4f20\u3002\n\n"
        "**Skills**\uff1a\u9759\u6001\u5feb\u7167\u6ce8\u5165 system\uff1ballowlist\u3002\n\n"
        "**Memory**\uff1a\u63d2\u4ef6\u5316\uff1bMEMORY.md + daily notes + memory_search\uff1b\u68c0\u7d22\u5931\u8d25\u4e0d\u7f16\u9020\u3002"
    ),
    "sec-9": (
        "## 9. \u914d\u7f6e\u4e0e Doctor\n\n"
        "- `~/.openclaw/openclaw.json`\n"
        "- `~/.openclaw/agents/<agentId>/`\n"
        "- `openclaw doctor` / `doctor --fix`"
    ),
    "sec-10": (
        "## 10. \u5ba2\u6237\u7aef\u4e0e\u8282\u70b9\n\n"
        "- **operator**\uff1aCLI/WebUI/macOS \u2192 health/status/agent\n"
        "- **node**\uff1a\u58f0\u97f3/\u76f8\u673a/Canvas \u7b49\u8bbe\u5907\u80fd\u529b\n"
        "- WS \u65ad\u7ebf\u6307\u6570\u9000\u907f\u91cd\u8fde + idempotency \u91cd\u653e"
    ),
    "sec-11": (
        "## 11. \u6a2a\u5207\u5173\u6ce8\u70b9\n\n"
        "- Prepared runtime facts\uff1a\u70ed\u8def\u5f84\u4e00\u6b21\u89e3\u6790\u5f3a\u7c7b\u578b\u53e5\u67c4\n"
        "- Prompt cache\uff1a\u786e\u5b9a\u6027\u6392\u5e8f\n"
        "- \u515c\u5e95\u5171\u6027\uff1a\u53ef\u6062\u590d vs \u4e0d\u53ef\u6062\u590d\uff1b\u5e42\u7b49\uff1b\u6570\u636e\u5b8c\u6574\u6027"
    ),
    "sec-12": (
        "## 12. \u7aef\u5230\u7aef\u5168\u94fe\u8def\uff08\u4e00\u56fe\u61c2\u5c0f\u9f99\u867e\uff09\n\n"
        "```\n"
        "\u7528\u6237\u5728 Telegram \u53d1\u6d88\u606f\n"
        "  \u2193 Channel \u63d2\u4ef6\u6536\u5230\u539f\u59cb\u4e8b\u4ef6\n"
        "  \u2193 Turn: ingest \u2192 classify \u2192 preflight \u2192 resolveAgentRoute\n"
        "  \u2193 \u5f97\u5230 agentId + sessionKey\n"
        "  \u2193 \u4f1a\u8bdd\u961f\u5217 + \u5199\u9501\n"
        "  \u2193 Context Engine assemble\n"
        "  \u2193 pi-agent: \u6a21\u578b + \u5de5\u5177\uff08\u53ef memory_search\uff09\n"
        "  \u2193 \u6d41\u5f0f\u56de\u590d + transcript \u843d\u76d8\n"
        "  \u2193 durable deliver \u2192 \u53d1\u56de Telegram\n"
        "```\n\n"
        "**Gateway \u5728\u5176\u4e2d**\uff1a\u63a7\u5236\u9762\u534f\u8c03\u3001\u9274\u6743\u3001RPC\u3001ChannelManager\uff1b\u4e0d\u662f\u5927\u6a21\u578b\u672c\u8eab\u3002"
    ),
    "sec-14": (
        "## 14. \u4e0e\u4f20\u7edf\u65b9\u6848\u5bf9\u7167\n\n"
        "| \u7ef4\u5ea6 | \u4f20\u7edf | OpenClaw |\n|------|------|----------|\n"
        "| \u90e8\u7f72 | \u4e91\u5355\u670d\u52a1 | local-first Gateway |\n"
        "| \u6e20\u9053 | \u786c\u7f16 | \u63d2\u4ef6\u5316 |\n"
        "| \u6269\u5c55 | \u6539\u6838\u5fc3 | manifest+\u63d2\u4ef6 |\n"
        "| \u591a\u4eba\u683c | \u96be | agents+bindings |\n"
        "| \u4f1a\u8bdd | \u5185\u5b58 | sessionKey \u843d\u76d8+\u9501 |"
    ),
    "sec-15": (
        "## 15. FAQ\n\n"
        "**Q: Gateway \u662f\u6a21\u578b\u5417\uff1f** A: \u5426\uff0c\u662f\u63a7\u5236\u5e73\u9762\u3002\n\n"
        "**Q: \u63d2\u4ef6=Agent\uff1f** A: \u5426\uff1b\u63d2\u4ef6\u662f\u80fd\u529b\uff0cAgent \u662f\u4eba\u683c\u3002\n\n"
        "**Q: SDK \u662f\u63d2\u4ef6\u5417\uff1f** A: \u5426\uff0c\u662f\u5199\u63d2\u4ef6\u7684 API\u3002\n\n"
        "**Q: \u7f3a\u63d2\u4ef6\u4f1a\u81ea\u52a8\u66f4\u65b0 extensions \u5417\uff1f** A: \u5426\uff0c\u9700\u624b\u52a8 install \u914d\u7f6e\u3002\n\n"
        "**Q: \u7aef\u5230\u7aef\u662f\u4ec0\u4e48\uff1f** A: \u4ece\u7528\u6237\u8f93\u5165\u5230\u6700\u7ec8\u56de\u590d\u7684\u5168\u94fe\u8def\u3002"
    ),
    "sec-16": (
        "## 16. \u5b98\u65b9\u6587\u6863\n\n"
        "- https://docs.openclaw.ai\n"
        "- https://docs.openclaw.ai/concepts/architecture\n"
        "- https://docs.openclaw.ai/concepts/agent-loop\n"
        "- https://docs.openclaw.ai/gateway/protocol\n"
        "- https://docs.openclaw.ai/plugins/architecture\n"
        "- https://github.com/openclaw/openclaw"
    ),
    "sec-17": (
        "## 17. \u6280\u672f\u6808\u4e00\u89c8\n\n"
        "| \u5c42\u7ea7 | \u6280\u672f\u9009\u578b |\n|------|----------|\n"
        "| \u8bed\u8a00 | TypeScript |\n"
        "| \u534f\u8bae | WebSocket + JSON\uff1bTypeBox schema |\n"
        "| Agent \u5f15\u64ce | pi-agent-core |\n"
        "| \u63d2\u4ef6 | manifest + plugin-sdk + hooks |\n"
        "| \u914d\u7f6e | openclaw.json + doctor |\n"
        "| \u90e8\u7f72 | local-first\uff1b\u53ef\u9009 launchd/systemd |"
    ),
    "sec-18": (
        "## 18. \u6392\u969c\u4e0e\u8fd0\u7ef4\u6e05\u5355\n\n"
        "1. `openclaw doctor` \u67e5\u914d\u7f6e\u4e0e\u63d2\u4ef6\n"
        "2. Gateway \u672a\u542f\u52a8 \u2192 CLI \u8fde\u63a5\u5931\u8d25\n"
        "3. \u6e20\u9053\u672a\u5c31\u7eea \u2192 readiness \u63a2\u9488\n"
        "4. \u4f1a\u8bdd busy \u2192 \u5199\u9501\u8d85\u65f6/\u540c sessionKey \u4e32\u884c\n"
        "5. Context \u5f15\u64ce\u5f02\u5e38 \u2192 \u67e5\u662f\u5426\u56de\u9000 legacy\n"
        "6. \u63d2\u4ef6\u7f3a\u5931 \u2192 `openclaw plugins install` + restart"
    ),
    "sec-19": (
        "## 19. \u5b66\u4e60\u8def\u5f84\u5efa\u8bae\n\n"
        "1. \u00a71.1 \u6a21\u5757\u8868 \u2192 \u6574\u4f53\u6d41\u7a0b\u56fe\n"
        "2. Gateway \u534f\u8bae + Agent Loop\n"
        "3. \u8def\u7531 + Turn + \u7aef\u5230\u7aef\n"
        "4. \u63d2\u4ef6\u67b6\u6784 + \u81ea\u5199\u6e20\u9053/\u5de5\u5177\n"
        "5. Context Engine + Memory + Skills"
    ),
}


def main() -> None:
    text = SRC.read_text(encoding="utf-8")

    ex_11 = _extract(text, "### 1.1 \u5404\u6a21\u5757", "---")
    ex_44 = _extract(text, "### 4.4 \u542f\u52a8\u4e0e\u5c31\u7eea", "### 4.5")
    ex_56 = _extract(text, "### 5.6 \u515c\u5e95\u4e0e\u5bb9\u9519", "## 6.")
    ex_62 = _extract(text, "### 6.2 \u80fd\u529b", "### 6.3")
    ex_73 = _extract(text, "### 7.3 \u8def\u7531", "### 7.4")
    ex_flow = _extract(text, "### \u5165\u7ad9\u6d88\u606f", "### Agent \u5355\u6b21")
    ex_811 = _extract(text, "### 8.1.1 \u515c\u5e95\u4e0e\u5bb9\u9519", "### 8.2")
    ex_13 = _extract(text, "## 13. \u5c0f\u7ed3", "**\u53c2\u8003\u94fe\u63a5**")

    toc_entries: list[tuple[str, str]] = [
        ("sec-1", "1. \u6a21\u5757\u901f\u67e5\u8868\uff08\u00a71.1\uff09"),
        ("sec-2", "2. \u9879\u76ee\u5b9a\u4f4d\uff08\u5f52\u7eb3\uff09"),
        ("sec-3", "3. \u4ed3\u5e93\u4e0e\u67b6\u6784\u7ea2\u7ebf"),
        ("sec-4", "4. Gateway \u63a7\u5236\u5e73\u9762"),
        ("sec-4-1", "4.1 \u8865\u5145\uff1aGateway \u542f\u52a8\u9636\u6bb5\u8868\uff08\u00a74.4\uff09"),
        ("sec-5", "5. Agent \u6267\u884c\u8def\u5f84"),
        ("sec-5-1", "5.1 \u8865\u5145\uff1aAgent \u515c\u5e95\u8868\uff08\u00a75.6\uff09"),
        ("sec-6", "6. \u63d2\u4ef6\u7cfb\u7edf"),
        ("sec-6-1", "6.1 \u8865\u5145\uff1a\u63d2\u4ef6\u80fd\u529b\u77e9\u9635\uff08\u00a76.2\uff09"),
        ("sec-7", "7. \u901a\u9053\u3001\u8def\u7531\u4e0e\u5165\u7ad9"),
        ("sec-7-1", "7.1 \u8865\u5145\uff1a\u8def\u7531 tier \u4e0e sessionKey\uff08\u00a77.3\uff09"),
        ("sec-7-2", "7.2 \u5165\u7ad9\u94fe\u8def\u6458\u8981\uff08\u539f\u6587\u6d41\u7a0b\uff09"),
        ("sec-8", "8. \u4e0a\u4e0b\u6587\u3001\u8bb0\u5fc6\u4e0e Skills"),
        ("sec-8-1", "8.1 \u8865\u5145\uff1aContext Engine \u515c\u5e95\uff08\u00a78.1.1\uff09"),
        ("sec-9", "9. \u914d\u7f6e\u4e0e Doctor"),
        ("sec-10", "10. \u5ba2\u6237\u7aef\u4e0e\u8282\u70b9"),
        ("sec-11", "11. \u6a2a\u5207\u5173\u6ce8\u70b9"),
        ("sec-12", "12. \u7aef\u5230\u7aef\u5168\u94fe\u8def"),
        ("sec-13", "13. \u539f\u6587\u5c0f\u7ed3"),
        ("sec-14", "14. \u4e0e\u4f20\u7edf\u65b9\u6848\u5bf9\u7167"),
        ("sec-15", "15. FAQ"),
        ("sec-16", "16. \u5b98\u65b9\u6587\u6863"),
        ("sec-17", "17. \u6280\u672f\u6808\u4e00\u89c8"),
        ("sec-18", "18. \u6392\u969c\u4e0e\u8fd0\u7ef4\u6e05\u5355"),
        ("sec-19", "19. \u5b66\u4e60\u8def\u5f84\u5efa\u8bae"),
    ]

    parts: list[str] = []
    parts.append("# OpenClaw\uff08\u5c0f\u9f99\u867e\uff09\u6280\u672f\u5f52\u7eb3\u603b\u7ed3\n\n")
    parts.append(
        "> \u57fa\u4e8e\u300aOpenClaw \u67b6\u6784\u4e0e\u5b9e\u73b0\u539f\u7406\uff08\u6df1\u5ea6\u5206\u6790\u300b"
        "\uff08\u5c0f\u9f99\u867e\u8be6\u89e3.md\uff09\u5168\u6587\u5f52\u7eb3\u3002\n"
    )
    parts.append("> **\u5168\u6587\u7ea6\u4e00\u4e07\u5b57**\u3002\n\n---\n\n")
    parts.append(_toc(toc_entries))

    parts.append(_section("sec-1", "## 1. \u6a21\u5757\u901f\u67e5\u8868\uff08\u00a71.1\uff09", ex_11))
    for key in ("sec-2", "sec-3", "sec-4"):
        parts.append(_section(key, SYNTH[key].split("\n\n", 1)[0], SYNTH[key].split("\n\n", 1)[1]))
    parts.append(_section("sec-4-1", "## 4.1 \u8865\u5145\uff1aGateway \u542f\u52a8\u9636\u6bb5\u8868\uff08\u00a74.4\uff09", ex_44))
    parts.append(_section("sec-5", SYNTH["sec-5"].split("\n\n", 1)[0], SYNTH["sec-5"].split("\n\n", 1)[1]))
    parts.append(_section("sec-5-1", "## 5.1 \u8865\u5145\uff1aAgent \u515c\u5e95\u8868\uff08\u00a75.6\uff09", ex_56))
    parts.append(_section("sec-6", SYNTH["sec-6"].split("\n\n", 1)[0], SYNTH["sec-6"].split("\n\n", 1)[1]))
    parts.append(_section("sec-6-1", "## 6.1 \u8865\u5145\uff1a\u63d2\u4ef6\u80fd\u529b\u77e9\u9635\uff08\u00a76.2\uff09", ex_62))
    parts.append(_section("sec-7", SYNTH["sec-7"].split("\n\n", 1)[0], SYNTH["sec-7"].split("\n\n", 1)[1]))
    parts.append(_section("sec-7-1", "## 7.1 \u8865\u5145\uff1a\u8def\u7531 tier \u4e0e sessionKey\uff08\u00a77.3\uff09", ex_73))
    parts.append(_section("sec-7-2", "## 7.2 \u5165\u7ad9\u94fe\u8def\u6458\u8981\uff08\u539f\u6587\u6d41\u7a0b\uff09", ex_flow))
    parts.append(_section("sec-8", SYNTH["sec-8"].split("\n\n", 1)[0], SYNTH["sec-8"].split("\n\n", 1)[1]))
    parts.append(_section("sec-8-1", "## 8.1 \u8865\u5145\uff1aContext Engine \u515c\u5e95\uff08\u00a78.1.1\uff09", ex_811))
    for key in ("sec-9", "sec-10", "sec-11", "sec-12"):
        parts.append(_section(key, SYNTH[key].split("\n\n", 1)[0], SYNTH[key].split("\n\n", 1)[1]))
    parts.append(_section("sec-13", "## 13. \u539f\u6587\u5c0f\u7ed3", ex_13))
    for key in ("sec-14", "sec-15", "sec-16", "sec-17", "sec-18", "sec-19"):
        parts.append(_section(key, SYNTH[key].split("\n\n", 1)[0], SYNTH[key].split("\n\n", 1)[1]))

    parts.append("\n*\u6587\u6863\u5b8c\u3002*\n")

    body = "".join(parts)
    while len(body) < TARGET:
        extra = _extract(text, "### 4.4 \u542f\u52a8", "### 4.5")
        if extra and extra not in body:
            parts.insert(-1, _section("sec-extra", "## \u9644\u5f55\uff1aGateway \u542f\u52a8\u9636\u6bb5\u8868\u8be6\u89e3", extra))
            body = "".join(parts)
        else:
            break

    OUT.write_text(body, encoding="utf-8")
    print("OK", OUT, "len=", len(body))


if __name__ == "__main__":
    main()
