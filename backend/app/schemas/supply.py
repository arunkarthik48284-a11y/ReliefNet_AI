from datetime import datetime
from pydantic import BaseModel, Field


class InventoryItemCreate(BaseModel):
    supplier_id: str
    item_name: str
    category: str
    unit: str = "units"
    quantity_on_hand: int = Field(ge=0)
    min_threshold: int = Field(default=100, ge=0)


class InventoryItemUpdate(BaseModel):
    quantity_on_hand: int | None = Field(default=None, ge=0)
    quantity_delta: int | None = None
    min_threshold: int | None = Field(default=None, ge=0)


class InventoryItemOut(BaseModel):
    id: str
    supplier_id: str
    item_name: str
    category: str
    unit: str
    quantity_on_hand: int
    quantity_reserved: int
    quantity_available: int
    min_threshold: int
    is_low_stock: bool
    updated_at: datetime


class SupplierCreate(BaseModel):
    name: str
    supplier_type: str = "DEPOT"
    address: str
    lat: float
    lng: float
    contact_phone: str = "+91-44-2815-0000"
    status: str = "AVAILABLE"


class SupplierOut(BaseModel):
    id: str
    name: str
    supplier_type: str
    address: str
    lat: float
    lng: float
    contact_phone: str
    status: str
    created_at: datetime
    inventory_items: list[InventoryItemOut] = Field(default_factory=list)
