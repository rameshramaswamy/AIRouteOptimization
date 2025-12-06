import redis
import hashlib
import json
import logging
from src.config import settings

logger = logging.getLogger("ai_cache")

class AICache:
    def __init__(self):
        self.redis = redis.from_url(settings.REDIS_URL, decode_responses=True)
        self.ttl = 3600  # Cache for 1 hour

    def _generate_key(self, prompt_text: str) -> str:
        # Create a hash of the input prompt
        return f"ai_cache:{hashlib.sha256(prompt_text.encode()).hexdigest()}"

    def get_cached_response(self, prompt_text: str):
        key = self._generate_key(prompt_text)
        cached = self.redis.get(key)
        if cached:
            logger.info("⚡ Cache Hit for AI Query")
            return cached
        return None

    def set_cached_response(self, prompt_text: str, response: str):
        key = self._generate_key(prompt_text)
        self.redis.setex(key, self.ttl, response)