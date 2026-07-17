from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..ai_service import get_ai_service
from ..database import get_db
from ..models import Incident
from ..schemas import AIAnalysis, IncidentCreate, IncidentOut, IncidentUpdate, TextIn

router = APIRouter(prefix="/api/incidents", tags=["incidents"])


@router.get("", response_model=list[IncidentOut])
def list_incidents(db: Session = Depends(get_db)):
    return db.query(Incident).order_by(Incident.created_at.desc()).all()


@router.get("/{incident_id}", response_model=IncidentOut)
def get_incident(incident_id: int, db: Session = Depends(get_db)):
    incident = db.get(Incident, incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    return incident


@router.post("", response_model=IncidentOut, status_code=201)
def create_incident(payload: IncidentCreate, db: Session = Depends(get_db)):
    ai = get_ai_service()
    analysis = ai.analyze(payload.title, payload.description)

    incident = Incident(
        title=payload.title,
        description=payload.description,
        severity=payload.severity or analysis.severity,
        category=payload.category or analysis.category,
        ai_summary=analysis.summary,
        ai_suggested_resolution=analysis.suggested_resolution,
    )
    db.add(incident)
    db.commit()
    db.refresh(incident)
    return incident


@router.put("/{incident_id}", response_model=IncidentOut)
def update_incident(incident_id: int, payload: IncidentUpdate, db: Session = Depends(get_db)):
    incident = db.get(Incident, incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(incident, field, value)
    db.commit()
    db.refresh(incident)
    return incident


@router.delete("/{incident_id}", status_code=204)
def delete_incident(incident_id: int, db: Session = Depends(get_db)):
    incident = db.get(Incident, incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    db.delete(incident)
    db.commit()


@router.post("/{incident_id}/reanalyze", response_model=IncidentOut)
def reanalyze_incident(incident_id: int, db: Session = Depends(get_db)):
    incident = db.get(Incident, incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    analysis = get_ai_service().analyze(incident.title, incident.description)
    incident.severity = analysis.severity
    incident.category = analysis.category
    incident.ai_summary = analysis.summary
    incident.ai_suggested_resolution = analysis.suggested_resolution
    db.commit()
    db.refresh(incident)
    return incident
