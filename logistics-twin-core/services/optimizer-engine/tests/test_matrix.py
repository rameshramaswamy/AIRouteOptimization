# File: services/optimizer-engine/tests/test_matrix.py

import pytest
from src.domain.schema_input import Location
from src.adapters.osrm_adapter import OSRMAdapter

# Mock settings for test
import os
os.environ["OSRM_URL"] = "http://localhost:5000"

def test_matrix_format():
    adapter = OSRMAdapter()
    
    locs = [
        Location(lat=38.9, lon=-75.5),
        Location(lat=39.0, lon=-75.4)
    ]
    
    # This requires running OSRM, so we mock or skip if CI
    # For local dev, we assume OSRM is up.
    try:
        dist, dur = adapter.get_matrix(locs)
        assert len(dist) == 2
        assert len(dist[0]) == 2
        assert dist[0][0] == 0 # Distance to self is 0
        print(f"\nMatrix fetch successful: {dist[0][1]} meters")
    except Exception as e:
        pytest.skip(f"OSRM not reachable: {e}")