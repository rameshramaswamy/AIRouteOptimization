# File: services/optimizer-engine/src/domain/schema_output.py

from pydantic import BaseModel
from typing import List, Optional
from src.domain.schema_input import Location

class RouteStep(BaseModel):
    order_id: str
    type: str # "PICKUP", "DEPOT_START", "DEPOT_END"
    location: Location
    arrival_time: int
    departure_time: int
    wait_time: int
    distance_from_prev: int

class VehicleRoute(BaseModel):
    truck_id: str
    steps: List[RouteStep]
    total_distance_meters: int
    total_duration_seconds: int
    weight_load: int

class OptimizationResult(BaseModel):
    request_id: str
    status: str # "OPTIMAL", "FEASIBLE", "NO_SOLUTION"
    routes: List[VehicleRoute]
    unassigned_order_ids: List[str]
    processing_time_ms: float