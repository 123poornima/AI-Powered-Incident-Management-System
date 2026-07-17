from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from .models import Category, Severity, Status


class IncidentBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: str = ""


class IncidentCreate(IncidentBase):
    # Optional overrides. If omitted, the AI service fills them in.
    severity: Optional[Severity] = None
    category: Optional[Category] = None


class IncidentUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    severity: Optional[Severity] = None
    category: Optional[Category] = None
    status: Optional[Status] = None


class IncidentOut(IncidentBase):
    id: int
    severity: Severity
    category: Category
    status: Status
    ai_summary: Optional[str] = None
    ai_suggested_resolution: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class AIAnalysis(BaseModel):
    severity: Severity
    category: Category
    summary: str
    suggested_resolution: str


class TextIn(BaseModel):
    title: str = ""
    description: str = ""
