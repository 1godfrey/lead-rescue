from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import uuid

from app.db.session import get_db
from app.db.models.user import User
from app.db.models.call import Call
from app.schemas.call import CallOut
from app.api.deps import get_current_user

router = APIRouter(prefix="/calls", tags=["calls"])


@router.get("", response_model=list[CallOut])
def list_calls(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(Call)
        .filter(Call.business_id == current_user.business_id)
        .order_by(Call.created_at.desc())
        .limit(100)
        .all()
    )


@router.get("/{call_id}", response_model=CallOut)
def get_call(
    call_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    call = (
        db.query(Call)
        .filter(Call.id == call_id, Call.business_id == current_user.business_id)
        .first()
    )
    if not call:
        raise HTTPException(status_code=404, detail="Call not found")
    return call
