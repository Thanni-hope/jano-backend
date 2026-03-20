from fastapi import FastAPI, HTTPException
from pymongo import MongoClient
from datetime import datetime
from collections import defaultdict

app = FastAPI()

# Mongo setup
client = MongoClient("mongodb://localhost:27017/")
db = client["med_db"]
snapshots_col = db["snapshots"]
conflicts_col = db["conflicts"]


# --------- Helpers ---------

def normalize_medications(meds):
    normalized = []
    for m in meds:
        try:
            normalized.append({
                "name": m["name"].strip().lower(),
                "dose": m.get("dose", "").strip().lower(),
                "status": m.get("status", "active").strip().lower()
            })
        except:
            continue
    return normalized


def detect_conflicts(patient_id, clinic_id, new_meds, source):
    # get previous snapshots
    prev_snapshots = list(snapshots_col.find({"patient_id": patient_id}))

    prev_meds = []
    for snap in prev_snapshots:
        for m in snap["medications"]:
            prev_meds.append({
                "name": m["name"],
                "dose": m["dose"],
                "status": m["status"],
                "source": snap["source"]
            })

    conflicts = []

    for new_med in new_meds:
        for old_med in prev_meds:
            if new_med["name"] == old_med["name"]:

                # dose conflict
                if new_med["dose"] != old_med["dose"]:
                    conflicts.append({
                        "patient_id": patient_id,
                        "clinic_id": clinic_id,
                        "drug_name": new_med["name"],
                        "conflict_type": "dose_mismatch",
                        "sources": [source, old_med["source"]],
                        "resolved": False,
                        "created_at": datetime.utcnow()
                    })

                # active vs stopped
                if new_med["status"] != old_med["status"]:
                    conflicts.append({
                        "patient_id": patient_id,
                        "clinic_id": clinic_id,
                        "drug_name": new_med["name"],
                        "conflict_type": "status_conflict",
                        "sources": [source, old_med["source"]],
                        "resolved": False,
                        "created_at": datetime.utcnow()
                    })

    return conflicts


# --------- Routes ---------

@app.post("/ingest")
def ingest(data: dict):
    required_fields = ["patient_id", "clinic_id", "source", "medications"]

    for field in required_fields:
        if field not in data:
            raise HTTPException(status_code=400, detail=f"Missing field: {field}")

    patient_id = data["patient_id"]
    clinic_id = data["clinic_id"]
    source = data["source"]

    meds = normalize_medications(data["medications"])

    snapshot = {
        "patient_id": patient_id,
        "clinic_id": clinic_id,
        "source": source,
        "medications": meds,
        "timestamp": datetime.utcnow()
    }

    snapshots_col.insert_one(snapshot)

    conflicts = detect_conflicts(patient_id, clinic_id, meds, source)

    if conflicts:
        conflicts_col.insert_many(conflicts)

    return {
        "message": "ingested",
        "conflicts_found": len(conflicts)
    }


@app.get("/conflicts/unresolved")
def get_unresolved(clinic_id: str):
    conflicts = list(conflicts_col.find({
        "clinic_id": clinic_id,
        "resolved": False
    }))

    grouped = defaultdict(list)

    for c in conflicts:
        grouped[c["patient_id"]].append({
            "drug_name": c["drug_name"],
            "type": c["conflict_type"]
        })

    return grouped