import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List
from src.models import CityState, Building, CityStats
from src.store import load_state, save_state

app = FastAPI(title="vlm-city-planning-api")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# [MODIFIED] State management integration
@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "version": "0.0.1"}

@app.get("/api/state", response_model=CityState)
async def get_state():
    return load_state()

@app.post("/api/buildings")
async def update_buildings(buildings: List[Building]):
    state = load_state()
    state.buildings = buildings
    # [MODIFIED] Mark stats as stale whenever layout changes
    state.stats.is_stale = True
    save_state(state)
    return {"status": "updated"}

@app.post("/api/scan")
async def scan_layout():
    # Placeholder for actual VLM integration
    # This will be developed in the next phase
    return {"status": "scanning_not_implemented"}

if __name__ == "__main__":
    uvicorn.run("src.main:app", host="0.0.0.0", port=8000, reload=True)