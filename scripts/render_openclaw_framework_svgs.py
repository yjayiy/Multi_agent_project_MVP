# -*- coding: utf-8 -*-
"""Render OpenClaw framework diagrams as SVG (+ optional PNG) on Desktop."""
from __future__ import annotations

import html
import re
from pathlib import Path

OUT_DIR = Path(r"C:\Users\Redmi\Desktop") / "OpenClaw\u6846\u67b6\u56fe"
MD_PATH = Path(r"C:\Users\Redmi\Desktop") / "OpenClaw\u6846\u67b6\u56fe\u5f52\u7eb3\u603b\u7ed3.md"

W, H_PAD = 1200, 40
FONT = "Microsoft YaHei, PingFang SC, Noto Sans SC, sans-serif"


def _esc(t: str) -> str:
    return html.escape(t, quote=True)


def _svg_open(w: int, h: int, title: str) -> list[str]:
    return [
        f'<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        f'<title>{_esc(title)}</title>',
        '<defs>',
        '<marker id="arrow" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto">',
        '<path d="M0,0 L10,4 L0,8 Z" fill="#334155"/>',
        '</marker>',
        '<marker id="arrow-dash" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto">',
        '<path d="M0,0 L10,4 L0,8 Z" fill="#64748b"/>',
        '</marker>',
        '</defs>',
        f'<rect width="{w}" height="{h}" fill="#f8fafc"/>',
        f'<text x="{w//2}" y="28" text-anchor="middle" font-family="{FONT}" font-size="20" font-weight="700" fill="#0f172a">{_esc(title)}</text>',
    ]


def _svg_close() -> list[str]:
    return ["</svg>"]


def _box(x: int, y: int, w: int, h: int, text: str, fill: str = "#e2e8f0", stroke: str = "#475569") -> str:
    lines = text.split("\n")
    fs = 13 if len(lines) <= 2 else 12
    ty = y + h / 2 - (len(lines) - 1) * (fs + 2) / 2 + fs / 2
    parts = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
    ]
    for i, line in enumerate(lines):
        parts.append(
            f'<text x="{x + w/2}" y="{ty + i * (fs + 4)}" text-anchor="middle" '
            f'font-family="{FONT}" font-size="{fs}" fill="#0f172a">{_esc(line)}</text>'
        )
    return "\n".join(parts)


def _group(x: int, y: int, w: int, h: int, label: str, stroke: str = "#94a3b8") -> str:
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="none" '
        f'stroke="{stroke}" stroke-width="2" stroke-dasharray="6 4"/>'
        f'<text x="{x + 12}" y="{y + 20}" font-family="{FONT}" font-size="14" '
        f'font-weight="600" fill="#475569">{_esc(label)}</text>'
    )


def _arrow(x1: int, y1: int, x2: int, y2: int, dashed: bool = False) -> str:
    dash = ' stroke-dasharray="6 4"' if dashed else ""
    mk = "arrow-dash" if dashed else "arrow"
    return (
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#334155" stroke-width="2"{dash} '
        f'marker-end="url(#{mk})"/>'
    )


def _label(x: int, y: int, text: str, fs: int = 11, color: str = "#64748b") -> str:
    return f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{fs}" fill="{color}">{_esc(text)}</text>'


def diagram_1_layers() -> str:
    title = "\u56fe\u2460 \u7cfb\u7edf\u5206\u5c42\u4e0e\u5916\u90e8\u89d2\u8272"
    w, h = 1100, 780
    lines = _svg_open(w, h, title)
    lines.append(_group(40, 50, 1020, 110, "\u63a7\u5236\u9762\u5ba2\u6237\u7aef operator", "#3b82f6"))
    for i, t in enumerate(["CLI openclaw", "Web \u63a7\u5236 UI", "macOS App"]):
        lines.append(_box(80 + i * 320, 80, 240, 60, t, "#dbeafe", "#3b82f6"))
    lines.append(_group(40, 180, 1020, 80, "\u8bbe\u5907\u8282\u70b9 role node", "#8b5cf6"))
    lines.append(_box(430, 200, 240, 50, "iOS / Android / headless", "#ede9fe", "#8b5cf6"))
    lines.append(_group(40, 280, 1020, 150, "Gateway \u8fdb\u7a0b", "#f59e0b"))
    for i, t in enumerate(["WebSocket\nHTTP", "ChannelManager", "RPC\ncoreGatewayHandlers", "dedupe\nbroadcast"]):
        lines.append(_box(70 + i * 245, 310, 210, 95, t, "#fef3c7", "#f59e0b"))
    lines.append(_group(40, 450, 1020, 120, "\u63d2\u4ef6\u5c42", "#10b981"))
    lines.append(_box(250, 480, 280, 70, "Channel \u63d2\u4ef6", "#d1fae5", "#10b981"))
    lines.append(_box(570, 480, 280, 70, "Provider \u63d2\u4ef6", "#d1fae5", "#10b981"))
    lines.append(_group(40, 590, 1020, 120, "\u5916\u90e8\u7cfb\u7edf", "#ef4444"))
    lines.append(_box(250, 625, 280, 60, "IM \u5382\u5546 API", "#fee2e2", "#ef4444"))
    lines.append(_box(570, 625, 280, 60, "\u6a21\u578b API", "#fee2e2", "#ef4444"))
    lines += [
        _arrow(190, 140, 190, 280),
        _arrow(550, 140, 550, 280),
        _arrow(660, 250, 660, 280),
        _arrow(175, 405, 390, 450),
        _arrow(660, 405, 660, 450),
        _arrow(390, 550, 390, 590),
        _arrow(710, 550, 710, 590),
        _arrow(390, 685, 390, 720),
        _arrow(710, 685, 710, 720),
    ]
    lines += _svg_close()
    return "\n".join(lines)


