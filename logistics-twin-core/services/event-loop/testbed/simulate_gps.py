import socket
import time
import random

UDP_IP = "127.0.0.1"
UDP_PORT = 5005

def simulate_truck_movement(truck_id: str, start_lat: float, start_lon: float):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    
    lat, lon = start_lat, start_lon
    
    print(f"Simulating GPS for {truck_id} sending to {UDP_IP}:{UDP_PORT}")
    print("Press Ctrl+C to stop.")
    
    try:
        while True:
            # Simulate moving north-east slightly
            lat += 0.001
            lon += 0.001
            speed = random.randint(40, 60)
            
            # Packet Format: ID,LAT,LON,SPEED
            message = f"{truck_id},{lat:.5f},{lon:.5f},{speed}"
            
            sock.sendto(message.encode(), (UDP_IP, UDP_PORT))
            print(f"Sent: {message}")
            
            time.sleep(2) # Update every 2 seconds
    except KeyboardInterrupt:
        print("\nStopping simulation.")

if __name__ == "__main__":
    # Test with a truck ID that matches Phase 1 data or new one
    simulate_truck_movement("TRK-REALTIME-01", 39.0, -75.5)