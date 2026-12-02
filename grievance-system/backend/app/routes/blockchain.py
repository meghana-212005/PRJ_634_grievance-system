from fastapi import APIRouter
from app.services.blockchain_services import verify_chain, get_blocks

router = APIRouter(prefix="/blockchain", tags=["Blockchain"])


@router.get("/verify")
def verify():
    return verify_chain()


@router.get("/{grievance_id}")
def grievance_history(grievance_id: str):
    return get_blocks(grievance_id)
