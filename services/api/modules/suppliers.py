from fastapi import APIRouter
router = APIRouter()

@router.get("/suppliers")
async def suppliers():
    return {"status": "ok", "data": []}

@router.get("/inventory")
async def inventory():
    return {"status": "ok", "data": []}

@router.post("/reservations")
async def reservations():
    return {"status": "ok", "data": {"reserved": True}}
