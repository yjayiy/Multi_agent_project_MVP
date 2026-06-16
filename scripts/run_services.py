# -*- coding: utf-8 -*-
"""Launch all KaoyanAgent services."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SERVICES = {
    "api": ("main.py", 8000),
    "memory": ("memory_service.server", 5020),
    "policy": ("agents.policy_server", 5010),
    "handoff": ("agents.handoff_server", 5011),
    "school": ("agents.school_server", 5012),
    "plan": ("agents.plan_server", 5013),
    "socratic": ("agents.socratic_server", 5014),
    "emotion": ("agents.emotion_server", 5015),
    "mcp": ("mcp_server.gateway", 5030),
}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("service", choices=list(SERVICES.keys()) + ["all"])
    args = parser.parse_args()
    if args.service == "all":
        print("\u8bf7\u5206\u522b\u5728\u4e0d\u540c\u7ec8\u7aef\u7a97\u53e3\u542f\u52a8\u5404\u670d\u52a1\uff1a")
        for name, (_, port) in SERVICES.items():
            print(f"  python scripts/run_services.py {name}   # :{port}")
        return
    target, port = SERVICES[args.service]
    print(f"Starting {args.service} on :{port}")
    if target == "main.py":
        subprocess.run([sys.executable, str(ROOT / target)], cwd=str(ROOT))
    else:
        subprocess.run([sys.executable, "-m", target], cwd=str(ROOT))


if __name__ == "__main__":
    main()
