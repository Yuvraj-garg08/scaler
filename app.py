import os
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from typing import Dict, Any

from environment import EmailTriageEnv, Action
from tasks import TASKS

app = FastAPI(title="OpenEnv Email Triage", description="HF Space Deployment Endpoint")

app.mount("/static", StaticFiles(directory="static"), name="static")

# We will maintain one active environment mapping per user or just globally for demo.
active_envs: Dict[str, EmailTriageEnv] = {}

@app.get("/")
def read_root():
    return FileResponse("static/index.html")

@app.post("/reset/{task_name}")
def reset_env(task_name: str, session_id: str = "default"):
    if task_name not in TASKS:
        raise HTTPException(status_code=400, detail="Unknown task.")
    
    env = EmailTriageEnv(task_name)
    active_envs[session_id] = env
    obs = env.reset()
    return obs.model_dump()

@app.post("/step/{session_id}")
def step_env(session_id: str, action: Action):
    if session_id not in active_envs:
        raise HTTPException(status_code=404, detail="Session not found. Call /reset first.")
    
    env = active_envs[session_id]
    obs, reward, done, info = env.step(action)
    
    return {
        "observation": obs.model_dump(),
        "reward": reward,
        "done": done,
        "info": info
    }

@app.get("/state/{session_id}")
def get_state(session_id: str):
    if session_id not in active_envs:
        raise HTTPException(status_code=404, detail="Session not found.")
    
    env = active_envs[session_id]
    return env.state().model_dump()

if __name__ == "__main__":
    import uvicorn
    # When running standalone in Docker, use this
    uvicorn.run(app, host="0.0.0.0", port=7860)
