# -*- coding: utf-8 -*-
from agents.agent_server_factory import build_agent_app
from agents.plan_agent import run_plan_agent
from config.settings import settings

app = build_agent_app("PlanAgent", "plan_generate", run_plan_agent)

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=settings.plan_agent_port)