def diagram_2_startup() -> str:
    title = "\u56fe\u2461 Gateway \u542f\u52a8\u987a\u5e8f"
    w, h = 1400, 220
    steps = [
        "A\n\u914d\u7f6e\u5feb\u7167\n+ auth/secrets",
        "B\n\u63d2\u4ef6 bootstrap\n\u5143\u6570\u636e",
        "C\nChannelManager",
        "D\nHTTP WSS TLS\ndedupe clients",
        "E\nNode \u4f1a\u8bdd\u6865\nlive state",
        "F\nlisten\npost-attach \u542f\u6e20\u9053",
    ]
    lines = _svg_open(w, h, title)
    bw, gap = 180, 28
    x0 = 40
    for i, s in enumerate(steps):
        x = x0 + i * (bw + gap)
        lines.append(_box(x, 70, bw, 100, s, "#fef3c7", "#f59e0b"))
        if i < len(steps) - 1:
            lines.append(_arrow(x + bw, 120, x + bw + gap, 120))
    lines += _svg_close()
    return "\n".join(lines)


def diagram_3_ws() -> str:
    title = "\u56fe\u2462 WebSocket \u63e1\u624b\u4e0e\u4e1a\u52a1\u8bf7\u6c42"
    w, h = 1100, 520
    parts = ["\u5ba2\u6237\u7aef", "Gateway WS", "handleGatewayRequest", "agent / send \u7b49"]
    xs = [120, 380, 640, 900]
    lines = _svg_open(w, h, title)
    for x, p in zip(xs, parts):
        lines.append(_box(x - 70, 50, 140, 50, p, "#dbeafe", "#3b82f6"))
        lines.append(f'<line x1="{x}" y1="100" x2="{x}" y2="480" stroke="#cbd5e1" stroke-width="2" stroke-dasharray="4 4"/>')
    msgs = [
        (0, 1, 140, "\u9996\u5e27 connect \u9274\u6743\u914d\u5bf9", False),
        (1, 0, 170, "hello-ok", True),
        (0, 1, 210, "req: id + method + params", False),
        (1, 2, 250, "authorize / \u53ef\u7528\u6027 / \u5199\u9650\u6d41", False),
        (2, 3, 300, "withPluginRuntimeGatewayRequestScope", False),
        (3, 2, 340, "\u7ed3\u679c\u6216\u4e8b\u4ef6\u6d41", True),
        (2, 1, 390, "res", True),
        (1, 0, 430, "res + event", True),
    ]
    for fr, to, y, text, dashed in msgs:
        x1, x2 = xs[fr], xs[to]
        if dashed:
            lines.append(
                f'<line x1="{x1+10}" y1="{y}" x2="{x2-10}" y2="{y}" stroke="#64748b" '
                f'stroke-width="2" stroke-dasharray="6 4" marker-end="url(#arrow-dash)"/>'
            )
        else:
            lines.append(_arrow(x1 + 10, y, x2 - 10, y))
        lines.append(_label(min(x1, x2) + 20, y - 6, text))
    lines += _svg_close()
    return "\n".join(lines)


