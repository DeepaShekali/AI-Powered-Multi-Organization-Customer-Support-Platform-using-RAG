
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.database.models import User
from backend.utils.security import (
    get_db,
    get_current_user,
    require_admin,
    hash_password,
    verify_password,
    create_access_token
)

router = APIRouter()


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class MemberRegister(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


@router.post("/login")
def login_user(
    request: UserLogin,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(
        User.email == request.email
    ).first()

    if not user or not verify_password(
        request.password,
        user.password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    return {
        "message": "Login successful",
        "access_token": create_access_token(user.id),
        "token_type": "bearer",
        "user_id": user.id,
        "organization_id": user.organization_id,
        "role": user.role
    }


@router.post("/members")
def register_member(
    request: MemberRegister,
    current_admin=Depends(require_admin),
    db: Session = Depends(get_db)
):
    existing_user = db.query(User).filter(
        User.email == request.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    new_user = User(
        name=request.name,
        email=request.email,
        password=hash_password(request.password),
        organization_id=current_admin.organization_id,
        role="member"
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Unable to register member"
        )

    return {
        "message": "Member registered successfully",
        "user_id": new_user.id,
        "name": new_user.name,
        "email": new_user.email,
        "organization_id": new_user.organization_id,
        "role": new_user.role
    }


@router.get("/me")
def get_my_profile(
    current_user=Depends(get_current_user)
):
    return {
        "user_id": current_user.id,
        "name": current_user.name,
        "email": current_user.email,
        "organization_id": current_user.organization_id,
        "role": current_user.role
    }
