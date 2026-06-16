"""KaoyanAgent MVP entry: FastAPI on port API_PORT (default 8000)."""

from __future__ import annotations

import uvicorn

from config.settings import settings

if __name__ == "__main__":
    uvicorn.run(
        "api.app:app",
        host="0.0.0.0",
        port=settings.api_port,
        reload=True,
    )
