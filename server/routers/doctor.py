from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from server.database import get_db
from server.dependencies.auth import require_doctor
from server.models.user import User
from server.schemas.user import UserResponse

router = APIRouter(prefix="/api/v1/doctor", tags=["Doctor Portal"])


@router.get(
    "/dashboard",
    summary="Doctor Dashboard Overview",
)
def get_doctor_dashboard(current_user: User = Depends(require_doctor)):
    """Return dashboard metrics, profile overview, and upcoming schedule for doctor."""
    return {
        "doctor": UserResponse.model_validate(current_user),
        "metrics": {
            "active_patients_count": 24,
            "today_appointments_count": 8,
            "pending_consultations_count": 3,
            "completed_appointments_count": 142,
        },
        "upcoming_appointments": [
            {
                "id": "apt-101",
                "patient_name": "Test Patient",
                "time": "09:30 AM",
                "type": "General Follow-up",
                "status": "confirmed",
            },
            {
                "id": "apt-102",
                "patient_name": "Alice Walker",
                "time": "11:00 AM",
                "type": "Cardiology Consultation",
                "status": "scheduled",
            },
        ],
    }


@router.get(
    "/patients",
    response_model=List[UserResponse],
    summary="List Registered Patients",
)
def list_patients(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_doctor),
):
    """Retrieve all registered patients for clinical reviews."""
    patients = db.query(User).filter(User.role == "patient").all()
    return [UserResponse.model_validate(p) for p in patients]
