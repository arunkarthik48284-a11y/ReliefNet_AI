from datetime import datetime
from typing import Any
from pydantic import BaseModel, Field


class RequestedItemInput(BaseModel):
    category: str
    item_name: str | None = None
    quantity: int = Field(gt=0)


class ReliefRequestCreate(BaseModel):
    emergency_id: str
    shelter_id: str
    requested_items: list[RequestedItemInput]
    urgency: str = "CRITICAL"
    auto_coordinate: bool = True
    auto_approve: bool = False


class OrderApprovalInput(BaseModel):
    decision: str  # "approved" or "rejected"
    approved_by: str = "Command Admin"
    notes: str = ""


class OrderStatusInput(BaseModel):
    status: str


class RouteOut(BaseModel):
    id: str
    origin_lat: float
    origin_lng: float
    dest_lat: float
    dest_lng: float
    polyline_geojson: dict[str, Any]
    blocked_polyline_geojson: dict[str, Any] | None = None
    distance_km: float
    duration_min: float
    avoided_zone_ids: list[str]
    detour_km: float
    is_safe: bool

    model_config = {"from_attributes": True}


class DeliveryOut(BaseModel):
    id: str
    order_id: str
    supplier_id: str
    supplier_name: str | None = None
    vehicle_id: str
    vehicle_callsign: str | None = None
    driver_name: str | None = None
    route_id: str
    allocated_items: list[dict[str, Any]]
    status: str
    progress_pct: float
    eta_minutes: int
    dispatched_at: datetime | None = None
    completed_at: datetime | None = None
    route: RouteOut | None = None


class OrderOut(BaseModel):
    id: str
    order_code: str
    request_id: str
    emergency_id: str
    shelter_name: str | None = None
    status: str
    requires_approval: bool
    approved_by: str | None = None
    ai_rationale: str
    created_at: datetime
    delivered_at: datetime | None = None
    deliveries: list[DeliveryOut] = Field(default_factory=list)
