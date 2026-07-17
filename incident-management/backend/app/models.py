import enum
from datetime import datetime

from sqlalchemy import Column, DateTime, Enum, Integer, String, Text

from .database import Base


class Severity(str, enum.Enum):
    critical = "critical"
    high = "high"
    medium = "medium"
    low = "low"


class Status(str, enum.Enum):
    open = "open"
    investigating = "investigating"
    resolved = "resolved"
    closed = "closed"


class Category(str, enum.Enum):
    infrastructure = "infrastructure"
    network = "network"
    security = "security"
    database = "database"
    application = "application"
    other = "other"


class Incident(Base):
    __tablename__ = "incidents"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False, default="")
    severity = Column(Enum(Severity), nullable=False, default=Severity.medium)
    category = Column(Enum(Category), nullable=False, default=Category.other)
    status = Column(Enum(Status), nullable=False, default=Status.open)
    ai_summary = Column(Text, nullable=True)
    ai_suggested_resolution = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
