from datetime import datetime
from typing import Any
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.models.user import new_uuid, utcnow

JSONType = JSON().with_variant(JSONB(), "postgresql")


class Emergency(Base):
    __tablename__ = "emergencies"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    disaster_type: Mapped[str] = mapped_column(String(40), nullable=False, default="FLOOD")
    severity: Mapped[str] = mapped_column(String(20), nullable=False, default="CRITICAL")
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="ACTIVE")
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    epicenter_lat: Mapped[float] = mapped_column(Float, nullable=False)
    epicenter_lng: Mapped[float] = mapped_column(Float, nullable=False)
    is_simulated: Mapped[bool] = mapped_column(Boolean, default=False)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    affected_zones: Mapped[list["AffectedZone"]] = relationship(
        back_populates="emergency", cascade="all, delete-orphan"
    )
    alerts: Mapped[list["Alert"]] = relationship(back_populates="emergency", cascade="all, delete-orphan")


class AffectedZone(Base):
    __tablename__ = "affected_zones"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    emergency_id: Mapped[str] = mapped_column(ForeignKey("emergencies.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    zone_type: Mapped[str] = mapped_column(String(40), nullable=False, default="FLOODED")
    polygon_geojson: Mapped[dict[str, Any]] = mapped_column(JSONType, nullable=False)
    risk_score: Mapped[int] = mapped_column(Integer, nullable=False, default=85)
    weather_snapshot: Mapped[dict[str, Any]] = mapped_column(JSONType, nullable=False, default=dict)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    emergency: Mapped["Emergency"] = relationship(back_populates="affected_zones")


class Shelter(Base):
    __tablename__ = "shelters"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    address: Mapped[str] = mapped_column(String(250), nullable=False)
    lat: Mapped[float] = mapped_column(Float, nullable=False)
    lng: Mapped[float] = mapped_column(Float, nullable=False)
    capacity_people: Mapped[int] = mapped_column(Integer, nullable=False, default=500)
    current_occupancy: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    contact_name: Mapped[str] = mapped_column(String(120), nullable=False, default="Shelter Lead")
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="OPEN")


class Alert(Base):
    __tablename__ = "alerts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    emergency_id: Mapped[str | None] = mapped_column(
        ForeignKey("emergencies.id", ondelete="SET NULL"), nullable=True
    )
    alert_type: Mapped[str] = mapped_column(String(40), nullable=False, default="WEATHER")
    severity: Mapped[str] = mapped_column(String(20), nullable=False, default="WARNING")
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    is_acknowledged: Mapped[bool] = mapped_column(Boolean, default=False)
    acknowledged_by: Mapped[str | None] = mapped_column(
        ForeignKey("relief_users.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    emergency: Mapped["Emergency | None"] = relationship(back_populates="alerts")
