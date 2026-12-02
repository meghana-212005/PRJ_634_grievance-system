import hashlib, json
from datetime import datetime, timezone
from app.database import db

chain = db["blockchain"]
GENESIS = "0" * 64


def _hash(index, grievance_id, action, data, timestamp, prev_hash):
    payload = json.dumps(
        {"i": index, "g": grievance_id, "a": action, "d": data, "t": timestamp, "p": prev_hash},
        sort_keys=True,
    )
    return hashlib.sha256(payload.encode()).hexdigest()


def add_block(grievance_id: str, action: str, data: dict) -> str:
    last = chain.find_one(sort=[("index", -1)])
    index = last["index"] + 1 if last else 0
    prev_hash = last["hash"] if last else GENESIS
    timestamp = datetime.now(timezone.utc).isoformat()
    h = _hash(index, grievance_id, action, data, timestamp, prev_hash)
    chain.insert_one({
        "index": index, "grievance_id": grievance_id, "action": action,
        "data": data, "timestamp": timestamp, "prev_hash": prev_hash, "hash": h,
    })
    return h


def verify_chain() -> dict:
    prev = GENESIS
    count = 0
    for b in chain.find().sort("index", 1):
        expected = _hash(b["index"], b["grievance_id"], b["action"], b["data"], b["timestamp"], b["prev_hash"])
        if b["prev_hash"] != prev or b["hash"] != expected:
            return {"valid": False, "broken_at": b["index"], "blocks": count}
        prev = b["hash"]
        count += 1
    return {"valid": True, "blocks": count}


def get_blocks(grievance_id: str) -> list:
    return list(chain.find({"grievance_id": grievance_id}, {"_id": 0}).sort("index", 1))