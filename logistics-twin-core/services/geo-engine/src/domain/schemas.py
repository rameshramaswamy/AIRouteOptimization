# File: services/geo-engine/src/domain/schemas.py

from pydantic import BaseModel, Field
from typing import Optional, List

# --- Shared ---
class Location(BaseModel):
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)

# --- Truck Schemas ---
class TruckCreate(BaseModel):
    license_plate: str
    location: Location

class TruckResponse(TruckCreate):
    id: int
    status: str
    
    class Config:
        from_attributes = True

# --- Routing Schemas ---
class RouteRequest(BaseModel):
    origin: Location
    destination: Location

class RouteResponse(BaseModel):
    distance_meters: float
    duration_seconds: float
    origin: Location
    destination: Location

# --- Spatial Query Schemas ---
class NearbyRequest(BaseModel):
    location: Location
    radius_km: float = 50.0