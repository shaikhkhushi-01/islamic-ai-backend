from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import init_db
from services.seed_service import seed_data
from services.knowledge_refresh import refresh_core_knowledge

from routes.chat_routes import router as chat_router
from routes.auth_routes import router as auth_router
from routes.admin_routes import router as admin_router
from routes.history_routes import router as history_router
from routes.feedback_routes import router as feedback_router
from routes.backup_routes import router as backup_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    seed_data()
    refresh_core_knowledge()
    yield


app = FastAPI(
    title="Islamic AI API",
    version="2.0.0",
    description="MBZUAI Level Islamic AI Assistant",
    lifespan=lifespan,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
        "https://islamic-ai-frontend.vercel.app",
        "https://islamic-ai-backend-blue.vercel.app",
        "https://islamic-ai-frontend-6idy85miw-shaikhkhushi-01s-projects.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept"],
)


app.include_router(chat_router)
app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(history_router)
app.include_router(feedback_router)
app.include_router(backup_router)


@app.get("/")
def home():
    return {
        "status": "running",
        "project": "Islamic AI Assistant",
        "version": "2.0"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}
