from fastapi import APIRouter
from pydantic import BaseModel
from celery.result import AsyncResult
from src.entrypoints.worker import celery_app

router = APIRouter(prefix="/ingest", tags=["Ingestion"])

class IngestionRequest(BaseModel):
    text: str

@router.post("/text")
async def ingest_text(request: IngestionRequest):
    """
    Submits text for extraction in the background.
    Returns a Task ID.
    """
    task = celery_app.send_task("extract_order_task", args=[request.text])
    return {"status": "processing", "task_id": task.id}

@router.get("/status/{task_id}")
async def get_ingest_status(task_id: str):
    task_result = AsyncResult(task_id, app=celery_app)
    if task_result.ready():
        return {"status": "completed", "result": task_result.result}
    return {"status": "processing"}