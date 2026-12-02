from pydantic import BaseModel, EmailStr
from typing import Optional


class CitizenCreate(BaseModel):
    name: str
    email: EmailStr
    password: str


class AdminCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    department: str


class GrievanceCreate(BaseModel):
    citizen_email: EmailStr
    title: str
    description: str
    department: str
    location: Optional[str] = None