from fastapi import APIRouter, HTTPException
router = APIRouter()

@router.get("/orders")
async def list_orders():
    return {"status": "ok", "data": []}

@router.post("/orders")
async def create_order():
    return {"status": "ok", "data": {"order_id": "test-123"}}

@router.get("/orders/{order_id}")
async def get_order(order_id: str):
    return {"status": "ok", "data": {"id": order_id}}
