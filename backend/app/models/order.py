from datetime import datetime
from typing import Any
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.models.emergency import JSONType
from app.models.user import new_uuid, utcnow


class ReliefRequest(Base):
    __tablename__ = "relief_requests"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    emergency_id: Mapped[str] = mapped_column(ForeignKey("emergencies.id", ondelete="CASCADE"), nullable=False)
    shelter_id: Mapped[str] = mapped_column(ForeignKey("shelters.id", ondelete="CASCADE"), nullable=False)
    created_by: Mapped[str | None] = mapped_column(
        ForeignKey("relief_users.id", ondelete="SET NULL"), nullable=True
    )
    requested_items: Mapped[list[dict[str, Any]]] = mapped_column(JSONType, nullable=False, default=list)
    urgency: Mapped[str] = mapped_column(String(20), nullable=False, default="HIGH")
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="OPEN")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Route(Base):
    __tablename__ = "routes"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    origin_lat: Mapped[float] = mapped_column(Float, nullable=False)
    origin_lng: Mapped[float] = mapped_column(Float, nullable=False)
    dest_lat: Mapped[float] = mapped_column(Float, nullable=False)
    dest_lng: Mapped[float] = mapped_column(Float, nullable=False)
    polyline_geojson: Mapped[dict[str, Any]] = mapped_column(JSONType, nullable=False)
    blocked_polyline_geojson: Mapped[dict[str, Any] | None] = mapped_column(JSONType, nullable=True)
    distance_km: Mapped[float] = mapped_column(Float, nullable=False)
    duration_min: Mapped[float] = mapped_column(Float, nullable=False)
    avoided_zone_ids: Mapped[list[str]] = mapped_column(JSONType, nullable=False, default=list)
    detour_km: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    is_safe: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    order_code: Mapped[str] = mapped_column(String(40), unique=True, nullable=False)
    request_id: Mapped[str] = mapped_column(ForeignKey("relief_requests.id", ondelete="CASCADE"), nullable=False)
    emergency_id: Mapped[str] = mapped_column(ForeignKey("emergencies.id", ondelete="CASCADE"), nullable=False)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="PENDING")
    requires_approval: Mapped[bool] = mapped_column(Boolean, default=True)
    approved_by: Mapped[str | None] = mapped_column(String(120), nullable=True)
    ai_rationale: Mapped[str] = mapped_column(Text, nullable=False, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    delivered_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    deliveries: Mapped[list["Delivery"]] = relationship(
        back_populates="order", cascade="all, delete-orphan"
    )


class Delivery(Base):
    __tablename__ = "deliveries"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    order_id: Mapped[str] = mapped_column(ForeignKey("orders.id", ondelete="CASCADE"), nullable=False)
    supplier_id: Mapped[str] = mapped_column(ForeignKey("suppliers.id", ondelete="CASCADE"), nullable=False)
    vehicle_id: Mapped[str] = mapped_column(ForeignKey("vehicles.id", ondelete="CASCADE"), nullable=False)
    route_id: Mapped[str] = mapped_column(ForeignKey("routes.id", ondelete="CASCADE"), nullable=False)
    allocated_items: Mapped[list[dict[str, Any]]] = mapped_column(JSONType, nullable=False, default=list)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="SCHEDULED")
    progress_pct: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    eta_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=15)
    dispatched_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    order: Mapped["Order"] = relationship(back_populates="deliveries")
