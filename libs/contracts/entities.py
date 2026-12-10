# Core entity stubs (Pydantic models)
from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from uuid import uuid4

class User(BaseModel):
    id: str = Field(default_factory=lambda: uuid4().hex)
    username: str
    email: str
    role: str = 'user'
    created_at: datetime = Field(default_factory=datetime.utcnow)

class Vehicle(BaseModel):
    id: str = Field(default_factory=lambda: uuid4().hex)
    vin: str
    license_plate: str
    vehicle_type: str
    status: str = 'active'
    current_lat: Optional[float] = None
    current_lng: Optional[float] = None
    last_ping_at: Optional[datetime] = None

class Supplier(BaseModel):
    id: str = Field(default_factory=lambda: uuid4().hex)
    name: str
    contact_email: str
    status: str = 'active'

class InventoryItem(BaseModel):
    id: str = Field(default_factory=lambda: uuid4().hex)
    product_name: str
    sku: str
    quantity: int = 0
    location: str
    reserved_quantity: int = 0

class WeatherStation(BaseModel):
    id: str = Field(default_factory=lambda: uuid4().hex)
    name: str
    lat: float
    lng: float
    status: str = 'active'

class RoadSegment(BaseModel):
    id: str = Field(default_factory=lambda: uuid4().hex)
    name: str
    lat_start: float
    lng_start: float
    lat_end: float
    lng_end: float
    max_speed_kmh: float

class HazardZone(BaseModel):
    id: str = Field(default_factory=lambda: uuid4().hex)
    name: str
    severity: str
    location: str
    description: str
    active: bool = True

class Alert(BaseModel):
    id: str = Field(default_factory=lambda: uuid4().hex)
    title: str
    severity: str
    message: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    acknowledged: bool = False

class Order(BaseModel):
    id: str = Field(default_factory=lambda: uuid4().hex)
    customer_id: str
    status: str = 'pending'
    total_amount: float
    delivery_address: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

class Delivery(BaseModel):
    id: str = Field(default_factory=lambda: uuid4().hex)
    order_id: str
    vehicle_id: str
    status: str = 'pending'
    current_lat: Optional[float] = None
    current_lng: Optional[float] = None

class AgentTask(BaseModel):
    id: str = Field(default_factory=lambda: uuid4().hex)
    agent_id: str
    task_type: str
    priority: str = 'medium'
    status: str = 'pending'
    data: Optional[Dict[str, Any]] = None

class AgentMessage(BaseModel):
    id: str = Field(default_factory=lambda: uuid4().hex)
    from_agent: str
    to_agent: str
    message_type: str
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class Route(BaseModel):
    id: str = Field(default_factory=lambda: uuid4().hex)
    origin: str
    destination: str
    waypoints: Optional[List[Dict[str, Any]]] = None
    status: str = 'planned'
    distance_km: float
    estimated_duration_min: float

class AuditEvent(BaseModel):
    id: str = Field(default_factory=lambda: uuid4().hex)
    entity_type: str
    entity_id: str
    action: str
    outcome: str = 'success'
    details: Optional[Dict[str, Any]] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
