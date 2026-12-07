
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.services.chatbot import get_answer
from backend.utils.security import get_current_user, get_db
from backend.database.models import ChatHistory, Organization

router = APIRouter()


class ChatRequest(BaseModel):
    question: str = Field(min_length=2, max_length=2000)


class PublicChatRequest(BaseModel):
    organization_id: int = Field(gt=0)
    question: str = Field(min_length=2, max_length=2000)


@router.post("/")
def chat(
    request: ChatRequest,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        result = get_answer(
            question=request.question,
            organization_id=str(current_user.organization_id)
        )

        new_chat = ChatHistory(
            user_id=current_user.id,
            organization_id=current_user.organization_id,
            question=request.question,
            answer=result["answer"]
        )

        db.add(new_chat)
        db.commit()
        db.refresh(new_chat)

        return {
            "chat_id": new_chat.id,
            "question": request.question,
            "answer": result["answer"],
            "sources": result["sources"],
            "created_at": new_chat.created_at
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to process your question"
        )


@router.post("/public")
def public_chat(
    request: PublicChatRequest,
    db: Session = Depends(get_db)
):
    organization = db.query(Organization).filter(
        Organization.id == request.organization_id
    ).first()

    if not organization:
        raise HTTPException(
            status_code=404,
            detail="Organization not found"
        )

    try:
        result = get_answer(
            question=request.question,
            organization_id=str(organization.id)
        )

        return {
            "organization": organization.name,
            "question": request.question,
            "answer": result["answer"],
            "sources": result["sources"]
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to process your question"
        )


@router.get("/history")
def get_chat_history(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    chats = db.query(ChatHistory).filter(
        ChatHistory.user_id == current_user.id,
        ChatHistory.organization_id == current_user.organization_id
    ).order_by(
        ChatHistory.created_at.desc()
    ).limit(50).all()

    return {
        "total_chats": len(chats),
        "history": [
            {
                "chat_id": chat.id,
                "question": chat.question,
                "answer": chat.answer,
                "created_at": chat.created_at
            }
            for chat in chats
        ]
    }
