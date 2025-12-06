import asyncio
import logging
import httpx
from src.config import settings
from src.domain.schemas import TelemetryPoint
from src.processor.monitor import DeviationMonitor
# Logging Setup
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("udp_ingest")

class GPSProtocol(asyncio.DatagramProtocol):
    def __init__(self):
        super().__init__()
        self.client = httpx.AsyncClient(base_url=settings.GEO_ENGINE_URL)
        self.monitor = DeviationMonitor()

    def connection_made(self, transport):
        self.transport = transport
        logger.info(f"UDP Listener started on port {settings.UDP_PORT}")

    def datagram_received(self, data, addr):
        """
        Triggered when a packet arrives.
        Format expected: "TRUCK_ID,LAT,LON,SPEED"
        Example: "trk-01,39.50,-75.50,45.0"
        """
        message = data.decode().strip()
        logger.debug(f"Received UDP from {addr}: {message}")
        
        # Offload processing to background task to keep the loop fast
        asyncio.create_task(self.process_message(message))

    async def process_message(self, message: str):
        try:
            # 1. Decode
            parts = message.split(",")
            if len(parts) < 3: return

            point = TelemetryPoint(
                truck_id=parts[0],
                latitude=float(parts[1]),
                longitude=float(parts[2]),
                speed=float(parts[3]) if len(parts) > 3 else 0.0
            )

            # 2. Forward to Geo-Engine (Visualization)
            payload = {
                "license_plate": point.truck_id,
                "location": {"latitude": point.latitude, "longitude": point.longitude},
                "status": "EN_ROUTE"
            }
            try:
                await self.client.post("/trucks", json=payload)
            except Exception:
                pass # Ignore API connection errors for UDP speed

            # 3. Check Deviation (The Event Loop)
            await self.monitor.check_route_adherence(
                point.truck_id, point.latitude, point.longitude
            )

        except Exception as e:
            logger.error(f"Processing Error: {e}")

async def start_udp_server():
    loop = asyncio.get_running_loop()
    transport, protocol = await loop.create_datagram_endpoint(
        lambda: GPSProtocol(),
        local_addr=("0.0.0.0", settings.UDP_PORT)
    )
    
    try:
        await asyncio.sleep(3600 * 24) # Run forever
    finally:
        transport.close()

if __name__ == "__main__":
    asyncio.run(start_udp_server())