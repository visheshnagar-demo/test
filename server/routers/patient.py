from fastapi import APIRouter, Depends

from server.dependencies.auth import require_patient
from server.models.user import User
from server.schemas.user import UserResponse

router = APIRouter(prefix="/api/v1/patient", tags=["Patient Portal"])


@router.get(
    "/dashboard",
    summary="Patient Dashboard Overview",
)
def get_patient_dashboard(current_user: User = Depends(require_patient)):
    """Return patient health overview, next appointments, and prescriptions."""
    return {
        "patient": UserResponse.model_validate(current_user),
        "summary": {
            "assigned_doctor": "Dr. Sarah Johnson",
            "upcoming_appointment": "2026-12-20 at 10:00 AM",
            "active_prescriptions_count": 2,
            "recent_test_results_count": 1,
        },
        "records": [
            {
                "id": "rec-001",
                "date": "2026-11-15",
                "doctor": "Dr. Sarah Johnson",
                "diagnosis": "Routine Annual Checkup",
                "status": "normal",
            },
            {
                "id": "rec-002",
                "date": "2026-10-02",
                "doctor": "Dr. John Smith",
                "diagnosis": "Seasonal Allergy Management",
                "status": "resolved",
            },
        ],
    }


@router.get(
    "/records",
    summary="Patient Medical Records",
)
def get_patient_records(current_user: User = Depends(require_patient)):
    """Return detailed medical history for the authenticated patient."""
    return {
        "patient_id": current_user.id,
        "patient_name": current_user.name,
        "medical_history": [
            {
                "record_id": "MR-2026-881",
                "category": "Cardiology",
                "date": "2026-11-15",
                "notes": "Blood pressure 120/80 mmHg. Heart rate regular.",
                "doctor": "Dr. Sarah Johnson",
            }
        ],
    }
