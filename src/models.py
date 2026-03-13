from pydantic import BaseModel, Field
from typing import List, Optional

class Building(BaseModel):
    id: str
    type: str # 'house', 'factory', 'solar', 'nuclear', 'park'
    x: float
    y: float
    rotation: float

class CityStats(BaseModel):
    happiness: int = 50
    production: int = 10
    energy_generation: int = 0
    energy_consumption: int = 0
    pollution: int = 0
    is_stale: bool = True

class CityState(BaseModel):
    stats: CityStats = Field(default_factory=CityStats)
    buildings: List[Building] = Field(default_factory=list)
    history: List[str] = Field(default_factory=list) # Stores layout_descriptions

class VLMResponse(BaseModel):
    critique: str
    happiness_delta: int
    production_delta: int
    energy_generation_delta: int
    energy_consumption_delta: int
    pollution_delta: int
    layout_description: str

class ScanRequest(BaseModel):
    image: str # Base64 encoded image
    buildings: List[Building]