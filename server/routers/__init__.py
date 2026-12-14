from server.routers.auth import router as auth_router
from server.routers.doctor import router as doctor_router
from server.routers.patient import router as patient_router

__all__ = ["auth_router", "doctor_router", "patient_router"]
