## Environment Setup

**Goal:** Establish a modern development environment using UV and LMstudio, ensuring the frontend and backend can communicate with the local VLM.

- [ ] **Backend Environment:** Initialize with UV.
  - [ ] Create project structure and initialize `uv venv` with Python 3.11.
  - [ ] Install dependencies: `fastapi`, `uvicorn`, `pydantic`, `httpx` (for LMstudio communication), and `python-multipart`.
- [ ] **Frontend Environment:** Initialize Vue.js 3.
  - [ ] Scaffold Vue 3 project using Vite.
  - [ ] Install dependencies: `konva`, `vue-konva`, `axios`, and `sass`.
- [ ] **VLM Configuration:** Set up LMstudio.
  - [ ] Download and load the `qwen2.5-vl` (or relevant qwen3.5 vision variant) model in LMstudio.
  - [ ] Enable the Local Server in LMstudio (default port 1234) and verify the `/v1/chat/completions` endpoint.
- [ ] **Testing Point 1: Connection & Inference**
  - [ ] Create a `test_vlm.py` script to send a base64 dummy image to LMstudio and log the response.
  - [ ] Verify FastAPI health-check endpoint `/api/health`.

## Database & Schema

**Goal:** Define the structured data models for city states and VLM communication to ensure "Qualitative Authority."

- [ ] **State Models:** Define Pydantic schemas for the City State.
  - [ ] Create `CityStats` model: `happiness: int`, `production: int`, `energy generation: int`, `energy consumption`, `pollution: int`, `is_stale: bool`.
  - [ ] Create `Building` model: `id`, `type`, `x`, `y`, `rotation`.
- [ ] **VLM Bridge Schema:** Define the structured JSON output expected from the VLM.
  - [ ] Create `VLMResponse` schema: `critique: str`, `happiness_delta: int`, `production_delta: int`, `energy generation_delta: int`, `energy consumption`, `pollution: int`,  `layout_description: str`.
- [ ] **Persistence:** Implement a simple JSON-based file store
  - [ ] Design a `History` log to store the `layout_description` from previous scans to provide context for the next prompt.

## API & Backend

**Goal:** Create the FastAPI endpoints to process images and interface with the VLM.

- [ ] **Image Processing:**
  - [ ] Implement an endpoint `/api/scan` that accepts a base64 image and the current building list.
  - [ ] Create a utility to save/buffer the canvas screenshot for VLM processing.
- [ ] **Prompt Engineering:**
  - [ ] Develop the "Contextual Judge" prompt: Define the rules of urban planning, the significance of orientation markers, and the sun's position.
  - [ ] Include "Memory" in the prompt by injecting the `layout_description` from the previous scan.
- [ ] **VLM Integration:**
  - [ ] Implement logic to force LMstudio/Qwen into JSON mode (via system prompt or function calling if supported).
  - [ ] Implement a parser to extract `system_impact` values and the natural language critique.

## Frontend & UI

**Goal:** Build the interactive canvas using Konva.js where users can arrange the city layout.

- [ ] **Canvas Architecture:** Implement the Konva.js Stage.
  - [ ] Create a responsive `CityCanvas.vue` component.
  - [ ] Implement asset loading for building archetypes (Houses, Factories, Solar, Nuclear, Parks).
- [ ] **Visual Language Assets:** Ensure legibility for the VLM.
  - [ ] Design high-contrast SVG/Canvas sprites with "Orientation Anchors" (e.g., a bright yellow door for houses, blue grid for solar).
  - [ ] Add a fixed "Sun" icon at the top of the canvas as a reference point.
- [ ] **Interaction Logic:**
  - [ ] Implement Drag-and-Drop for all building types.
  - [ ] Implement Rotation logic (using Konva Transformers or a custom handle).
  - [ ] Add a "Presence Check": Enable the "Vision Scan" button only when 2 houses, 1 factory, and 1 energy producer are present.
- [ ] **UI Feedback:**
  - [ ] Build the "Sustainability Dashboard" (Health/Production bars).
  - [ ] Implement the "Stale State" visual: Fade the dashboard bars when an object is moved post-scan.

## Core Logic & Actions

**Goal:** Close the loop between user placement, visual interpretation, and numerical feedback.

- [ ] **The "Vision Scan" Flow:**
  - [ ] Frontend: Capture Konva stage using `stage.toDataURL()`.
  - [ ] Backend: Forward image to LMstudio + previous city context.
  - [ ] Backend: Reconcile VLM JSON with the current session state.
- [ ] **State Reconciliation:**
  - [ ] Implement the "Winning Truth" logic: If the VLM says the solar panel is facing the sun, apply the bonus regardless of the engine's rotation degree.
  - [ ] Update frontend UI bars with `happiness` and `production` deltas.
- [ ] **The Learning Moment:**
  - [ ] Display the VLM "Planning Review" in a dedicated UI panel.
  - [ ] Highlight specific "Buffer Zone" successes or "Window View" failures in the text.
- [ ] **Testing Point 2: End-to-End Loop**
  - [ ] Place a house facing a factory -> Scan -> Verify Happiness drop.
  - [ ] Place a park in between -> Scan -> Verify Happiness recovery.

## Automation & Polish

**Goal:** Refine the user experience and ensure the VLM output is consistent.

- [ ] **UX Polishing:**
  - [ ] Add a "Scanning..." overlay with a visual pulse effect over the canvas.
  - [ ] Implement SCSS transitions for the dashboard bars.
  - [ ] Create "Vibe" alerts: Small popups when the VLM detects a specific aesthetic (e.g., "Cozy Neighborhood Found").
- [ ] **VLM Error Handling:**
  - [ ] Implement a fallback parser if the VLM returns malformed JSON.
  - [ ] Create a "Re-scan" prompt if the VLM fails to see the required objects.
- [ ] **Asset Refinement:** 
  - [ ] Adjust silhouette contrast based on initial Qwen3.5 performance tests to ensure 100% recognition of orientation markers.

## Deployment

**Goal:** Package the application for museum-style demo environments.

- [ ] **Production Build:**
  - [ ] Optimize Vue.js build using `npm run build`.
  - [ ] Set up a production-ready FastAPI server using `gunicorn` with `uvicorn` workers.
- [ ] **Documentation:**
  - [ ] Write a "Hardware Setup Guide" for LMstudio requirements (GPU/VRAM) to run Qwen3.5 smoothly.
  - [ ] Create a `README.md` detailing the "Anti-RFID" philosophy and instructions for the "Educational Loop."
- [ ] **Deployment Script:** Create a simple `.bat` or `.sh` script to launch both the backend, frontend, and check if LMstudio is reachable.