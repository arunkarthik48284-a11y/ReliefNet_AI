from pydantic import BaseModel


class DriverOut(BaseModel):
    id: str
    name: str
    phone: str
    license_number: str
    status: str
    experience_years: int

    model_config = {"from_attributes": True}


class VehicleStatusUpdate(BaseModel):
    status: str


class VehicleOut(BaseModel):
    id: str
    callsign: str
    vehicle_type: str
    driver_id: str | None = None
    capacity_kg: int
    current_lat: float
    current_lng: float
    heading: float
    speed_kmh: float
    fuel_pct: int
    status: str
    driver: DriverOut | None = None
    assigned_order_code: str | None = None
    assigned_destination: str | None = None

    model_config = {"from_attributes": True}
