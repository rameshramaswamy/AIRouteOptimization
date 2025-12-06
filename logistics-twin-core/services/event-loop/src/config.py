import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://redis:6379/0")
    GEO_ENGINE_URL: str = os.getenv("GEO_ENGINE_URL", "http://geo-engine:8000")
    OPTIMIZER_URL: str = os.getenv("OPTIMIZER_URL", "http://optimizer-engine:8000") # If needed direct
    
    # Thresholds
    DEVIATION_THRESHOLD_KM: float = 5.0
    UDP_PORT: int = 5005

settings = Settings()
