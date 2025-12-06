from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.entrypoints import driver_api

app = FastAPI(title="Logistics Event Loop")

# CORS for Mobile App
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(driver_api.router)

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "event-loop"}