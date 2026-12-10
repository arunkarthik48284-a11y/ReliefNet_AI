from fastapi import APIRouter
router = APIRouter()

@router.get("/weather")
async def weather():
    return {"status": "ok", "data": {"temperature": 25, "conditions": "clear"}}

@router.get("/hazards")
async def hazards():
    return {"status": "ok", "data": []}
