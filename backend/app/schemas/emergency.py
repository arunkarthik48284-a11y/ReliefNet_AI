from datetime import datetime
from typing import Any
from pydantic import BaseModel, Field


class AffectedZoneOut(BaseModel):
    id: str
    emergency_id: str
    name: str
    zone_type: str
    polygon_geojson: dict[str, Any]
    risk_score: int
    weather_snapshot: dict[str, Any]
    updated_at: datetime

    model_config = {"from_attributes": True}


class EmergencyCreate(BaseModel):
    title: str
    disaster_type: str = "FLOOD"
    severity: str = "CRITICAL"
    description: str = ""
    epicenter_lat: float
    epicenter_lng: float
    radius_deg: float = 0.022
    zone_name: str = "Primary Impact Zone"
    is_simulated: bool = False


class EmergencyOut(BaseModel):
    id: str
    title: str
    disaster_type: str
    severity: str
    status: str
    description: str
    epicenter_lat: float
    epicenter_lng: float
    is_simulated: bool
    started_at: datetime
    resolved_at: datetime | None = None
    affected_zones: list[AffectedZoneOut] = Field(default_factory=list)

    model_config = {"from_attributes": True}


class ShelterOut(BaseModel):
    id: str
    name: str
    address: str
    lat: float
    lng: float
    capacity_people: int
    current_occupancy: int
    contact_name: str
    status: str

    model_config = {"from_attributes": True}


class AlertOut(BaseModel):
    id: str
    emergency_id: str | None = None
    alert_type: str
    severity: str
    title: str
    message: str
    is_acknowledged: bool
    acknowledged_by: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}
