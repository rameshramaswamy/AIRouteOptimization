from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.entrypoints import ingestion, chat

app = FastAPI(title="Logistics AI Agent")

# Enable CORS for Dashboard interaction
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict to dashboard domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ingestion.router)
app.include_router(chat.router)

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "ai-agent"}