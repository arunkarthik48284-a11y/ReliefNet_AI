from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.agents.tools import emit_alert
from app.core.database import get_db
from app.core.websocket_manager import ws_manager
from app.models import InventoryItem, Supplier
from app.models.user import new_uuid
from app.schemas import InventoryItemCreate, InventoryItemOut, InventoryItemUpdate, SupplierCreate, SupplierOut

router = APIRouter(tags=["Inventory & Suppliers"])


def _serialize_item(item: InventoryItem) -> InventoryItemOut:
    avail = item.quantity_available
    return InventoryItemOut(
        id=item.id,
        supplier_id=item.supplier_id,
        item_name=item.item_name,
        category=item.category,
        unit=item.unit,
        quantity_on_hand=item.quantity_on_hand,
        quantity_reserved=item.quantity_reserved,
        quantity_available=avail,
        min_threshold=item.min_threshold,
        is_low_stock=avail <= item.min_threshold,
        updated_at=item.updated_at,
    )


@router.get("/suppliers", response_model=list[SupplierOut])
async def list_suppliers(
    status: str | None = None,
    q: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    stmt = select(Supplier).options(selectinload(Supplier.inventory_items)).order_by(Supplier.name)
    if status and status != "ALL":
        stmt = stmt.where(Supplier.status == status.upper())
    res = await db.execute(stmt)
    suppliers = list(res.scalars().all())
    if q:
        ql = q.lower()
        suppliers = [s for s in suppliers if ql in s.name.lower() or ql in s.address.lower()]

    return [
        SupplierOut(
            id=s.id,
            name=s.name,
            supplier_type=s.supplier_type,
            address=s.address,
            lat=s.lat,
            lng=s.lng,
            contact_phone=s.contact_phone,
            status=s.status,
            created_at=s.created_at,
            inventory_items=[_serialize_item(i) for i in s.inventory_items],
        )
        for s in suppliers
    ]


@router.post("/suppliers", response_model=SupplierOut)
async def create_supplier(payload: SupplierCreate, db: AsyncSession = Depends(get_db)):
    sup = Supplier(id=new_uuid(), **payload.model_dump())
    db.add(sup)
    await db.commit()
    await db.refresh(sup)
    return SupplierOut(
        id=sup.id,
        name=sup.name,
        supplier_type=sup.supplier_type,
        address=sup.address,
        lat=sup.lat,
        lng=sup.lng,
        contact_phone=sup.contact_phone,
        status=sup.status,
        created_at=sup.created_at,
        inventory_items=[],
    )


@router.get("/inventory", response_model=list[InventoryItemOut])
async def list_inventory(
    category: str | None = None,
    low_stock_only: bool = False,
    db: AsyncSession = Depends(get_db),
):
    stmt = select(InventoryItem).order_by(InventoryItem.category, InventoryItem.item_name)
    if category and category != "ALL":
        stmt = stmt.where(InventoryItem.category == category.upper())
    items = list((await db.execute(stmt)).scalars().all())
    out = [_serialize_item(i) for i in items]
    if low_stock_only:
        out = [i for i in out if i.is_low_stock]
    return out


@router.post("/inventory", response_model=InventoryItemOut)
async def add_inventory_item(payload: InventoryItemCreate, db: AsyncSession = Depends(get_db)):
    sup = (await db.execute(select(Supplier).where(Supplier.id == payload.supplier_id))).scalar_one_or_none()
    if not sup:
        raise HTTPException(status_code=404, detail="Supplier not found")

    item = InventoryItem(
        id=new_uuid(),
        supplier_id=payload.supplier_id,
        item_name=payload.item_name,
        category=payload.category.upper(),
        unit=payload.unit,
        quantity_on_hand=payload.quantity_on_hand,
        quantity_reserved=0,
        min_threshold=payload.min_threshold,
    )
    db.add(item)
    await db.commit()
    await db.refresh(item)
    await ws_manager.broadcast("inventory.updated", {"id": item.id, "supplier_id": item.supplier_id})
    return _serialize_item(item)


@router.patch("/inventory/{item_id}", response_model=InventoryItemOut)
async def update_inventory_item(item_id: str, payload: InventoryItemUpdate, db: AsyncSession = Depends(get_db)):
    item = (await db.execute(select(InventoryItem).where(InventoryItem.id == item_id))).scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=404, detail="Inventory item not found")

    if payload.quantity_on_hand is not None:
        item.quantity_on_hand = max(item.quantity_reserved, payload.quantity_on_hand)
    elif payload.quantity_delta is not None:
        item.quantity_on_hand = max(item.quantity_reserved, item.quantity_on_hand + payload.quantity_delta)

    if payload.min_threshold is not None:
        item.min_threshold = payload.min_threshold

    await db.commit()
    await db.refresh(item)

    if item.quantity_available <= item.min_threshold:
        await emit_alert(
            db,
            alert_type="LOW_STOCK",
            severity="WARNING",
            title=f"Low Stock Alert — {item.item_name}",
            message=f"Stock level ({item.quantity_available} {item.unit}) fell below threshold ({item.min_threshold}).",
        )

    await ws_manager.broadcast("inventory.updated", {"id": item.id, "supplier_id": item.supplier_id})
    return _serialize_item(item)
