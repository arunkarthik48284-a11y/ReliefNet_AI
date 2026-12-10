from fastapi import APIRouter
router = APIRouter()

@router.get("/vehicles")
async def vehicles():
    return {"status": "ok", "data": []}

@router.post("/vehicles/pings")
async def ping():
    return {"status": "ok", "data": {"received": True}}
