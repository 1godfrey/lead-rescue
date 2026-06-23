import re
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password, create_access_token
from app.db.session import get_db
from app.db.models.user import User
from app.db.models.business import Business
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserOut
from app.api.deps import get_current_user

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
def login(req: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == req.email).first()
    if not user or not verify_password(req.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    token = create_access_token(str(user.id))
    return TokenResponse(access_token=token)


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(req: RegisterRequest, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == req.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")

    business = None
    if req.business_name:
        slug = re.sub(r"[^a-z0-9]+", "-", req.business_name.lower()).strip("-")
        # Ensure slug uniqueness
        base_slug = slug
        n = 1
        while db.query(Business).filter(Business.slug == slug).first():
            slug = f"{base_slug}-{n}"
            n += 1
        business = Business(name=req.business_name, slug=slug, owner_phone="")
        db.add(business)
        db.flush()

    user = User(
        email=req.email,
        password_hash=hash_password(req.password),
        full_name=req.full_name,
        business_id=business.id if business else None,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token(str(user.id))
    return TokenResponse(access_token=token)


@router.get("/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user)):
    return current_user
