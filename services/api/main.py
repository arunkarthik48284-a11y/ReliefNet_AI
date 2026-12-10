# FastAPI main app
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware

from core.logging import setup_logging
setup_logging()

from .modules import (
    weather_router,
    vehicles_router,
    suppliers_router,
    routes_router,
    orders_router,
    agents_router,
)

app = FastAPI(title="Simulation API")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Correlation ID middleware
class CorrelationIdMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        correlation_id = request.headers.get("X-Correlation-ID", "")
        if not correlation_id:
            correlation_id = "req-" + str(id(request))
        request.state.correlation_id = correlation_id
        response = await call_next(request)
        response.headers["X-Correlation-ID"] = correlation_id
        return response

app.add_middleware(CorrelationIdMiddleware)

# Routers
app.include_router(weather_router)
app.include_router(vehicles_router)
app.include_router(suppliers_router)
app.include_router(routes_router)
app.include_router(orders_router)
app.include_router(agents_router)

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.get("/ready")
async def ready():
    return {"status": "ready"}
