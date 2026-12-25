from datetime import datetime
import uuid
from typing import Any
from enum import Enum

from sqlalchemy import JSON, ForeignKey, String, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

def new_id() -> str:
    return str(uuid.uuid4())

class Base(DeclarativeBase):
    type_annotation_map = {dict[str, Any]: JSON, list[Any]: JSON}

class Status(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    FAILED = "failed"
    COMPLETED = "completed"

class Item(Base):
    __tablename__ = "items"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    name: Mapped[str] = mapped_column(String(100))
    description: Mapped[str | None] = mapped_column(String(500))
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())

class Garment(Base):
    __tablename__ = "garments"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    origin: Mapped[str] = mapped_column(String(200))  # url | screenshot | manual
    garment_type: Mapped[str | None] = mapped_column(String(50))
    name: Mapped[str | None] = mapped_column(String(100))
    sizes: Mapped[dict[str, Any]] = mapped_column(default=dict)
    fabric: Mapped[dict[str, Any]] = mapped_column(default=dict)
    tables: Mapped[list[Any]] = mapped_column(default=list)
    status: Mapped[Status] = mapped_column(String(20), default=Status.PENDING)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())

class Body(Base):
    __tablename__ = "bodies"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    preset_id: Mapped[str] = mapped_column(String(20))
    measurements: Mapped[dict[str, Any]] = mapped_column(default=dict)
    achieved: Mapped[dict[str, Any] | None] = mapped_column(default=None)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())

class Fit(Base):
    __tablename__ = "fits"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    garment_id: Mapped[str] = mapped_column(ForeignKey("garments.id", ondelete="CASCADE"), index=True)
    body_id: Mapped[str] = mapped_column(ForeignKey("bodies.id", ondelete="CASCADE"), index=True)
    size: Mapped[str] = mapped_column(String(1))
    ease: Mapped[dict[str, Any]] = mapped_column(default=dict)
    status: Mapped[Status] = mapped_column(String(20), default=Status.PENDING)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())