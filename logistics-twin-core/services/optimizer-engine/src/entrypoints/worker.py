import logging
import time
from celery import Celery, Task
from src.config import settings
from src.domain.schema_input import OptimizationRequest
from src.solvers.vrp_solver import VRPSolver

# JSON Logging Setup
class JsonFormatter(logging.Formatter):
    def format(self, record):
        return f'{{"timestamp": "{self.formatTime(record)}", "level": "{record.levelname}", "message": "{record.getMessage()}"}}'

handler = logging.StreamHandler()
handler.setFormatter(JsonFormatter())
logger = logging.getLogger("optimizer_worker")
logger.setLevel(logging.INFO)
logger.addHandler(handler)

# Celery Setup with Enterprise Config
celery_app = Celery("optimizer", broker=settings.REDIS_URL, backend=settings.REDIS_URL)
celery_app.conf.update(
    task_acks_late=settings.CELERY_TASK_ACKS_LATE,
    worker_prefetch_multiplier=settings.CELERY_WORKER_PREFETCH_MULTIPLIER,
    task_reject_on_worker_lost=settings.CELERY_TASK_REJECT_ON_WORKER_LOST,
    task_serializer=settings.CELERY_TASK_SERIALIZER,
    result_serializer=settings.CELERY_RESULT_SERIALIZER,
    accept_content=settings.CELERY_ACCEPT_CONTENT,
)

class OptimizeTask(Task):
    """Custom Task class to handle global errors."""
    def on_failure(self, exc, task_id, args, kwargs, einfo):
        logger.error(f"Task {task_id} failed catastrophically: {exc}")

@celery_app.task(name="optimize_routes", base=OptimizeTask, bind=True)
def optimize_routes_task(self, payload: dict):
    start_time = time.time()
    req_id = payload.get('id', 'unknown')
    
    logger.info(f"Processing Request {req_id}")
    
    try:
        request_model = OptimizationRequest(**payload)
        
        # Solver Logic
        solver = VRPSolver(request_model)
        result = solver.solve()
        
        duration = (time.time() - start_time) * 1000
        result.processing_time_ms = duration
        
        logger.info(f"Finished Request {req_id} in {duration:.2f}ms. Status: {result.status}. Routes: {len(result.routes)}")
        
        response_data = result.model_dump()
        
        # MEMORY OPTIMIZATION: Explicit Cleanup
        del solver
        del request_model
        del result
        
        # Force Python to reclaim memory immediately
        gc.collect() 
        
        return response_data
        
    except ValueError as ve:
        # Validation Errors (Don't retry)
        logger.warning(f"Validation Error for {req_id}: {ve}")
        return {"status": "INVALID", "message": str(ve)}
        
    except Exception as e:
        # Unexpected Errors (Retry might be handled by Celery policy if configured)
        logger.error(f"Solver Crash for {req_id}: {e}", exc_info=True)
        # Re-raise to trigger Celery retry mechanism if we decide to enable it
        raise e