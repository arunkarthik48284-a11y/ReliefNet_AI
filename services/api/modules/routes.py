from fastapi import APIRouter
router = APIRouter()

@router.post("/routes")
async def create_route():
    return {"status": "ok", "data": {"route_id": "test-123"}}

@router.post("/routes/whatif")
async def what_if():
    return {"status": "ok", "data": {"scenario": "test"}}
