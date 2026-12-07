
from fastapi import FastAPI

from backend.routes.auth import router as auth_router
from backend.routes.organization import router as organization_router
from backend.routes.documents import router as documents_router
from backend.routes.chat import router as chat_router

from backend.database.connection import engine, Base
from backend.database import models


# Create FastAPI application
app = FastAPI()


# Create database tables
Base.metadata.create_all(bind=engine)


# Register API routers
app.include_router(auth_router, prefix="/auth")
app.include_router(organization_router, prefix="/organizations")
app.include_router(documents_router, prefix="/documents")
app.include_router(chat_router, prefix="/chat")


@app.get("/")
def home():
    return {
        "message": "AI Customer Support Platform is running"
    }
