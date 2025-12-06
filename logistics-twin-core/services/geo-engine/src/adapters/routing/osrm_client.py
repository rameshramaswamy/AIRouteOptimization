import httpx
import json
import hashlib
from src.config import settings
from src.domain.schemas import Location, RouteResponse
from src.utils.redis import get_redis_client

class OSRMClient:
    _client = None

    @classmethod
    def get_http_client(cls):
        """Singleton pattern for HTTP connection pooling"""
        if cls._client is None:
            cls._client = httpx.AsyncClient(
                timeout=httpx.Timeout(5.0, connect=2.0),
                limits=httpx.Limits(max_keepalive_connections=20, max_connections=100)
            )
        return cls._client

    def _generate_cache_key(self, origin: Location, destination: Location) -> str:
        """Create a unique hash for the route coordinates"""
        raw = f"{origin.longitude},{origin.latitude}-{destination.longitude},{destination.latitude}"
        return f"route:{hashlib.md5(raw.encode()).hexdigest()}"

    async def get_route(self, origin: Location, destination: Location) -> RouteResponse:
        redis = await get_redis_client()
        cache_key = self._generate_cache_key(origin, destination)

        # 1. Check Cache
        cached_data = await redis.get(cache_key)
        if cached_data:
            data = json.loads(cached_data)
            return RouteResponse(**data)

        # 2. Query OSRM (if miss)
        client = self.get_http_client()
        coords = f"{origin.longitude},{origin.latitude};{destination.longitude},{destination.latitude}"
        url = f"{settings.OSRM_URL}/route/v1/driving/{coords}"
        
        try:
            response = await client.get(url, params={"overview": "false", "steps": "false"})
            response.raise_for_status()
            data = response.json()
            
            route = data["routes"][0]
            result = RouteResponse(
                distance_meters=route["distance"],
                duration_seconds=route["duration"],
                origin=origin,
                destination=destination
            )

            # 3. Write to Cache (Expire in 1 hour)
            await redis.setex(cache_key, 3600, result.model_dump_json())
            
            return result
        except Exception as e:
            # Fallback or Log
            raise e
        
    async def snap_to_road(self, location: Location) -> Location:
        """
        Adjusts a raw GPS coordinate to the nearest valid road node.
        """
        client = self.get_http_client()
        url = f"{settings.OSRM_URL}/nearest/v1/driving/{location.longitude},{location.latitude}"
        
        try:
            # number=1 means return only the single closest point
            response = await client.get(url, params={"number": 1})
            if response.status_code == 200:
                data = response.json()
                if data["code"] == "Ok" and data["waypoints"]:
                    snapped = data["waypoints"][0]["location"]
                    # OSRM returns [lon, lat]
                    return Location(longitude=snapped[0], latitude=snapped[1])
            
            # Fallback: Return original if snapping fails
            return location 
        except Exception:
            return location