"""Load sample FAQ into MySQL (requires docker mysql up)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from config.settings import settings


def main() -> None:
    faqs = json.loads((ROOT / "data" / "sample" / "faq.json").read_text(encoding="utf-8"))
    import pymysql

    conn = pymysql.connect(
        host=settings.mysql_host,
        port=settings.mysql_port,
        user=settings.mysql_user,
        password=settings.mysql_password,
        database=settings.mysql_database,
        charset="utf8mb4",
    )
    with conn.cursor() as cur:
        for item in faqs:
            cur.execute(
                "INSERT INTO t_faq_hot (faq_id, canonical_q, canonical_a, reviewer, source_url) "
                "VALUES (%s,%s,%s,%s,%s) ON DUPLICATE KEY UPDATE canonical_a=VALUES(canonical_a)",
                (item["faq_id"], item["q"], item["a"], "etl", item.get("source_url", "")),
            )
    conn.commit()
    conn.close()
    print(f"Loaded {len(faqs)} FAQ rows into MySQL.")


if __name__ == "__main__":
    main()
