from sqlalchemy import String, Integer, Boolean, DateTime, Text, Float
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime, timezone
from .database import Base
class User(Base):
    __tablename__ = 'users'
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(200), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(30), default='analyst')
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
class VASP(Base):
    __tablename__ = 'vasps'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(180), index=True)
    legal_name: Mapped[str] = mapped_column(String(220), default='')
    country: Mapped[str] = mapped_column(String(100), index=True)
    jurisdiction: Mapped[str] = mapped_column(String(100), default='')
    website: Mapped[str] = mapped_column(String(300), default='')
    service_type: Mapped[str] = mapped_column(String(100), default='Exchange')
    registration_status: Mapped[str] = mapped_column(String(80), default='Unknown')
    regulator: Mapped[str] = mapped_column(String(180), default='')
    license_number: Mapped[str] = mapped_column(String(120), default='')
    risk_level: Mapped[str] = mapped_column(String(20), default='Medium', index=True)
    risk_score: Mapped[int] = mapped_column(Integer, default=50)
    sanctions_exposure: Mapped[bool] = mapped_column(Boolean, default=False)
    adverse_media: Mapped[bool] = mapped_column(Boolean, default=False)
    transparency_score: Mapped[int] = mapped_column(Integer, default=50)
    notes: Mapped[str] = mapped_column(Text, default='')
    source_notes: Mapped[str] = mapped_column(Text, default='')
    last_reviewed: Mapped[str] = mapped_column(String(20), default='')
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
