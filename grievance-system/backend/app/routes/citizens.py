from fastapi import APIRouter, HTTPException
from app.database import citizens_collection
from app.schemas import CitizenCreate

router = APIRouter(prefix="/citizens", tags=["Citizens"])


@router.post("/")
def create_citizen(citizen: CitizenCreate):
    existing_citizen = citizens_collection.find_one(
        {"email": citizen.email}
    )

    if existing_citizen:
        raise HTTPException(
            status_code=400,
            detail="Citizen with this email already exists"
        )

    citizen_data = citizen.model_dump()

    result = citizens_collection.insert_one(citizen_data)

    return {
        "message": "Citizen created successfully",
        "id": str(result.inserted_id)
    }