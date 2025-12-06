import logging
from langchain_openai import ChatOpenAI
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from httpx import ConnectError, ReadTimeout
from src.config import settings

logger = logging.getLogger("ai_core")

class LLMFactory:
    @staticmethod
    @retry(
        retry=retry_if_exception_type((ConnectError, ReadTimeout)),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    def get_llm(temperature: float = 0.0):
        """
        Returns a configured LLM client with retry logic.
        """
        try:
            return ChatOpenAI(
                base_url=settings.LLM_BASE_URL,
                api_key="ollama",
                model=settings.LLM_MODEL,
                temperature=temperature,
                timeout=30.0, # Explicit timeout
                max_retries=1, # Let Tenacity handle retries, not LangChain
                model_kwargs={"format": "json"}
            )
        except Exception as e:
            logger.critical(f"Failed to connect to LLM Provider: {e}")
            raise e