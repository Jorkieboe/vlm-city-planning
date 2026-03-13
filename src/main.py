import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List
from src.models import CityState, Building, ScanRequest
from src.store import load_state, save_state
from src.vlm_bridge import call_vlm

app = FastAPI(title="vlm-city-planning-api")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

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
    state.stats.is_stale = True
    save_state(state)
    return {"status": "updated"}

@app.post("/api/scan")
async def scan_layout(req: ScanRequest):
    state = load_state()

    # [MODIFIED] Update buildings from the scan request to ensure sync
    state.buildings = req.buildings

    # Process with VLM
    vlm_data = await call_vlm(req.image, state)

    # [MODIFIED] Reconcile "Winning Truth" - VLM overrides engine stats
    s = state.stats
    s.happiness = max(0, min(100, s.happiness + vlm_data.happiness_delta))
    s.production = max(0, min(100, s.production + vlm_data.production_delta))
    s.energy_generation = max(0, min(100, s.energy_generation + vlm_data.energy_generation_delta))
    s.energy_consumption = max(0, min(100, s.energy_consumption + vlm_data.energy_consumption_delta))
    s.pollution = max(0, min(100, s.pollution + vlm_data.pollution_delta))
    s.is_stale = False

    # Update history for memory
    state.history.append(vlm_data.layout_description)
    if len(state.history) > 5:
        state.history.pop(0)

    save_state(state)

    return {
        "stats": state.stats,
        "critique": vlm_data.critique
    }

if __name__ == "__main__":
    uvicorn.run("src.main:app", host="0.0.0.0", port=8000, reload=True)