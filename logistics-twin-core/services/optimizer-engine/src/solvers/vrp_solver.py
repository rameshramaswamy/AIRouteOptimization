# File: services/optimizer-engine/src/solvers/vrp_solver.py

import logging
from typing import List, Tuple, Dict
from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp

from src.domain.schema_input import OptimizationRequest, Location
from src.domain.schema_output import OptimizationResult, VehicleRoute, RouteStep
from src.adapters.osrm_adapter import OSRMAdapter

logger = logging.getLogger(__name__)

class VRPSolver:
    def __init__(self, request: OptimizationRequest):
        self.req = request
        self.osrm = OSRMAdapter()
        self.solution = None
        self.routing = None
        self.manager = None

    def _configure_search_strategy(self, search_parameters):
        """
        Selects algorithm based on 'config.profile' in request.
        """
        profile = self.req.config.get("profile", "balanced") # default
        
        if profile == "fast":
            # Speed priority: Greedy descent, short timeout
            search_parameters.first_solution_strategy = (
                routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
            )
            search_parameters.local_search_metaheuristic = (
                routing_enums_pb2.LocalSearchMetaheuristic.GREEDY_DESCENT
            )
            search_parameters.time_limit.seconds = min(self.req.config.get("timeout", 10), 10)
            
        elif profile == "deep":
            # Quality priority: Guided Local Search, longer timeout
            search_parameters.first_solution_strategy = (
                routing_enums_pb2.FirstSolutionStrategy.PARALLEL_CHEAPEST_INSERTION
            )
            search_parameters.local_search_metaheuristic = (
                routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
            )
            search_parameters.time_limit.seconds = max(self.req.config.get("timeout", 60), 60)
            
        else: # "balanced"
            search_parameters.first_solution_strategy = (
                routing_enums_pb2.FirstSolutionStrategy.PARALLEL_CHEAPEST_INSERTION
            )
            search_parameters.local_search_metaheuristic = (
                routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
            )
            search_parameters.time_limit.seconds = self.req.config.get("timeout", 30)

    def solve(self) -> OptimizationResult:
        # 1. PRE-FLIGHT VALIDATION
        validation_error = self._validate_constraints()
        if validation_error:
            return OptimizationResult(
                request_id=self.req.id,
                status="INVALID_INPUT",
                routes=[],
                unassigned_order_ids=[],
                processing_time_ms=0,
                error_message=validation_error
            )
        # 1. Data Preparation: Flatten locations to fetch Matrix
        #    Structure: [Order_1, Order_2, ..., Truck_1_Start, Truck_2_Start, ...]
        all_locations, order_indices, truck_start_indices, truck_end_indices = self._prepare_locations()
        
        # 2. Fetch Distance/Time Matrix (Meters, Seconds)
        dist_matrix, time_matrix = self.osrm.get_matrix(all_locations)

        # 3. Create Routing Index Manager
        #    Args: num_nodes, num_vehicles, start_indices, end_indices
        self.manager = pywrapcp.RoutingIndexManager(
            len(all_locations),
            len(self.req.trucks),
            truck_start_indices,
            truck_end_indices
        )

        # 4. Create Routing Model
        self.routing = pywrapcp.RoutingModel(self.manager)

        # 5. Define Callbacks & Dimensions
        self._add_distance_dimension(dist_matrix)
        self._add_time_dimension(time_matrix)
        self._add_capacity_constraint(order_indices)
        self._allow_dropping_orders(order_indices)

        self._optimize_fleet_size()

        # 6. Configure Search Strategy (Heuristic + Metaheuristic)
        search_parameters = pywrapcp.DefaultRoutingSearchParameters()
        self._configure_search_strategy(search_parameters)
        search_parameters.first_solution_strategy = (
            routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
        )
        search_parameters.local_search_metaheuristic = (
            routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
        )
        # Timeout from config (default 30s)
        timeout_sec = self.req.config.get("timeout", 30)
        search_parameters.time_limit.seconds = timeout_sec

        # 7. Solve
        self.solution = self.routing.SolveWithParameters(search_parameters)

        # 8. Parse Output
        return self._format_solution(all_locations)

    # --- Internal Helper Methods ---

    def _prepare_locations(self) -> Tuple[List[Location], List[int], List[int], List[int]]:
        """Maps business objects to a linear list of coordinates for the matrix."""
        locations = []
        
        # Orders are 0 to N-1
        order_indices = []
        for i, order in enumerate(self.req.orders):
            locations.append(order.location)
            order_indices.append(i)

        # Trucks Start/End
        truck_start_indices = []
        truck_end_indices = []
        
        current_idx = len(locations)
        
        for truck in self.req.trucks:
            # Truck Start
            locations.append(truck.start_location)
            truck_start_indices.append(current_idx)
            current_idx += 1
            
            # Truck End (if None, assume return to start - simplified for now, or use start loc)
            # For this implementation, we assume explicit end or same as start
            end_loc = truck.end_location if truck.end_location else truck.start_location
            locations.append(end_loc)
            truck_end_indices.append(current_idx)
            current_idx += 1

        return locations, order_indices, truck_start_indices, truck_end_indices

    def _add_distance_dimension(self, matrix):
        def distance_callback(from_index, to_index):
            from_node = self.manager.IndexToNode(from_index)
            to_node = self.manager.IndexToNode(to_index)
            return matrix[from_node][to_node]

        transit_callback_index = self.routing.RegisterTransitCallback(distance_callback)
        
        # Set main cost function to minimize distance
        self.routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
        
        # Add Dimension
        self.routing.AddDimension(
            transit_callback_index,
            0,  # no slack
            1000000,  # max distance per vehicle (1000km)
            True,  # start cumul to zero
            "Distance"
        )

    def _add_time_dimension(self, matrix):
        def time_callback(from_index, to_index):
            from_node = self.manager.IndexToNode(from_index)
            to_node = self.manager.IndexToNode(to_index)
            
            # Basic travel time
            travel_time = matrix[from_node][to_node]
            
            # Add Service Time if 'from_node' is an order
            # (Note: simpler logic, usually service time is added at arrival)
            service_time = 0
            # Identify if node is an order (indices < len(orders))
            if from_node < len(self.req.orders):
                service_time = self.req.orders[from_node].service_duration
                
            return travel_time + service_time

        transit_callback_index = self.routing.RegisterTransitCallback(time_callback)
        
        # Max horizon: 24 hours (86400 seconds)
        self.routing.AddDimension(
            transit_callback_index,
            86400,  # allow large waiting time (slack) at nodes
            172800,  # max total time
            False,  # don't force start to zero (allows defined start times)
            "Time"
        )
        
        time_dimension = self.routing.GetDimensionOrDie("Time")
        
        # Add Time Windows for Orders
        for i, order in enumerate(self.req.orders):
            index = self.manager.NodeToIndex(i)
            if order.time_window:
                # OPTIMIZATION: Soft Upper Bound
                # Allow arriving up to 30 mins (1800s) late, but it costs 'penalty' points
                # This makes the solution "Feasible" instead of "Impossible"
                
                time_dimension.CumulVar(index).SetRange(
                    order.time_window.start, 
                    order.time_window.end + 1800 # Hard limit extended
                )
                
                # Penalty for being late (between 'end' and 'end + 1800')
                time_dimension.CumulVar(index).SetSoftUpperBound(
                    order.time_window.end,
                    100 # Cost per unit of time (second) over the limit
                )
        # 3. Add Truck Shift Windows (Soft Start/Hard End)
        for i, truck in enumerate(self.req.trucks):
            index = self.routing.Start(i)
            if truck.shift_window:
                time_dimension.CumulVar(index).SetRange(
                    truck.shift_window.start,
                    truck.shift_window.end
                )

    def _optimize_fleet_size(self):
        """
        Optimization: Add a fixed cost for using a vehicle.
        This forces the solver to prioritize filling one truck before starting another.
        """
        # Cost is arbitrary, but should be higher than the cost of driving a few km.
        # e.g., 5000 abstract cost units per vehicle used.
        self.routing.SetFixedCostOfAllVehicles(5000)

    def _add_capacity_constraint(self, order_indices):
        def demand_callback(from_index):
            from_node = self.manager.IndexToNode(from_index)
            if from_node < len(self.req.orders):
                return self.req.orders[from_node].weight
            return 0 # Trucks/Depots have 0 demand

        demand_callback_index = self.routing.RegisterUnaryTransitCallback(demand_callback)
        
        # Add Dimension
        self.routing.AddDimensionWithVehicleCapacity(
            demand_callback_index,
            0,  # null capacity slack
            [t.capacity for t in self.req.trucks], # Capacity per vehicle
            True, # start cumul to zero
            "Capacity"
        )

    def _allow_dropping_orders(self, order_indices):
        # Allow dropping orders with a penalty
        for i in order_indices:
            # If penalty is defined in order, use it, else default high cost
            penalty = self.req.orders[i].penalty or 1000000
            self.routing.AddDisjunction([self.manager.NodeToIndex(i)], penalty)

    def _format_solution(self, all_locations) -> OptimizationResult:
        if not self.solution:
            return OptimizationResult(
                request_id=self.req.id,
                status="NO_SOLUTION",
                routes=[],
                unassigned_order_ids=[],
                processing_time_ms=0
            )

        routes = []
        time_dim = self.routing.GetDimensionOrDie("Time")
        dist_dim = self.routing.GetDimensionOrDie("Distance")
        
        for vehicle_id in range(len(self.req.trucks)):
            index = self.routing.Start(vehicle_id)
            steps = []
            route_dist = 0
            
            while not self.routing.IsEnd(index):
                node_index = self.manager.IndexToNode(index)
                
                # Determine type and ID
                step_type = "WAYPOINT"
                ref_id = ""
                
                if node_index < len(self.req.orders):
                    step_type = "PICKUP"
                    ref_id = self.req.orders[node_index].id
                else:
                    step_type = "DEPOT_START" # Simplified
                    ref_id = self.req.trucks[vehicle_id].id

                # Get Time & Dist vars
                time_var = time_dim.CumulVar(index)
                arrival = self.solution.Min(time_var)
                
                steps.append(RouteStep(
                    order_id=ref_id,
                    type=step_type,
                    location=all_locations[node_index],
                    arrival_time=arrival,
                    departure_time=arrival, # Simplified (service time logic adds here)
                    wait_time=0,
                    distance_from_prev=0 # Calc diff from prev step logic needed in real prod
                ))
                
                previous_index = index
                index = self.solution.Value(self.routing.NextVar(index))
                route_dist += self.routing.GetArcCostForVehicle(previous_index, index, vehicle_id)

            # Add End Node
            node_index = self.manager.IndexToNode(index)
            time_var = time_dim.CumulVar(index)
            steps.append(RouteStep(
                order_id=self.req.trucks[vehicle_id].id,
                type="DEPOT_END",
                location=all_locations[node_index],
                arrival_time=self.solution.Min(time_var),
                departure_time=self.solution.Min(time_var),
                wait_time=0,
                distance_from_prev=0
            ))

            routes.append(VehicleRoute(
                truck_id=self.req.trucks[vehicle_id].id,
                steps=steps,
                total_distance_meters=route_dist,
                total_duration_seconds=steps[-1].arrival_time - steps[0].arrival_time,
                weight_load=0 # TODO: extract from Capacity dim
            ))

        return OptimizationResult(
            request_id=self.req.id,
            status="OPTIMAL", # In real OR-Tools check status enum
            routes=routes,
            unassigned_order_ids=[], # TODO: Check Dropped nodes
            processing_time_ms=0
        )