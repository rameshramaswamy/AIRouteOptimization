# File: services/geo-engine/src/entrypoints/api.py

from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from src.adapters.database.session import get_db, init_db
from src.adapters.database.repositories import TruckRepository
from src.adapters.routing.osrm_client import OSRMClient
from src.domain.schemas import TruckCreate, TruckResponse, RouteRequest, RouteResponse, NearbyRequest, Location

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import time
from src.entrypoints import api  # Self import to keep routes clean if moved later, or just keep as is
from src.utils.logger import logger
from fastapi.middleware.gzip import GZipMiddleware
from src.entrypoints.routers import planning  

# Import existing routes/startup logic
# (Assuming previous code is here, we wrap it)

app = FastAPI(title="Logistics Digital Twin Core")

app.add_middleware(GZipMiddleware, minimum_size=1000)
# --- Middleware: Request Logging & Timing ---
@app.middleware("http")
async def log_requests(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID", str(time.time()))
    start_time = time.time()
    
    logger.info(f"Start Request: {request.method} {request.url.path} [ID:{request_id}]")
    
    try:
        response = await call_next(request)
        process_time = (time.time() - start_time) * 1000
        logger.info(
            f"End Request: {response.status_code} "
            f"Duration: {process_time:.2f}ms [ID:{request_id}]"
        )
        return response
    except Exception as e:
        process_time = (time.time() - start_time) * 1000
        logger.error(
            f"Request Failed: {str(e)} "
            f"Duration: {process_time:.2f}ms [ID:{request_id}]"
        )
        raise e

# --- Global Exception Handler ---
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.critical(f"Unhandled Exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"message": "Internal Server Error", "details": str(exc)},
    )
osrm_client = OSRMClient()

@app.on_event("startup")
def on_startup():
    # Auto-initialize DB tables for this phase
    init_db()

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "geo-engine"}

# --- Spatial Domain ---
@app.post("/trucks", response_model=TruckResponse)
async def register_truck(truck: TruckCreate, db: AsyncSession = Depends(get_db)):
    # 1. Snap coordinate to road network for data consistency
    snapped_loc = await osrm_client.snap_to_road(truck.location)
    truck.location = snapped_loc
    
    # 2. Save to DB
    repo = TruckRepository(db)
    return await repo.create_truck(truck)

@app.post("/trucks/nearby")
def find_nearby_trucks(req: NearbyRequest, db: Session = Depends(get_db)):
    repo = TruckRepository(db)
    results = repo.get_trucks_within_range(req.location, req.radius_km)
    
    # Simple serialization for response
    response = []
    for truck in results:
        # Convert GeoAlchemy Element to python shape
        # In a real app, use a dedicated serializer
        response.append({
            "id": truck.id,
            "license_plate": truck.license_plate,
            "status": truck.status
        })
    return response

# --- Routing Domain ---
@app.post("/routes/calculate", response_model=RouteResponse)
async def calculate_travel_time(req: RouteRequest):
    try:
        result = await osrm_client.get_route(req.origin, req.destination)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
app.include_router(planning.router)