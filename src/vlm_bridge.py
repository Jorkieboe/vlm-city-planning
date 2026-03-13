import httpx
import json
import re
from src.models import VLMResponse, CityState

LM_STUDIO_URL = "http://localhost:1234/v1/chat/completions"

SYSTEM_PROMPT = """You are an Urban Planning AI Mentor. You analyze digital city layouts.
The image provided is a top-down view of a city grid.
REFERENCE POINTS:
- SUN: Located at the top center. Solar panels must rotate so their white 'Orientation Anchor' faces this point.
- BUILDINGS: Each has a colored base and a white 'Orientation Anchor' stripe indicating the 'Front/Window' view.
- TYPES: House (Blue), Factory (Grey), Solar (Yellow), Nuclear (Purple), Park (Green).

RULES:
1. Window View: Houses facing Parks get +Happiness. Houses facing Factories or Nuclear get -Happiness.
2. Buffer Zones: Parks between Industry and Residential mitigate pollution.
3. Solar Efficiency: Solar panels facing the Sun (upwards) generate more energy.
4. Scale: Use deltas between -30 and +30.

OUTPUT:
You MUST respond ONLY with a JSON object. No conversational text before or after.
JSON Schema:
{
  "critique": "Your natural language advice to the player.",
  "happiness_delta": integer,
  "production_delta": integer,
  "energy_generation_delta": integer,
  "energy_consumption_delta": integer,
  "pollution_delta": integer,
  "layout_description": "A brief summary of this layout for your own memory."
}"""


  

scheme = {
    "type": "json_schema",
    "json_schema": {
        "name": "anaylse",
        "schema": {
            "type": "object",
            "properties": {
                "critique": {
                    "type": "string",
                    "description": "Explanation or critique from the vision-language model."
                },
                "happiness_delta": {
                    "type": "integer",
                    "description": "Change in happiness score."
                },
                "production_delta": {
                    "type": "integer",
                    "description": "Change in production level."
                },
                "energy_generation_delta": {
                    "type": "integer",
                    "description": "Change in generated energy."
                },
                "energy_consumption_delta": {
                    "type": "integer",
                    "description": "Change in energy consumption."
                },
                "pollution_delta": {
                    "type": "integer",
                    "description": "Change in pollution level."
                },
                "layout_description": {
                    "type": "string",
                    "description": "Description of the detected layout or environment."
                }
            },
        }
    }
}

async def call_vlm(image_b64: str, state: CityState) -> VLMResponse:
    # Build history context
    history_context = ""
    if state.history:
        history_context = "Context from previous scan: " + state.history[-1]

    payload = {
        "model": "Qwen3.5-36b-A3B",
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": f"Analyze this city layout. {history_context}"},
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/png;base64,{image_b64}"}
                    }
                ]
            }
        ],
        "temperature": 0.2,
        "seed": "122456",
        "response_format": scheme
    }

    async with httpx.AsyncClient(timeout=60.0) as client:
        try:
            response = await client.post(LM_STUDIO_URL, json=payload)
            response.raise_for_status()
            content = response.json()['choices'][0]['message']['content']

            # [FIX] Robust extraction in case model returns markdown blocks
            json_match = re.search(r"\{.*\}", content, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
                return VLMResponse.model_validate(data)
            raise ValueError("No valid JSON found in VLM response")

        except Exception as e:
            print(f"VLM Bridge Error: {e}")
            return VLMResponse(
                critique="The vision sensor is temporarily offline. Check if LMstudio is running.",
                happiness_delta=0,
                production_delta=0,
                energy_generation_delta=0,
                energy_consumption_delta=0,
                pollution_delta=0,
                layout_description="Failed scan"
            )