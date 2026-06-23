from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from datetime import datetime, timezone
from typing import Optional
import uuid

from app.db.session import get_db
from app.db.models.user import User
from app.db.models.lead import Lead
from app.schemas.lead import LeadOut, LeadPatch, LeadCreate
from app.schemas.message import MessageOut
from app.schemas.call import CallOut
from app.api.deps import get_current_user

router = APIRouter(prefix="/leads", tags=["leads"])


@router.get("", response_model=list[LeadOut])
def list_leads(
    status: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(Lead).filter(Lead.business_id == current_user.business_id)
    if status:
        q = q.filter(Lead.status == status)
    if search:
        q = q.filter(Lead.primary_phone.ilike(f"%{search}%") | Lead.name.ilike(f"%{search}%"))
    return q.order_by(Lead.created_at.desc()).all()


@router.get("/{lead_id}", response_model=LeadOut)
def get_lead(
    lead_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    lead = (
        db.query(Lead)
        .options(joinedload(Lead.messages), joinedload(Lead.calls), joinedload(Lead.ai_runs))
        .filter(Lead.id == lead_id, Lead.business_id == current_user.business_id)
        .first()
    )
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return lead


@router.get("/{lead_id}/messages", response_model=list[MessageOut])
def get_lead_messages(
    lead_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    lead = db.query(Lead).filter(Lead.id == lead_id, Lead.business_id == current_user.business_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return lead.messages


@router.get("/{lead_id}/calls", response_model=list[CallOut])
def get_lead_calls(
    lead_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    lead = db.query(Lead).filter(Lead.id == lead_id, Lead.business_id == current_user.business_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return lead.calls


@router.patch("/{lead_id}", response_model=LeadOut)
def patch_lead(
    lead_id: uuid.UUID,
    payload: LeadPatch,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    lead = db.query(Lead).filter(Lead.id == lead_id, Lead.business_id == current_user.business_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    for field, value in payload.model_dump(exclude_none=True).items():
        setattr(lead, field, value)
    lead.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(lead)
    return lead


@router.post("/manual", response_model=LeadOut, status_code=201)
def create_manual_lead(
    payload: LeadCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not current_user.business_id:
        raise HTTPException(status_code=400, detail="No business on this account")
    lead = Lead(business_id=current_user.business_id, **payload.model_dump())
    db.add(lead)
    db.commit()
    db.refresh(lead)
    return lead
