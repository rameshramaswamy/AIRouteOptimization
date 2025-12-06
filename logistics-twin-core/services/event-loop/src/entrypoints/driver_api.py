from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

router = APIRouter(prefix="/driver", tags=["Driver"])

# --- Schemas ---
class Task(BaseModel):
    id: str
    type: str  # PICKUP / DELIVERY
    address: str
    location: dict
    status: str # PENDING, COMPLETED
    planned_arrival: str

class ProofOfDelivery(BaseModel):
    task_id: str
    timestamp: datetime
    notes: Optional[str] = None

# --- Mock Database for Tasks ---
# In production, this would fetch from the Phase 1 Database
fake_tasks_db = {
    "TRK-REALTIME-01": [
        {
            "id": "ord-01",
            "type": "PICKUP",
            "address": "123 Industrial Pkwy, Wilmington, DE",
            "location": {"lat": 39.7, "lon": -75.5},
            "status": "PENDING",
            "planned_arrival": "09:00 AM"
        },
        {
            "id": "ord-02",
            "type": "DELIVERY",
            "address": "456 Market St, Philadelphia, PA",
            "location": {"lat": 39.9, "lon": -75.1},
            "status": "PENDING",
            "planned_arrival": "11:30 AM"
        }
    ]
}

@router.get("/{truck_id}/tasks", response_model=List[Task])
def get_driver_tasks(truck_id: str):
    """Returns the ordered list of stops for a specific driver."""
    tasks = fake_tasks_db.get(truck_id, [])
    return tasks

@router.post("/tasks/{task_id}/complete")
async def complete_task(task_id: str, file: UploadFile = File(None)):
    """
    Driver uploads a photo (Proof of Delivery).
    We save it and mark the task as complete.
    """
    # 1. Save File (Simulated)
    file_size = 0
    if file:
        content = await file.read()
        file_size = len(content)
        # In prod: Save to S3/MinIO
    
    # 2. Update Status (Simulated)
    # logic to find and update task in DB...
    
    print(f"✅ Driver Completed Task {task_id}. Image Size: {file_size} bytes.")
    
    return {"status": "success", "task_id": task_id, "image_received": bool(file)}