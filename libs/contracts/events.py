# Event/Message schemas (Pydantic models)
from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional, Literal

class EventBase(BaseModel):
    correlation_id: str = Field(default_factory=lambda __: __import__('uuid').uuid4().hex)
    causation_id: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    source: Literal['simulation', 'live'] = 'simulation'

class WeatherUpdated(EventBase):
    location: str
    temperature: float
    humidity: float
    pressure: Optional[float] = None
    conditions: Optional[str] = None

class HazardChanged(EventBase):
    zone_id: str
    severity: Literal['low', 'medium', 'high', 'critical']
    description: str
    location: str

class VehiclePing(EventBase):
    vehicle_id: str
    lat: float
    lng: float
    speed: Optional[float] = None
    heading: Optional[float] = None
    battery: Optional[float] = None

class VehicleAnomaly(EventBase):
    vehicle_id: str
    anomaly_type: str
    severity: Literal['low', 'medium', 'high', 'critical']
    description: str
    location: str

class InventoryChanged(EventBase):
    item_id: str
    quantity_delta: int
    location: str
    reason: Optional[str] = None

class RouteComputed(EventBase):
    route_id: str
    origin: str
    destination: str
    waypoints: Optional[list] = None
    distance_km: float
    estimated_duration_min: float

class RouteInvalidated(EventBase):
    route_id: str
    reason: str
    affected_vehicles: Optional[list] = None

class OrderCreated(EventBase):
    order_id: str
    customer_id: str
    items: Optional[list] = None
    total_amount: float
    delivery_address: str

class OrderStatusChanged(EventBase):
    order_id: str
    previous_status: str
    new_status: str
    updated_at: datetime

class RiskChanged(EventBase):
    risk_id: str
    resource_type: str
    severity: Literal['low', 'medium', 'high', 'critical']
    value: float
    threshold: float

class AlertCreated(EventBase):
    alert_id: str
    title: str
    severity: Literal['low', 'medium', 'high', 'critical']
    message: str
    affected_entities: Optional[list] = None

class AgentTask(EventBase):
    agent_id: str
    task_type: str
    priority: Literal['low', 'medium', 'high']
    status: Literal['pending', 'running', 'completed', 'failed']
    data: Optional[dict] = None

class AgentMessage(EventBase):
    from_agent: str
    to_agent: str
    message_type: str
    content: str

class RouteEntity(EventBase):
    route_id: str
    origin: str
    destination: str
    waypoints: Optional[list] = None
    status: Literal['planned', 'active', 'completed', 'invalidated'] = 'planned'

class OrderEntity(EventBase):
    order_id: str
    customer_id: str
    status: Literal['pending', 'confirmed', 'shipped', 'delivered', 'cancelled'] = 'pending'
    total_amount: float
    delivery_address: str

class AgentMessageEntity(EventBase):
    from_agent: str
    to_agent: str
    message_type: str
    content: str

class AuditEvent(EventBase):
    entity_type: str
    entity_id: str
    action: str
    outcome: Literal['success', 'failure'] = 'success'
    details: Optional[dict] = None
