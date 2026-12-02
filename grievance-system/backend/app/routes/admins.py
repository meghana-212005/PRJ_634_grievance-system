from fastapi import APIRouter, HTTPException
from app.database import admins_collection
from app.schemas import AdminCreate

router = APIRouter(prefix="/admins", tags=["Admins"])


@router.post("/")
def create_admin(admin: AdminCreate):
    existing_admin = admins_collection.find_one(
        {"email": admin.email}
    )

    if existing_admin:
        raise HTTPException(
            status_code=400,
            detail="Admin with this email already exists"
        )

    admin_data = admin.model_dump()

    result = admins_collection.insert_one(admin_data)

    return {
        "message": "Admin created successfully",
        "id": str(result.inserted_id)
    }