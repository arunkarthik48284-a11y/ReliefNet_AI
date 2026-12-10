from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.agents.graph import run_coordination_workflow
from app.core.database import get_db
from app.models import AIAgent, AgentExecutionLog, Emergency, ReliefRequest, Shelter
from app.models.user import new_uuid
from app.schemas import AgentExecutionLogOut, AgentRunRequest, AIAgentOut

router = APIRouter(tags=["AI Agents"])


@router.get("/agents", response_model=list[AIAgentOut])
async def list_agents(db: AsyncSession = Depends(get_db)):
    order_priority = [
        "master_coordinator",
        "weather_agent",
        "inventory_agent",
        "fleet_agent",
        "route_agent",
        "order_agent",
    ]
    agents = list((await db.execute(select(AIAgent))).scalars().all())
    agents.sort(key=lambda a: order_priority.index(a.agent_key) if a.agent_key in order_priority else 99)
    return agents


@router.get("/agents/logs", response_model=list[AgentExecutionLogOut])
async def list_agent_logs(
    agent_key: str | None = None,
    run_id: str | None = None,
    limit: int = 80,
    db: AsyncSession = Depends(get_db),
):
    agents = {a.id: a for a in (await db.execute(select(AIAgent))).scalars().all()}
    stmt = select(AgentExecutionLog).order_by(AgentExecutionLog.created_at.desc()).limit(limit)
    if run_id:
        stmt = stmt.where(AgentExecutionLog.run_id == run_id)
    if agent_key and agent_key != "ALL":
        target = next((a for a in agents.values() if a.agent_key == agent_key), None)
        if target:
            stmt = stmt.where(AgentExecutionLog.agent_id == target.id)

    logs = list((await db.execute(stmt)).scalars().all())
    return [
        AgentExecutionLogOut(
            id=l.id,
            run_id=l.run_id,
            agent_id=l.agent_id,
            agent_key=agents[l.agent_id].agent_key if l.agent_id in agents else None,
            agent_name=agents[l.agent_id].display_name if l.agent_id in agents else "Agent",
            order_id=l.order_id,
            emergency_id=l.emergency_id,
            message_type=l.message_type,
            target_agent=l.target_agent,
            summary=l.summary,
            payload=l.payload,
            duration_ms=l.duration_ms,
            created_at=l.created_at,
        )
        for l in logs
    ]


@router.post("/agents/run")
async def trigger_agent_run(payload: AgentRunRequest, db: AsyncSession = Depends(get_db)):
    emg = (await db.execute(select(Emergency).where(Emergency.id == payload.emergency_id))).scalar_one_or_none()
    if not emg:
        raise HTTPException(status_code=404, detail="Emergency not found")

    req_id = payload.request_id
    if not req_id:
        req = (
            await db.execute(
                select(ReliefRequest)
                .where(ReliefRequest.emergency_id == payload.emergency_id)
                .order_by(ReliefRequest.created_at.desc())
            )
        ).scalars().first()
        if req:
            req_id = req.id
        else:
            shl = (await db.execute(select(Shelter))).scalars().first()
            if not shl:
                raise HTTPException(status_code=400, detail="No shelter available for relief request")
            new_req = ReliefRequest(
                id=new_uuid(),
                emergency_id=emg.id,
                shelter_id=shl.id,
                requested_items=[
                    {"category": "WATER", "item_name": "Potable Water Cases", "quantity": 200},
                    {"category": "FOOD", "item_name": "Ready-to-Eat Meal Packs", "quantity": 150},
                ],
                urgency="HIGH",
                status="OPEN",
            )
            db.add(new_req)
            await db.commit()
            req_id = new_req.id

    res = await run_coordination_workflow(
        emergency_id=emg.id,
        request_id=req_id,
        trigger_source="manual_request",
        auto_approve=payload.auto_approve,
    )
    return {
        "run_id": res["run_id"],
        "order_id": res.get("final_order_id"),
        "status": res.get("status"),
        "ai_rationale": res.get("ai_rationale"),
    }
