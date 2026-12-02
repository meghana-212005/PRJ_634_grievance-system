from fastapi import APIRouter, HTTPException
from app.database import grievances_collection
from app.schemas import GrievanceCreate

router = APIRouter(prefix="/grievances", tags=["Grievances"])


@router.post("/")
def create_grievance(grievance: GrievanceCreate):
    grievance_data = grievance.model_dump()

    grievance_data["status"] = "Pending"

    result = grievances_collection.insert_one(grievance_data)

    return {
        "message": "Grievance submitted successfully",
        "id": str(result.inserted_id),
        "status": "Pending"
    }


@router.get("/")
def get_grievances():
    grievances = list(grievances_collection.find())

    for grievance in grievances:
        grievance["_id"] = str(grievance["_id"])

    return grievances