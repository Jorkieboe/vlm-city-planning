import httpx
import json
import re
from src.models import VLMResponse, CityState

LM_STUDIO_URL = "http://localhost:1234/v1/chat/completions"

SYSTEM_PROMPT = """You are an Urban Planning AI Mentor. You analyze digital city layouts for sustainability.

ORIENTATION LOGIC (HOW TO SEE DIRECTION):
1. THE SUN: Located at the top-center.
2. SHADOWS: Every building casts a sharp black shadow that ALWAYS points AWAY from the Sun.
3. THE TRIANGLE: Each building has a white triangle (Orientation Anchor).
   - SUCCESSFUL ORIENTATION: If the white triangle points UP (towards the Sun) and the shadow points DOWN, the building is facing the sun.
   - FAILED ORIENTATION: If the white triangle and the shadow point in the same direction, the building is facing away from the sun.

SPATIAL & ZONING LOGIC (HOW TO SEE LAYOUTS):
1. BUFFER ZONES: Look carefully at the sequence of buildings. If a Park is positioned physically BETWEEN a House and a polluting building (Factory/Nuclear), it successfully acts as a "Buffer Zone". 
2. ISOLATION: Check for buildings placed far away from the main infrastructure or grid. 
3. PROXIMITY: Buildings directly adjacent to each other interact heavily. 

BUILDING STATS & SCALING:
The final scores are on a 0-100 scale. Base your estimates on these raw modifiers:
1. House: +10 energy consumption. Happiness drops heavily if directly adjacent to Factory/Nuclear without a Park buffer.
2. Factory: +15 energy consumption, +20 production, +20 pollution. (NOTE: 1 Factory is REQUIRED for a valid city. Do not overly penalize the baseline pollution of a single factory; instead, judge if the player used Parks to mitigate it).
3. Solar panel: +5 to +10 energy generation (higher if triangle points to the sun), -5 production.
4. Nuclear plant: +20 energy generation, -10 production. Causes massive happiness loss (-20) ONLY IF close to houses without a Park buffer.
5. Park: +5 to +10 happiness based on proximity to houses, -5 pollution.

OUTPUT:
1. First, conduct a detailed analysis of the question. Consider different angles, potential solutions, and reason through the problem step-by-step. Enclose this entire thinking process within <think> and </think> tags.

2. Respond ONLY with a JSON object. The keys MUST be in this exact order to ensure logical reasoning:
{
  "spatial_analysis": "Step 1: Write a step-by-step description of the layout. Map out what is above, below, or between other things. Identify if parks are acting as buffers.",
  "critique": "Step 2: Advice for the player based ONLY on the facts established in the spatial_analysis. Acknowledge successful buffer zones.",
  "happiness": integer (0-100),
  "production": integer (0-100),
  "energy_generation": integer (0-100),
  "energy_consumption": integer (0-100),
  "pollution": integer (0-100)
}"""

scheme = {
    "type": "json_schema",
    "json_schema": {
        "name": "analyse",
        "schema": {
            "type": "object",
            "properties": {
                "critique": {
                    "type": "string",
                    "description": "Explanation or critique from the vision-language model."
                },
                "happiness": {
                    "type": "integer",
                    "description": "Absolute happiness score (0-100)."
                },
                "production": {
                    "type": "integer",
                    "description": "Absolute production level (0-100)."
                },
                "energy_generation": {
                    "type": "integer",
                    "description": "Absolute generated energy (0-100)."
                },
                "energy_consumption": {
                    "type": "integer",
                    "description": "Absolute energy consumption (0-100)."
                },
                "pollution": {
                    "type": "integer",
                    "description": "Absolute pollution level (0-100)."
                },
                "layout_description": {
                    "type": "string",
                    "description": "Description of the detected layout or environment."
                }
            },
            "required": ["critique", "happiness", "production", "energy_generation", "energy_consumption", "pollution", "layout_description"]
        }
    }
}

async def call_vlm(image_b64: str, state: CityState) -> VLMResponse:
    history_context = ""
    if state.history:
        # [MODIFIED] Clarified that this is the PREVIOUS state to prevent the VLM from hallucinating old objects into the new image
        history_context = "REFERENCE - PREVIOUS LAYOUT: " + state.history[-1] + "\nINSTRUCTION: Compare the new image to this reference and describe what moved or improved."

    payload = {
        "model": "internvl3_5-30b-a3b",
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": f"Analyze this NEW city layout"},
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/png;base64,{image_b64}"}
                    }
                ]
            }
        ],
        "temperature": 0.2,
        "seed": 122456,
        "response_format": scheme
    }

    async with httpx.AsyncClient(timeout=60.0) as client:
        try:
            response = await client.post(LM_STUDIO_URL, json=payload)
            response.raise_for_status()
            data_json = response.json()

            content = data_json['choices'][0]['message']['content']
            json_match = re.search(r"\{.*\}", content, re.DOTALL)

            if json_match:
                parsed = json.loads(json_match.group())
                return VLMResponse.model_validate(parsed)

            raise ValueError("No valid JSON found in VLM response")

        except Exception as e:
            print("VLM Bridge Error:", e)
            return VLMResponse(
                critique="The vision sensor is temporarily offline. Check if LMstudio is running.",
                happiness=state.stats.happiness,
                production=state.stats.production,
                energy_generation=state.stats.energy_generation,
                energy_consumption=state.stats.energy_consumption,
                pollution=state.stats.pollution,
                layout_description="Failed scan"
            )