# File: services/optimizer-engine/src/domain/schema_input.py

from pydantic import BaseModel, Field
from typing import List, Optional

class Location(BaseModel):
    lat: float
    lon: float

class TimeWindow(BaseModel):
    start: int  # Seconds from midnight or relative 0
    end: int

class SolverOrder(BaseModel):
    id: str
    location: Location
    weight: int  # Capacity constraint
    service_duration: int = 0  # Time taken to unload (seconds)
    time_window: Optional[TimeWindow] = None 
    penalty: Optional[int] = None  # If set, order can be skipped for this cost

class SolverTruck(BaseModel):
    id: str
    start_location: Location
    end_location: Optional[Location] = None # If None, returns to start
    capacity: int
    shift_window: Optional[TimeWindow] = None
    max_distance_meters: Optional[int] = None

class OptimizationRequest(BaseModel):
    id: str
    orders: List[SolverOrder]
    trucks: List[SolverTruck]
    config: dict = Field(default_factory=dict) # e.g., timeout: 30