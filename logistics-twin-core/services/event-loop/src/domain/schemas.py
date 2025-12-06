from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class TelemetryPoint(BaseModel):
    truck_id: str
    latitude: float
    longitude: float
    speed: Optional[float] = 0.0
    timestamp: datetime = datetime.utcnow()

class DriverStatusUpdate(BaseModel):
    truck_id: str
    status: str  # e.g., "EN_ROUTE", "AT_STOP", "ON_BREAK"
    reason: Optional[str] = None