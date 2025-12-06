import redis
import json
from src.config import settings

class ConversationMemory:
    def __init__(self, session_id: str):
        self.redis = redis.from_url(settings.REDIS_URL, decode_responses=True)
        self.key = f"chat_history:{session_id}"
        self.ttl = 3600 # Expires in 1 hour

    def add_message(self, role: str, content: str):
        """Role: 'user' or 'assistant'"""
        message = json.dumps({"role": role, "content": content})
        # Push to list (Right Push)
        self.redis.rpush(self.key, message)
        # Trim to last 10 messages (5 turns) to save context window
        self.redis.ltrim(self.key, -10, -1)
        self.redis.expire(self.key, self.ttl)

    def get_history(self) -> str:
        messages = self.redis.lrange(self.key, 0, -1)
        formatted_history = ""
        for m in messages:
            msg = json.loads(m)
            formatted_history += f"{msg['role'].upper()}: {msg['content']}\n"
        return formatted_history if formatted_history else "No previous history."