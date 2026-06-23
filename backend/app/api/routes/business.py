from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timezone

from app.db.session import get_db
from app.db.models.user import User
from app.db.models.business import Business
from app.schemas.business import BusinessOut, BusinessUpdate
from app.api.deps import get_current_user

router = APIRouter(prefix="/business", tags=["business"])


def _get_business(current_user: User, db: Session) -> Business:
    if not current_user.business_id:
        raise HTTPException(status_code=404, detail="No business associated with this account")
    business = db.query(Business).filter(Business.id == current_user.business_id).first()
    if not business:
        raise HTTPException(status_code=404, detail="Business not found")
    return business


@router.get("", response_model=BusinessOut)
def get_business(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return _get_business(current_user, db)


@router.put("", response_model=BusinessOut)
def update_business(
    payload: BusinessUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    business = _get_business(current_user, db)
    for field, value in payload.model_dump(exclude_none=True).items():
        setattr(business, field, value)
    business.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(business)
    return business
