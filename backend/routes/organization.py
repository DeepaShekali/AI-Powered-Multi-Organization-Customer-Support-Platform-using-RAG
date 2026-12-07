
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.database.models import Organization, User
from backend.utils.security import (
    get_db,
    hash_password,
    create_access_token
)

router = APIRouter()


class OrganizationRegister(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    email: EmailStr
    admin_name: str = Field(min_length=2, max_length=100)
    admin_email: EmailStr
    password: str = Field(min_length=8, max_length=128)


@router.post("/register")
def register_organization(
    request: OrganizationRegister,
    db: Session = Depends(get_db)
):
    existing_organization = db.query(Organization).filter(
        Organization.email == request.email
    ).first()

    if existing_organization:
        raise HTTPException(
            status_code=400,
            detail="Organization email already registered"
        )

    existing_user = db.query(User).filter(
        User.email == request.admin_email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Admin email already registered"
        )

    try:
        new_organization = Organization(
            name=request.name,
            email=request.email
        )

        db.add(new_organization)
        db.flush()

        new_admin = User(
            name=request.admin_name,
            email=request.admin_email,
            password=hash_password(request.password),
            organization_id=new_organization.id,
            role="admin"
        )

        db.add(new_admin)
        db.commit()

        db.refresh(new_organization)
        db.refresh(new_admin)

        token = create_access_token(new_admin.id)

        return {
            "message": "Organization registered successfully",
            "organization_id": new_organization.id,
            "user_id": new_admin.id,
            "role": new_admin.role,
            "access_token": token,
            "token_type": "bearer"
        }

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Organization or admin email already exists"
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Organization registration failed"
        )


# Public API: list organizations customers can select
@router.get("/public")
def get_public_organizations(
    db: Session = Depends(get_db)
):
    organizations = db.query(Organization).order_by(
        Organization.name.asc()
    ).all()

    return {
        "organizations": [
            {
                "id": organization.id,
                "name": organization.name
            }
            for organization in organizations
        ]
    }
