from fastapi import APIRouter
from app.api import (
    routes_agents,
    routes_analytics,
    routes_dashboard,
    routes_emergencies,
    routes_fleet,
    routes_inventory,
    routes_orders,
    routes_simulation,
)

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(routes_dashboard.router)
api_router.include_router(routes_emergencies.router)
api_router.include_router(routes_inventory.router)
api_router.include_router(routes_fleet.router)
api_router.include_router(routes_orders.router)
api_router.include_router(routes_agents.router)
api_router.include_router(routes_analytics.router)
api_router.include_router(routes_simulation.router)
