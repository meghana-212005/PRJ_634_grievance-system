from fastapi import APIRouter, HTTPException, Query, BackgroundTasks
from pydantic import BaseModel
from bson import ObjectId
from typing import Optional
from app.database import grievances_collection, citizens_collection
from app.services.nlp_service import classify_text
from app.services.blockchain_services import add_block

router = APIRouter(tags=["Grievance API"])


class GrievanceRequest(BaseModel):
    text: str
    citizen_id: str


class StatusUpdate(BaseModel):
    status: str


def process_grievance(grievance_id: str, text: str):
    """Background task (the queue): classify the grievance, save the
    result, then log a CLASSIFIED block. Runs after the response is sent."""
    try:
        classification = classify_text(text)
    except Exception:
        classification = {"category": "Other", "urgency": "Medium"}

    block_hash = add_block(
        grievance_id,
        "CLASSIFIED",
        {
            "category": classification["category"],
            "urgency": classification["urgency"],
        },
    )

    grievances_collection.update_one(
        {"_id": ObjectId(grievance_id)},
        {"$set": {
            "category": classification["category"],
            "urgency": classification["urgency"],
            "blockchain_hash": block_hash,
        }},
    )


@router.post("/submit-grievance")
def submit_grievance(
    grievance: GrievanceRequest,
    background_tasks: BackgroundTasks
):

    if not ObjectId.is_valid(grievance.citizen_id):
        raise HTTPException(status_code=400, detail="Invalid citizen ID")

    citizen = citizens_collection.find_one(
        {"_id": ObjectId(grievance.citizen_id)}
    )
    if not citizen:
        raise HTTPException(status_code=404, detail="Citizen not found")

    grievance_data = {
        "citizen_id": ObjectId(grievance.citizen_id),
        "text": grievance.text,
        "status": "Pending",
        "category": None,
        "urgency": None,
        "blockchain_hash": None
    }

    result = grievances_collection.insert_one(grievance_data)
    grievance_id = str(result.inserted_id)

    # Log the submission immediately (fast: just hashing)
    block_hash = add_block(
        grievance_id,
        "SUBMITTED",
        {"citizen_id": grievance.citizen_id, "status": "Pending"},
    )
    grievances_collection.update_one(
        {"_id": result.inserted_id},
        {"$set": {"blockchain_hash": block_hash}}
    )

    # Queue the slow NLP work so the citizen gets an instant response
    background_tasks.add_task(process_grievance, grievance_id, grievance.text)

    return {
        "message": "Grievance submitted successfully",
        "grievance_id": grievance_id,
        "status": "Pending",
        "blockchain_hash": block_hash
    }


@router.get("/my-grievances")
def get_my_grievances(citizen_id: str):

    if not ObjectId.is_valid(citizen_id):
        raise HTTPException(status_code=400, detail="Invalid citizen ID")

    grievances = list(
        grievances_collection.find({"citizen_id": ObjectId(citizen_id)})
    )

    for grievance in grievances:
        grievance["_id"] = str(grievance["_id"])
        if "citizen_id" in grievance:
            grievance["citizen_id"] = str(grievance["citizen_id"])

    return grievances


@router.get("/all-grievances")
def get_all_grievances(department: Optional[str] = Query(default=None)):

    query = {}
    if department:
        # Department admins only see grievances classified into their
        # own category. Super-admins (no department param) see everything.
        query["category"] = department

    grievances = list(grievances_collection.find(query))

    for grievance in grievances:
        grievance["_id"] = str(grievance["_id"])
        if "citizen_id" in grievance:
            grievance["citizen_id"] = str(grievance["citizen_id"])

    return grievances


@router.patch("/grievance/{grievance_id}/status")
def update_grievance_status(grievance_id: str, status_update: StatusUpdate):

    if not ObjectId.is_valid(grievance_id):
        raise HTTPException(status_code=400, detail="Invalid grievance ID")

    allowed_statuses = ["Pending", "In Progress", "Resolved"]
    if status_update.status not in allowed_statuses:
        raise HTTPException(status_code=400, detail="Invalid status")

    result = grievances_collection.update_one(
        {"_id": ObjectId(grievance_id)},
        {"$set": {"status": status_update.status}}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Grievance not found")

    block_hash = add_block(
        grievance_id,
        "STATUS_UPDATED",
        {"status": status_update.status},
    )

    return {
        "message": "Grievance status updated successfully",
        "grievance_id": grievance_id,
        "status": status_update.status,
        "blockchain_hash": block_hash
    }