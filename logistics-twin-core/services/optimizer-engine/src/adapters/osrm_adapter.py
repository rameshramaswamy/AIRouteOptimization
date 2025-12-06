import httpx
import time
import logging
import numpy as np 
from typing import List, Tuple
from src.config import settings
from src.domain.schema_input import Location

logger = logging.getLogger(__name__)

class OSRMAdapter:
    def __init__(self):
        self.base_url = settings.OSRM_URL
        # Retry config: 3 attempts, exponential backoff
        self.max_retries = 3

    def get_matrix(self, locations: List[Location]) -> Tuple[List[List[int]], List[List[int]]]:
        if not locations:
            return [], []

        coords = ";".join([f"{loc.lon},{loc.lat}" for loc in locations])
        url = f"{self.base_url}/table/v1/driving/{coords}"
        params = {"annotations": "distance,duration", "skip_waypoints": "true"}

        attempt = 0
        while attempt < self.max_retries:
            try:
                # Use a context manager for the client to ensure connection closure
                with httpx.Client(timeout=30.0) as client:
                    response = client.get(url, params=params)
                    response.raise_for_status()
                    data = response.json()

                    if data["code"] != "Ok":
                        raise ValueError(f"OSRM Logic Error: {data.get('message')}")

                    # Optimization: Vectorized parsing using NumPy
                    # Replace None (unreachable) with a very large number (infinity)
                    durations = np.array(data["durations"], dtype=float)
                    distances = np.array(data["distances"], dtype=float)
                    
                    # Fill NaNs/None with Max Int to prevent routing through unreachable nodes
                    durations[np.isnan(durations)] = 1_000_000
                    distances[np.isnan(distances)] = 1_000_000

                    # Cast to Int and return as Python lists (OR-Tools requirement)
                    return distances.astype(int).tolist(), durations.astype(int).tolist()

            except (httpx.RequestError, httpx.HTTPStatusError) as e:
                attempt += 1
                wait_time = 2 ** attempt  # 2s, 4s, 8s
                logger.warning(f"OSRM Fetch Failed (Attempt {attempt}/{self.max_retries}): {e}. Retrying in {wait_time}s...")
                time.sleep(wait_time)
                
            except Exception as e:
                # Non-recoverable error
                logger.error(f"OSRM Critical Failure: {e}")
                raise e

        raise ConnectionError(f"Failed to connect to OSRM after {self.max_retries} attempts")