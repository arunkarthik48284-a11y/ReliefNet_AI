from datetime import datetime
from typing import Any
from pydantic import BaseModel


class AIAgentOut(BaseModel):
    id: str
    agent_key: str
    display_name: str
    role_description: str
    status: str
    current_task: str
    tasks_completed: int
    last_active_at: datetime | None = None

    model_config = {"from_attributes": True}


class AgentExecutionLogOut(BaseModel):
    id: str
    run_id: str
    agent_id: str
    agent_key: str | None = None
    agent_name: str | None = None
    order_id: str | None = None
    emergency_id: str | None = None
    message_type: str
    target_agent: str | None = None
    summary: str
    payload: dict[str, Any]
    duration_ms: int
    created_at: datetime


class AgentRunRequest(BaseModel):
    emergency_id: str
    request_id: str | None = None
    auto_approve: bool = False


class SimulationTriggerRequest(BaseModel):
    scenario: str = "flood"  # "flood" | "cyclone"
    speed: int = 2
    auto_approve: bool = False
