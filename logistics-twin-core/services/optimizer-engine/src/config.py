import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://redis:6379/0")
    OSRM_URL: str = os.getenv("OSRM_URL", "http://osrm-backend:5000")
    
    # Solver Constraints
    DEFAULT_TIMEOUT_SEC: int = 60
    MAX_ORDERS_PER_REQUEST: int = 1000  # Safety limit

    # Enterprise Celery Config
    CELERY_TASK_ACKS_LATE: bool = True  # Only ack after success
    CELERY_WORKER_PREFETCH_MULTIPLIER: int = 1  # One heavy task at a time per core
    CELERY_TASK_REJECT_ON_WORKER_LOST: bool = True
    CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP: bool = True
    # Add Task Serializer Config
    CELERY_TASK_SERIALIZER: str = "msgpack"
    CELERY_RESULT_SERIALIZER: str = "msgpack"
    CELERY_ACCEPT_CONTENT: list = ["msgpack", "json"] # Allow json for testing, prefer msgpack

settings = Settings()