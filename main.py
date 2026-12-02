from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import init_db
from services.seed_service import seed_data

from routes.chat_routes import router as chat_router
from routes.auth_routes import router as auth_router
from routes.admin_routes import router as admin_router
from routes.history_routes import router as history_router
from routes.feedback_routes import router as feedback_router


app = FastAPI(
    title="Islamic AI API",
    version="2.0.0",
    description="MBZUAI Level Islamic AI Assistant"
)


# =========================
# CORS
# =========================

app.add_middleware(
    CORSMiddleware,

    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",

        # Add your real frontend URL here after deployment
        "https://islamic-ai-frontend.vercel.app",
        # Temporary preview origin used to verify the restored login page
        "https://islamic-ai-frontend-6idy85miw-shaikhkhushi-01s-projects.vercel.app",
    ],

    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================
# Routers
# =========================

app.include_router(chat_router)
app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(history_router)
app.include_router(feedback_router)


# =========================
# Startup
# =========================

@app.on_event("startup")
def startup():

    init_db()

    seed_data()


# =========================
# Root
# =========================

@app.get("/")
def home():

    return {
        "status": "running",
        "project": "Islamic AI Assistant",
        "version": "2.0"
    }


# =========================
# Health Check
# =========================

@app.get("/health")
def health():

    return {
        "status": "healthy"
    }
