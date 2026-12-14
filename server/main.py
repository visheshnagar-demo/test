import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from server.config import settings
from server.database import SessionLocal, init_db, seed_data
from server.routers.auth import router as auth_router
from server.routers.doctor import router as doctor_router
from server.routers.patient import router as patient_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager to initialize database and seed default accounts."""
    init_db()
    db = SessionLocal()
    try:
        seed_data(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Hospital Management System API with Doctor and Patient Role-Based Authentication",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS Middleware for full-stack integration
allowed_origins_list = [
    origin.strip()
    for origin in os.getenv("ALLOWED_ORIGINS", settings.ALLOWED_ORIGINS).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API Routers
app.include_router(auth_router)
app.include_router(doctor_router)
app.include_router(patient_router)


@app.get("/health", tags=["Health"])
@app.get("/api/v1/health", tags=["Health"])
def health_check():
    """Health check endpoint for container probes and monitoring."""
    return {
        "status": "healthy",
        "service": "hospital-management-api",
        "version": "1.0.0",
    }
