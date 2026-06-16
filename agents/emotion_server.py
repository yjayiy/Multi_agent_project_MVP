# -*- coding: utf-8 -*-
from agents.agent_server_factory import build_agent_app
from agents.emotion_agent import run_emotion_agent
from config.settings import settings

app = build_agent_app("EmotionAgent", "emotion_support", run_emotion_agent)

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=settings.emotion_agent_port)
