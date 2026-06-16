# -*- coding: utf-8 -*-
from agents.agent_server_factory import build_agent_app
from agents.school_agent import run_school_agent
from config.settings import settings

app = build_agent_app("SchoolAgent", "school_advise", run_school_agent)

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=settings.school_agent_port)
