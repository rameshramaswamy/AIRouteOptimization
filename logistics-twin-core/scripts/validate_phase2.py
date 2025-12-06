import random
import uuid
import httpx
import time
import json

# Config
API_URL = "http://localhost:8000/plans/optimize"
STATUS_URL = "http://localhost:8000/plans/{}"

# Area: Delaware (approx)
LAT_MIN, LAT_MAX = 38.5, 39.7
LON_MIN, LON_MAX = -75.7, -75.1

def random_loc():
    return {
        "lat": round(random.uniform(LAT_MIN, LAT_MAX), 5),
        "lon": round(random.uniform(LON_MIN, LON_MAX), 5)
    }

def generate_payload(num_orders=300, num_trucks=20):
    print(f"Generating {num_orders} orders and {num_trucks} trucks...")
    
    orders = []
    for i in range(num_orders):
        orders.append({
            "id": f"ord-{i}",
            "location": random_loc(),
            "weight": random.randint(50, 500), # kg
            "service_duration": 300, # 5 mins
            "time_window": {"start": 28800, "end": 61200} # 8am - 5pm
        })

    trucks = []
    for i in range(num_trucks):
        trucks.append({
            "id": f"trk-{i}",
            "start_location": random_loc(),
            "capacity": 10000, # 10 tons
            "shift_window": {"start": 25200, "end": 68400} # 7am - 7pm
        })

    return {
        "id": str(uuid.uuid4()),
        "orders": orders,
        "trucks": trucks,
        "config": {"timeout": 60} # Give solver 60s
    }

def run_test():
    payload = generate_payload(300, 20)
    
    print(">>> Sending Optimization Request to API...")
    try:
        resp = httpx.post(API_URL, json=payload, timeout=10.0)
        resp.raise_for_status()
        data = resp.json()
        task_id = data["task_id"]
        print(f">>> Job Queued. Task ID: {task_id}")
    except Exception as e:
        print(f"Failed to submit job: {e}")
        return

    # Poll for result
    print(">>> Waiting for Solver (Polling every 2s)...")
    start_time = time.time()
    
    while True:
        try:
            r = httpx.get(STATUS_URL.format(task_id))
            status_data = r.json()
            status = status_data["status"]
            
            elapsed = time.time() - start_time
            print(f"   [{elapsed:.1f}s] Status: {status}")
            
            if status == "SUCCESS":
                result = status_data["result"]
                print("\n>>> ✅ OPTIMIZATION COMPLETE!")
                print(f"Status: {result.get('status')}")
                print(f"Routes Created: {len(result.get('routes', []))}")
                
                # Analyze first route
                if result.get('routes'):
                    r1 = result['routes'][0]
                    print(f"Example Route ({r1['truck_id']}):")
                    print(f"  - Stops: {len(r1['steps'])}")
                    print(f"  - Dist: {r1['total_distance_meters']/1000:.2f} km")
                break
            
            if status == "FAILURE":
                print(f"\n>>> ❌ OPTIMIZATION FAILED: {status_data['result']}")
                break
            
            if elapsed > 120:
                print("\n>>> ⚠️ TIMEOUT: Worker took too long.")
                break
                
            time.sleep(2)
            
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"Polling error: {e}")
            time.sleep(2)

if __name__ == "__main__":
    run_test()