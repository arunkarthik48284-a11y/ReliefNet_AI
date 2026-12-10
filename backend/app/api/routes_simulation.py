from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.websocket_manager import ws_manager
from app.schemas import SimulationTriggerRequest
from app.services.seed_service import reset_database_to_seed
from app.services.simulation_engine import simulation_manager

router = APIRouter(tags=["Emergency Simulation"])


class SpeedUpdate(BaseModel):
    speed: int


@router.post("/simulation/trigger")
async def trigger_simulation(payload: SimulationTriggerRequest):
    return await simulation_manager.trigger_scenario(
        scenario=payload.scenario,
        speed=payload.speed,
        auto_approve=payload.auto_approve,
    )


@router.post("/simulation/speed")
async def set_simulation_speed(payload: SpeedUpdate):
    simulation_manager.set_speed(payload.speed)
    return {"speed": simulation_manager.speed}


@router.post("/simulation/reset")
async def reset_simulation(db: AsyncSession = Depends(get_db)):
    await reset_database_to_seed(db)
    await ws_manager.broadcast("simulation.reset", {"status": "reset"})
    return {"status": "reset", "message": "Demo baseline restored"}
