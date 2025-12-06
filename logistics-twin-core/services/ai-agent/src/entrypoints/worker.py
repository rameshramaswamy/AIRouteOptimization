from celery import Celery
from src.config import settings
from src.agents.extractor import OrderExtractor
import asyncio
import logging

logger = logging.getLogger("ai_worker")

celery_app = Celery("ai_worker", broker=settings.REDIS_URL, backend=settings.REDIS_URL)

@celery_app.task(name="extract_order_task")
def extract_order_task(text: str):
    logger.info("Starting background extraction...")
    
    # We need to run the async extractor in a sync Celery task
    extractor = OrderExtractor()
    try:
        # Run async loop
        loop = asyncio.get_event_loop()
        order = loop.run_until_complete(extractor.extract_from_text(text))
        
        logger.info(f"Extraction Successful: {order.summary}")
        return order.dict()
    except Exception as e:
        logger.error(f"Extraction Failed: {e}")
        return {"error": str(e)}