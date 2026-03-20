from pymongo import MongoClient
import random

client = MongoClient("mongodb://localhost:27017/")
db = client["med_db"]
snapshots = db["snapshots"]

patients = ["p1", "p2", "p3", "p4", "p5"]
drugs = ["aspirin", "metformin", "amlodipine"]

for p in patients:
    for source in ["clinic_emr", "hospital_discharge"]:
        meds = []
        for d in drugs:
            meds.append({
                "name": d,
                "dose": random.choice(["10mg", "20mg"]),
                "status": random.choice(["active", "stopped"])
            })

        snapshots.insert_one({
            "patient_id": p,
            "clinic_id": "clinicA",
            "source": source,
            "medications": meds
        })

print("Seeded data")