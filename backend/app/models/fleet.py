from sqlalchemy import Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.models.user import new_uuid


class Driver(Base):
    __tablename__ = "drivers"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    phone: Mapped[str] = mapped_column(String(40), nullable=False)
    license_number: Mapped[str] = mapped_column(String(60), nullable=False)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="ON_DUTY")
    experience_years: Mapped[int] = mapped_column(Integer, nullable=False, default=5)

    vehicle: Mapped["Vehicle | None"] = relationship(back_populates="driver")


class Vehicle(Base):
    __tablename__ = "vehicles"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    callsign: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    vehicle_type: Mapped[str] = mapped_column(String(40), nullable=False, default="HEAVY_TRUCK")
    driver_id: Mapped[str | None] = mapped_column(
        ForeignKey("drivers.id", ondelete="SET NULL"), nullable=True
    )
    capacity_kg: Mapped[int] = mapped_column(Integer, nullable=False, default=4000)
    current_lat: Mapped[float] = mapped_column(Float, nullable=False)
    current_lng: Mapped[float] = mapped_column(Float, nullable=False)
    heading: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    speed_kmh: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    fuel_pct: Mapped[int] = mapped_column(Integer, nullable=False, default=95)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="AVAILABLE")

    driver: Mapped["Driver | None"] = relationship(back_populates="vehicle")
