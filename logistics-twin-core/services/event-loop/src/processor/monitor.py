import logging
import httpx
from geopy.distance import geodesic
from src.config import settings
from src.entrypoints.driver_api import fake_tasks_db

logger = logging.getLogger("deviation_monitor")

class DeviationMonitor:
    def __init__(self):
        self.optimizer_url = settings.OPTIMIZER_URL
        self.threshold_km = settings.DEVIATION_THRESHOLD_KM

    async def check_route_adherence(self, truck_id: str, lat: float, lon: float):
        """
        Checks if the truck is too far from its next task.
        """
        # 1. Get Active Plan (Next Task)
        tasks = fake_tasks_db.get(truck_id)
        if not tasks:
            return # No plan, no deviation
            
        next_task = next((t for t in tasks if t["status"] == "PENDING"), None)
        if not next_task:
            return # Route complete

        # 2. Calculate Distance to Next Stop
        # Note: A real implementation compares distance to the *Polyline Path*.
        # Here, we check distance to the *Destination* as a proxy.
        task_loc = (next_task["location"]["lat"], next_task["location"]["lon"])
        truck_loc = (lat, lon)
        
        distance_to_target = geodesic(truck_loc, task_loc).km
        
        # 3. Simple Heuristic: 
        # If we are > 100km away from a local stop, or if we moved X km *further* than last check...
        # For this prototype, we just log the distance.
        # Real logic: If distance > Planned_Distance + Threshold
        
        logger.info(f"Truck {truck_id} is {distance_to_target:.2f} km from next stop ({next_task['id']}).")

        # 4. Trigger Re-Optimization if WAY off (e.g., > 150km for a local delivery)
        # (Using a large number here so we don't trigger it constantly during testing)
        if distance_to_target > 150.0:
            logger.warning(f"🚨 DEVIATION DETECTED: Truck {truck_id} is off-route!")
            await self.trigger_reoptimization(truck_id)

    async def trigger_reoptimization(self, truck_id: str):
        """
        Calls Phase 2 to calculate a new route.
        """
        logger.info(f"Triggering Optimizer for {truck_id}...")
        # In a real system, we'd POST to /plans/optimize with the new current location
        # await httpx.post(f"{self.optimizer_url}/plans/optimize", json={...})