def diagram_4_inbound() -> str:
    title = "\u56fe\u2463 \u5165\u7ad9\u6d88\u606f\u5168\u94fe\u8def"
    w, h = 900, 920
    nodes = [
        "Provider \u539f\u59cb\u4e8b\u4ef6",
        "ingest",
        "classify",
        "preflight \u914d\u5bf9\u7b49",
        "resolveTurn",
        "resolveAgentRoute",
        "agentId + sessionKey",
        "\u4f1a\u8bdd\u961f\u5217 + \u5199\u9501",
        "contextEngine\nassemble",
        "pi-agent-core\n\u6a21\u578b\u5de5\u5177\u5faa\u73af",
        "reply pipeline\ndurable deliver",
        "\u6e20\u9053\u51fa\u7ad9",
    ]
    lines = _svg_open(w, h, title)
    cx, bw, bh, gap = 450, 320, 52, 18
    y = 60
    coords: list[tuple[int, int]] = []
    for n in nodes:
        lines.append(_box(cx - bw // 2, y, bw, bh, n, "#ecfdf5", "#10b981"))
        coords.append((cx, y + bh // 2))
        y += bh + gap
    drops = [
        (1, "admission drop", 680, 175),
        (2, "handled", 680, 245),
        (3, "drop handled", 680, 315),
    ]
    for idx, label, dx, dy in drops:
        lines.append(_box(dx, dy - 22, 150, 44, label, "#fee2e2", "#ef4444"))
        sx, sy = coords[idx][0] + bw // 2, coords[idx][1]
        lines.append(_arrow(sx, sy, dx, dy))
        lines.append(_label(sx + 8, sy - 8, "\u7a7a/\u975e\u6cd5" if idx == 0 else ("\u4e0d\u542f\u4e00\u8f6e" if idx == 1 else "\u62d2\u6536"), 10))
    for i in range(len(coords) - 1):
        x1, y1 = coords[i]
        x2, y2 = coords[i + 1]
        lines.append(_arrow(x1, y1 + bh // 2, x2, y2 - bh // 2))
    lines += _svg_close()
    return "\n".join(lines)


def diagram_5_agent() -> str:
    title = "\u56fe\u2464 Agent \u5355\u6b21\u8fd0\u884c"
    w, h = 1200, 360
    lines = _svg_open(w, h, title)
    lines.append(_group(40, 60, 340, 250, "\u5f02\u6b65\u53d7\u7406 accept", "#3b82f6"))
    lines.append(_box(80, 120, 120, 50, "agent RPC", "#dbeafe", "#3b82f6"))
    lines.append(_box(220, 120, 130, 50, "\u7acb\u5373\u8fd4\u56de\nrunId", "#dbeafe", "#3b82f6"))
    lines.append(_arrow(200, 145, 220, 145))
    lines.append(_group(420, 60, 740, 250, "\u540c sessionKey \u4e32\u884c run", "#10b981"))
    run = [
        (460, "runEmbeddedPiAgent"),
        (620, "skills \u7cfb\u7edf\u63d0\u793a"),
        (780, "\u6a21\u578b"),
        (940, "\u5de5\u5177"),
        (780, "\u6a21\u578b"),
        (620, "\u6d41\u5f0f\u8f93\u51fa"),
        (460, "\u6301\u4e45\u5316\ntranscript"),
    ]
    # simplified horizontal layout inside run group
    rx = [460, 600, 740, 880, 740, 600, 460]
    ry = [120, 120, 120, 120, 200, 200, 200]
    labels = [
        "runEmbeddedPiAgent", "skills", "\u6a21\u578b", "\u5de5\u5177",
        "\u6a21\u578b", "\u6d41\u5f0f\u8f93\u51fa", "transcript",
    ]
    for x, y, lb in zip(rx, ry, labels):
        lines.append(_box(x, y, 110, 50, lb, "#d1fae5", "#10b981"))
    lines += [
        _arrow(570, 145, 600, 145),
        _arrow(710, 145, 740, 145),
        _arrow(850, 145, 880, 145),
        _arrow(935, 145, 795, 200),
        _arrow(795, 200, 655, 200),
        _arrow(655, 200, 515, 200),
        _arrow(350, 145, 460, 145),
        _box(180, 260, 120, 44, "agent.wait", "#f1f5f9", "#64748b"),
        _arrow(240, 260, 515, 225, dashed=True),
        _label(260, 248, "\u7b49\u5f85 lifecycle \u7ed3\u675f", 11),
    ]
    lines += _svg_close()
    return "\n".join(lines)


def diagram_6_plugins() -> str:
    title = "\u56fe\u2465 \u63d2\u4ef6\u751f\u547d\u5468\u671f"
    w, h = 700, 620
    steps = [
        "manifest\nopenclaw.plugin.json",
        "discovery",
        "validation\nactivation plan",
        "runtime load",
        "registerChannel\nregisterProvider\nhooks",
        "Gateway / Agent\n\u7ba1\u7ebf\u6d88\u8d39",
    ]
    lines = _svg_open(w, h, title)
    cx, bw, bh, gap = 350, 360, 62, 22
    y = 55
    for i, s in enumerate(steps):
        fill = "#ede9fe" if i == 0 else "#d1fae5" if i == len(steps) - 1 else "#ecfdf5"
        stroke = "#8b5cf6" if i == 0 else "#10b981"
        lines.append(_box(cx - bw // 2, y, bw, bh, s, fill, stroke))
        if i < len(steps) - 1:
            lines.append(_arrow(cx, y + bh, cx, y + bh + gap))
        y += bh + gap
    lines += _svg_close()
    return "\n".join(lines)


def diagram_7_overview() -> str:
    title = "\u516d\u56fe\u5173\u8054\u4e0e\u6570\u636e\u6d41\u603b\u89c8"
    w, h = 1200, 680
    lines = _svg_open(w, h, title)
    lines.append(_group(40, 55, 520, 180, "\u542f\u52a8\u9636\u6bb5 \u56fe\u2461", "#f59e0b"))
    for i, t in enumerate(["\u914d\u7f6e+auth", "\u63d2\u4ef6 bootstrap", "ChannelManager+WSS", "post-attach \u542f\u6e20\u9053"]):
        lines.append(_box(60 + i * 120, 100, 100, 50, t, "#fef3c7", "#f59e0b"))
        if i < 3:
            lines.append(_arrow(160 + i * 120, 125, 180 + i * 120, 125))
    lines.append(_group(40, 260, 520, 200, "\u8fd0\u884c\u9636\u6bb5", "#10b981"))
    run = ["IM \u6d88\u606f", "Turn \u6f0f\u6597 \u56fe\u2464", "Agent \u5faa\u73af \u56fe\u2465", "\u6e20\u9053\u51fa\u7ad9"]
    for i, t in enumerate(run):
        lines.append(_box(60 + i * 120, 320, 100, 55, t, "#d1fae5", "#10b981"))
        if i < 3:
            lines.append(_arrow(160 + i * 120, 347, 180 + i * 120, 347))
    lines.append(_group(600, 55, 560, 405, "\u63a7\u5236\u9762 \u56fe\u2463", "#3b82f6"))
    ctrl = ["CLI/WebUI", "connect+req", "agent/send RPC", "Agent \u5faa\u73af"]
    for i, t in enumerate(ctrl):
        lines.append(_box(630 + i * 120, 120, 100, 50, t, "#dbeafe", "#3b82f6"))
        if i < 3:
            lines.append(_arrow(730 + i * 120, 145, 750 + i * 120, 145))
    lines.append(_box(630, 320, 200, 55, "\u63d2\u4ef6 \u56fe\u2466", "#ede9fe", "#8b5cf6"))
    lines += [
        _arrow(300, 235, 300, 260),
        _arrow(870, 170, 400, 320),
        _arrow(400, 375, 870, 375, dashed=True),
        _arrow(730, 375, 730, 170, dashed=True),
        _arrow(730, 260, 730, 320, dashed=True),
        _label(310, 248, "\u542f\u52a8 \u2192 \u8fd0\u884c", 12),
        _label(520, 300, "RPC \u2192 Agent", 11),
    ]
    lines += _svg_close()
    return "\n".join(lines)


DIAGRAMS: list[tuple[str, str, str]] = [
    ("01-\u7cfb\u7edf\u5206\u5c42.svg", diagram_1_layers(), "\u56fe\u2460 \u7cfb\u7edf\u5206\u5c42\u4e0e\u5916\u90e8\u89d2\u8272"),
    ("02-Gateway\u542f\u52a8.svg", diagram_2_startup(), "\u56fe\u2461 Gateway \u542f\u52a8\u987a\u5e8f"),
    ("03-WebSocket.svg", diagram_3_ws(), "\u56fe\u2462 WebSocket \u63e1\u624b\u4e0e\u4e1a\u52a1\u8bf7\u6c42"),
    ("04-\u5165\u7ad9\u5168\u94fe\u8def.svg", diagram_4_inbound(), "\u56fe\u2463 \u5165\u7ad9\u6d88\u606f\u5168\u94fe\u8def"),
    ("05-Agent\u5355\u6b21\u8fd0\u884c.svg", diagram_5_agent(), "\u56fe\u2464 Agent \u5355\u6b21\u8fd0\u884c"),
    ("06-\u63d2\u4ef6\u751f\u547d\u5468\u671f.svg", diagram_6_plugins(), "\u56fe\u2465 \u63d2\u4ef6\u751f\u547d\u5468\u671f"),
    ("07-\u516d\u56fe\u5173\u8054.svg", diagram_7_overview(), "\u516d\u56fe\u5173\u8054\u4e0e\u6570\u636e\u6d41\u603b\u89c8"),
]


def _patch_markdown(files: list[tuple[str, str]]) -> None:
    if not MD_PATH.exists():
        return
    text = MD_PATH.read_text(encoding="utf-8")
    text = re.sub(
        r"\u56fe\u7247\u53ef\u5728 VS Code.*?\u6e32\u67d3\u3002",
        "\u53ef\u89c6\u5316\u56fe\u5f62\u5df2\u751f\u6210\u5728\u684c\u9762 `OpenClaw\u6846\u67b6\u56fe/` \u76ee\u5f55\uff1b"
        "\u53cc\u51fb SVG \u6216\u6253\u5f00 `index.html` \u5373\u53ef\u67e5\u770b\u3002",
        text,
        flags=re.S,
    )
    # Replace each mermaid block under ### X.1 ԭͼ with image embed
    mapping = [
        (r"(### 2\.1 \u539f\u56fe\n\n)```mermaid.*?```", files[0]),
        (r"(### 3\.1 \u539f\u56fe\n\n)```mermaid.*?```", files[1]),
        (r"(### 4\.1 \u539f\u56fe\n\n)```mermaid.*?```", files[2]),
        (r"(### 5\.1 \u539f\u56fe\n\n)```mermaid.*?```", files[3]),
        (r"(### 6\.1 \u539f\u56fe\n\n)```mermaid.*?```", files[4]),
        (r"(### 7\.1 \u539f\u56fe\n\n)```mermaid.*?```", files[5]),
        (r"(## 8\. \u516d\u56fe\u5173\u8054\u4e0e\u6570\u636e\u6d41\u603b\u89c8\n\n)```mermaid.*?```", files[6]),
    ]
    for pat, (fname, caption) in mapping:
        img = f"![{caption}](OpenClaw\u6846\u67b6\u56fe/{fname})"
        text = re.sub(pat, lambda m, img=img: m.group(1) + img, text, count=1, flags=re.S)
    MD_PATH.write_text(text, encoding="utf-8")


def _write_index_html(entries: list[tuple[str, str]]) -> None:
    parts = [
        "<!DOCTYPE html><html lang='zh-CN'><head><meta charset='UTF-8'>",
        "<meta name='viewport' content='width=device-width,initial-scale=1'>",
        "<title>OpenClaw \u6846\u67b6\u56fe\u53ef\u89c6\u5316</title>",
        "<style>body{font-family:Microsoft YaHei,sans-serif;background:#f1f5f9;margin:0;padding:24px;}",
        "h1{text-align:center;color:#0f172a}.card{background:#fff;border-radius:12px;padding:16px;",
        "margin:20px auto;max-width:1200px;box-shadow:0 2px 8px rgba(0,0,0,.08)}",
        "h2{color:#334155;font-size:18px;margin:0 0 12px}img{max-width:100%;height:auto;display:block;margin:0 auto}</style></head><body>",
        "<h1>OpenClaw\uff08\u5c0f\u9f99\u867e\uff09\u6846\u67b6\u56fe\u53ef\u89c6\u5316</h1>",
        "<p style='text-align:center;color:#64748b'>\u53cc\u51fb\u5355\u5f20 SVG \u53ef\u653e\u5927\uff1b\u6216\u5728\u6d4f\u89c8\u5668\u4e2d\u67e5\u770b\u672c\u9875\u3002</p>",
    ]
    for fname, caption in entries:
        parts.append(f"<div class='card'><h2>{html.escape(caption)}</h2>")
        parts.append(f"<img src='{html.escape(fname)}' alt='{html.escape(caption)}'/></div>")
    parts.append("</body></html>")
    (OUT_DIR / "index.html").write_text("".join(parts), encoding="utf-8")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    written: list[tuple[str, str]] = []
    for fname, svg, caption in DIAGRAMS:
        path = OUT_DIR / fname
        path.write_text(svg, encoding="utf-8")
        written.append((fname, caption))
        print("WROTE", path)
    _write_index_html(written)
    _patch_markdown(written)
    print("OK index:", OUT_DIR / "index.html")
    print("OK md patched:", MD_PATH)


if __name__ == "__main__":
    main()
