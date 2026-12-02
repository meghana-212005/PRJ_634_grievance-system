from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr
from passlib.context import CryptContext
from jose import jwt
from app.database import citizens_collection, admins_collection
import os

router = APIRouter(prefix="/login", tags=["Authentication"])

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

JWT_SECRET = os.getenv("JWT_SECRET", "temporary-secret-key")
ALGORITHM = "HS256"


class RegisterCitizen(BaseModel):
    name: str
    email: EmailStr
    password: str


class RegisterAdmin(BaseModel):
    name: str
    email: EmailStr
    password: str
    department: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


def create_token(user_id, role):
    payload = {
        "user_id": str(user_id),
        "role": role
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=ALGORITHM)


@router.post("/register/citizen")
def register_citizen(citizen: RegisterCitizen):

    existing = citizens_collection.find_one({"email": citizen.email})

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Citizen with this email already exists"
        )

    hashed_password = pwd_context.hash(citizen.password)

    citizen_data = {
        "name": citizen.name,
        "email": citizen.email,
        "password": hashed_password
    }

    result = citizens_collection.insert_one(citizen_data)

    return {
        "message": "Citizen registered successfully",
        "id": str(result.inserted_id)
    }


@router.post("/register/admin")
def register_admin(admin: RegisterAdmin):

    existing = admins_collection.find_one({"email": admin.email})

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Admin with this email already exists"
        )

    hashed_password = pwd_context.hash(admin.password)

    admin_data = {
        "name": admin.name,
        "email": admin.email,
        "password": hashed_password,
        "department": admin.department
    }

    result = admins_collection.insert_one(admin_data)

    return {
        "message": "Admin registered successfully",
        "id": str(result.inserted_id)
    }


@router.post("/citizen")
def login_citizen(login: LoginRequest):

    citizen = citizens_collection.find_one({"email": login.email})

    if not citizen:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not pwd_context.verify(login.password, citizen["password"]):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    token = create_token(citizen["_id"], "citizen")

    return {
        "access_token": token,
        "token_type": "bearer",
        "user_id": str(citizen["_id"]),
        "role": "citizen"
    }


@router.post("/admin")
def login_admin(login: LoginRequest):

    admin = admins_collection.find_one({"email": login.email})

    if not admin:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not pwd_context.verify(login.password, admin["password"]):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    token = create_token(admin["_id"], "admin")

    return {
        "access_token": token,
        "token_type": "bearer",
        "user_id": str(admin["_id"]),
        "role": "admin"
    }