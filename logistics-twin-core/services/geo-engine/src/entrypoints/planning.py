from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Any
from celery.result import AsyncResult
from src.utils.celery_utils import celery_app

router = APIRouter(prefix="/plans", tags=["Planning"])

# --- Duplicate Schemas for Validation (matches Optimizer Engine) ---
class Location(BaseModel):
    lat: float
    lon: float

class TimeWindow(BaseModel):
    start: int
    end: int

class SolverOrder(BaseModel):
    id: str
    location: Location
    weight: int
    service_duration: int = 0
    time_window: Optional[TimeWindow] = None
    penalty: Optional[int] = None

class SolverTruck(BaseModel):
    id: str
    start_location: Location
    end_location: Optional[Location] = None
    capacity: int
    shift_window: Optional[TimeWindow] = None

class OptimizationRequest(BaseModel):
    id: str
    orders: List[SolverOrder]
    trucks: List[SolverTruck]
    config: dict = {}

# --- Endpoints ---

@router.post("/optimize")
async def request_optimization(request: OptimizationRequest):
    # Enterprise Limit Check
    MAX_ORDERS = 500
    if len(request.orders) > MAX_ORDERS:
        raise HTTPException(
            status_code=400, 
            detail=f"Too many orders. Max allowed is {MAX_ORDERS}."
        )

    try:
        task = celery_app.send_task(
            "optimize_routes", 
            args=[request.model_dump()],
            queue="main-queue"
        )
        return {"status": "queued", "task_id": task.id}
    except Exception as e:
        # Log this error specifically
        raise HTTPException(status_code=500, detail="Failed to queue optimization task")

@router.get("/{task_id}")
async def get_optimization_status(task_id: str):
    """
    Check the status of the Celery task.
    """
    task_result = AsyncResult(task_id, app=celery_app)
    
    response = {
        "task_id": task_id,
        "status": task_result.status,
        "result": None
    }

    if task_result.status == 'SUCCESS':
        response["result"] = task_result.result
    elif task_result.status == 'FAILURE':
        response["result"] = str(task_result.result)
        
    return response