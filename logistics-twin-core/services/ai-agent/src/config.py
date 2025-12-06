import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Pointing to the local Ollama container
    # Ollama is compatible with OpenAI client libraries
    LLM_BASE_URL: str = os.getenv("LLM_BASE_URL", "http://ollama:11434/v1")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "llama3")
    
    # Internal URLs to fetch context for RAG
    GEO_ENGINE_URL: str = os.getenv("GEO_ENGINE_URL", "http://geo-engine:8000")
    
    class Config:
        env_file = ".env"

settings = Settings()
