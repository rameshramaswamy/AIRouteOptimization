# Pydantic models for Extracted Ordersfrom pydantic import BaseModel, Field
from typing import Optional

class ExtractedLocation(BaseModel):
    # LLM might extract an address string or lat/lon if explicitly provided
    address: Optional[str] = Field(description="The physical address mentioned")
    lat: Optional[float] = Field(description="Latitude if explicitly mentioned")
    lon: Optional[float] = Field(description="Longitude if explicitly mentioned")

class ExtractedOrder(BaseModel):
    summary: str = Field(description="Brief summary of the order")
    weight_kg: int = Field(description="Weight of the cargo in kg")
    pickup_location: ExtractedLocation
    delivery_location: ExtractedLocation
    pickup_time_start: Optional[str] = Field(description="Start time e.g., '08:00'")
    pickup_time_end: Optional[str] = Field(description="End time e.g., '10:00'")
    confidence_score: float = Field(description="Confidence (0-1) in extraction quality")