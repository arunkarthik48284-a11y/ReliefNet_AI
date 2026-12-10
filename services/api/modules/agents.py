from fastapi import APIRouter, HTTPException
router = APIRouter()

@router.get("/agents/health")
async def agents_health():
    return {"status": "ok", "data": {"healthy": True}}

@router.post("/agents/{agent_id}/pause")
async def pause_agent(agent_id: str):
    return {"status": "ok", "data": {"agent_id": agent_id, "paused": True}}

@router.get("/agents/tasks")
async def list_tasks():
    return {"status": "ok", "data": []}
