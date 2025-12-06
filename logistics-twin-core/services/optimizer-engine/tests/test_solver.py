# File: services/optimizer-engine/tests/test_solver.py

import pytest
from src.domain.schema_input import OptimizationRequest, SolverOrder, SolverTruck, Location, TimeWindow
from src.solvers.vrp_solver import VRPSolver

# Mock OSRM to avoid HTTP calls during Unit Test
from unittest.mock import MagicMock

def test_simple_vrp_solve():
    # 1. Setup Data
    orders = [
        SolverOrder(
            id="ord-1", 
            location=Location(lat=39.0, lon=-75.5), 
            weight=10,
            time_window=TimeWindow(start=0, end=3600)
        )
    ]
    trucks = [
        SolverTruck(
            id="trk-1", 
            start_location=Location(lat=38.9, lon=-75.4), 
            capacity=100
        )
    ]
    req = OptimizationRequest(id="test-1", orders=orders, trucks=trucks)

    # 2. Init Solver
    solver = VRPSolver(req)
    
    # 3. Mock OSRM Adapter inside the solver instance
    # Matrix: 3 locations (Order1, TruckStart, TruckEnd) -> 3x3 matrix
    # Let's assume all distances are 10 meters, times 10 seconds
    mock_matrix = [[0, 10, 10], [10, 0, 10], [10, 10, 0]]
    solver.osrm.get_matrix = MagicMock(return_value=(mock_matrix, mock_matrix))
    
    # 4. Solve
    result = solver.solve()
    
    # 5. Assertions
    assert result.status == "OPTIMAL"
    assert len(result.routes) == 1
    assert result.routes[0].truck_id == "trk-1"
    # Route should be: Start -> Order -> End
    assert len(result.routes[0].steps) >= 2 
    print("\nSolver Test Passed: Route generated successfully.")