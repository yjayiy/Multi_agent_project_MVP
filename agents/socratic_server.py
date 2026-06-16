# -*- coding: utf-8 -*-
from agents.agent_server_factory import build_agent_app
from agents.socratic_agent import run_socratic_agent
from config.settings import settings

app = build_agent_app("SocraticAgent", "socratic_tutor", run_socratic_agent)

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=settings.socratic_agent_port)
