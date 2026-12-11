from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from app.api.router import api_router
from app.api.ws import router as ws_router
from app.core.config import settings
from app.core.database import AsyncSessionLocal, init_db
from app.core.supabase_client import is_supabase_api_configured
from app.services.seed_service import seed_initial_data
from app.services.simulation_engine import simulation_manager


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    async with AsyncSessionLocal() as db:
        await seed_initial_data(db)
    simulation_manager.start()
    yield
    await simulation_manager.stop()


app = FastAPI(
    title=settings.APP_NAME,
    description="Autonomous Emergency Response & Supply Chain Coordination Platform",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_origin_regex=settings.CORS_ORIGIN_REGEX or None,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization", "X-Requested-With"],
)


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


app.include_router(api_router)
app.include_router(ws_router)


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
        "database_mode": "supabase" if settings.is_supabase_db else "local-sqlite-fallback",
        "supabase_api_configured": is_supabase_api_configured(),
    }
