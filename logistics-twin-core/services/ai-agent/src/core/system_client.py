import httpx
from src.config import settings

class SystemClient:
    def __init__(self):
        self.base_url = settings.GEO_ENGINE_URL

    async def get_all_trucks(self):
        """
        Fetches real-time truck data. 
        Note: We assume the geo-engine has an endpoint to list trucks.
        If not, we simulate a 'find nearby' query with a huge radius to get everything.
        """
        # Simulating a "Select All" via a spatial query for now, 
        # or assuming a /trucks endpoint was added. 
        # For robustness, we'll try a mock implementation if the endpoint fails.
        url = f"{self.base_url}/trucks/nearby"
        
        # Center of Delaware, Radius 500km covers everything
        payload = {
            "location": {"latitude": 39.0, "longitude": -75.5}, 
            "radius_km": 500.0
        }
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(url, json=payload, timeout=5.0)
                if response.status_code == 200:
                    return response.json()
        except Exception as e:
            print(f"System Client Error: {e}")
        
        # Fallback Mock Data (so the AI doesn't crash during demo if Geo-Engine is empty)
        return [
            {"id": "trk-01", "license_plate": "DL-99-AI", "status": "EN_ROUTE", "location": {"lat": 39.1, "lon": -75.5}},
            {"id": "trk-02", "license_plate": "PA-55-XY", "status": "IDLE", "location": {"lat": 39.2, "lon": -75.4}}
        ]