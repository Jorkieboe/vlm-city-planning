import json
import os
from src.models import CityState

# [LOG] Simple JSON file store to persist city state across sessions
STATE_FILE = "city_state.json"

def save_state(state: CityState):
    with open(STATE_FILE, "w") as f:
        f.write(state.model_dump_json(indent=2))

def load_state() -> CityState:
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, "r") as f:
                data = json.load(f)
                return CityState.model_validate(data)
        except Exception:
            return CityState()
    return CityState()