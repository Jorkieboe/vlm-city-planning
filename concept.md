## Problem & Audience

**The Problem**
In museum environments, Vision Language Models (VLMs) are often underutilized or easily replaced by simpler, cheaper tech like RFID readers paired with standard LLMs. If a system only needs to know *what* a visitor placed on a table, a VLM is overkill. To justify VLM use, the interaction must rely on **visual arrangement, spatial nuance, and emergent aesthetics**—elements that a discrete sensor cannot interpret. This demo establishes these VLM capabilities on-screen before moving to physical objects in later phases.

**The Audience**
*   **Museum Experience Creators:** Professionals looking for "meaningful AI" implementations that move beyond simple chatbots or image generators.
*   **Experimental Game Designers:** Developers exploring "Qualitative Mechanics" where the goal isn't just a high score, but a "vibe" or "vision" validated by AI through digital spatial layouts.
*   **Museum Visitors:** People who want to see how their creative, non-linear digital inputs (like the "feel" of a city layout) are understood by a machine.

## Core Principles

**Qualitative Spatial Reasoning**
The VLM assesses the city as a living scene rather than a data grid. It interprets the "human experience" of the digital layout—judging whether a house feels like a home or a cell based on what is visible from its windows and how close it sits to industrial hazards on the screen.

**The "Anti-RFID" Approach: Orientation Matters**
The game moves beyond simple presence-detection. Because a VLM is used, the system can understand directionality and create visual narratives within the digital canvas. It distinguishes between a digital solar panel facing the sun and one facing a wall, or a residence looking at a serene park versus one staring at the spinning blades of a wind turbine.

**The Goal: Sustainable Balance & Learning**
The primary objective is not to "win" or "lose," but to explore the nuances of urban planning. Players aim to create a sustainable city on-screen where energy production, industrial growth, and resident happiness coexist. The VLM acts as a digital mentor, helping players learn how visual arrangements and environmental buffers impact the "vibe" and viability of a community.

## Key Features

**1. Digital Building Archetypes**
*   **Houses:** The heart of the city. They consume power and provide the "Happiness" metric based on their digital surroundings and view.
*   **Factories:** Essential for the city to "thrive" through production, but they generate visual pollution that makes people less happy.
*   **Energy Tiering:** The VLM identifies two sources on a spectrum of output vs. unhappiness:
    *   *Solar:* Low output, but high happiness (must be rotated to face the sun).
    *   *Nuclear:* High output, but high unhappiness if placed near residential zones.
*   **Parks:** Non-productive digital space that provides a visual "buffer" to decrease pollution and boost happiness.

**2. Proximity & Buffer Mechanics**
*   The VLM recognizes "Buffer Zones" within the interface. A park placed on-screen between a factory and a house is interpreted as a protective barrier, maintaining happiness levels that would otherwise plummet. Conversely, proximity to a nuclear plant without a digital buffer creates immediate resident distress.

**3. Orientation & Viewports**
*   **Sun-Facing Logic:** Digital solar panels must be visually oriented toward the light source on the screen. The VLM judges the efficiency of the placement based on this rotation.
*   **The "Window View":** The VLM evaluates what a resident sees on the map. A house "looking" at a park gets a happiness bonus; a house "looking" at a factory receives a penalty.

**4. Visual Critique of Sustainability**
*   Instead of a simple score, the VLM sees the "flow" of the digital city. It judges if a residential area feels "choked" by surrounding industry or "refreshed" by open green space, teaching the player the value of thoughtful digital placement.

## User Actions & Flows

**The Educational Loop**
1.  **Placement & Orientation:** The player arranges digital blocks (Houses, Factories, Energy, Parks) on a screen-based canvas. the view is orthographics but black show door/windows direction for houses. The focus is on finding a visual balance between power needs and living quality. The player need to place two houses, a factory and one energy producer before the scan can start. If it is too low the vlm just ignores it
2.  **The "Vision Scan":** The system captures a frame of the current digital layout. The VLM is prompted to analyze the visual relationships and orientation of the on-screen structures. This is done by press a digital button to capture
3.  **Qualitative Critique (The Learning Moment):** The VLM provides a "Planning Review." Instead of a high score, it offers insights like: "Your energy output is high, but your residents are unhappy because their windows face a factory. Consider using a park as a buffer or rotating the houses."
4.  **Refinement:** The player adjusts the on-screen layout based on the VLM's advice, learning how to balance the city's conflicting needs through iterative digital placement.

**VLM Data Lifecycle**
*   **Visual Capture:** A screenshot of the digital canvas focuses on the orientation markers and spatial clusters of the buildings.
*   **Contextual Prompting:** The engine asks: "Analyze this digital city's balance. Are the houses looking at parks or factories? Are the solar panels oriented toward the sun? Is the industry properly buffered?"
*   **Subjective Feedback:** The VLM’s natural language response identifies successes and failures in sustainability, which are then used to update the city's internal "Happiness" and "Production" levels for Phase 1. the vlm responsed in a json format with a certain value changes and a natural language response

## Data & Tech Constraints

**1. The "Qualitative Authority" Protocol (State Reconciliation)**
*   **Constraint:** Avoiding fragmented "Source of Truth" when players move objects after a scan.
*   **Solution:** The system employs a "VLM-Led State." The VLM is the authoritative source for the city’s Happiness and Production levels. However, if a player moves or rotates an object post-scan, the UI bars enter a "Stale/Draft State," reverting to a neutral engine baseline. The VLM’s visual assessment only "locks in" as the truth once a new scan is performed, ensuring the "Visual Truth" and "Engine Truth" do not drift.

**2. Structured Feedback Bridge (The Quant-Qual Gap)**
*   **Constraint:** Reliably translating subjective critiques (e.g., "the city feels choked") into numerical UI bar updates.
*   **Solution:** The VLM is forced into a structured JSON output schema. Every "Vision Scan" must return two components: (1) A natural language critique for the player, and (2) a `system_impact` object containing integer deltas (e.g., `{"happiness": -15, "production": +10}`). This ensures the "vibe" is programmatically synced with the UI bars.

**3. Hierarchical Logic Flow (Resolving Circularity)**
*   **Constraint:** Justifying VLM use if the engine already "knows" object positions to unlock the scan button.
*   **Solution:** The Game Engine acts as a "Presence Manager," performing a low-cost coordinate check simply to count objects and enable the "Vision Scan" button. It does not calculate relationships. The VLM acts as the "Contextual Judge," interpreting how those objects interact. The engine knows *that* a factory exists; the VLM decides if that factory's *placement* ruins the neighborhood's aesthetic or functionality.

**4. Interpretive Conflict Resolution**
*   **Constraint:** Resolving discrepancies between numerical rotation (Engine) and visual interpretation (VLM).
*   **Solution:** The VLM’s interpretation is the "Winning Truth." If the engine records a solar panel at 180 degrees but the VLM perceives it as "facing the sun" due to its visual relationship with the Sun icon, the VLM’s qualitative bonus is applied. This prioritizes the "vibe" and visual composition over rigid mathematical coordinate checks.

**5. Asset Legibility & Anchor Points**
*   **Constraint:** Ensuring the VLM can distinguish building types and directions in a 2D screenshot.
*   **Solution:** Assets use high-contrast silhouettes and symbolic markers (e.g., cooling towers for nuclear, blue grids for solar). Each asset includes a high-visibility "Orientation Anchor" (like a bright door or arrow) and the canvas features a fixed "Sun" icon. These serve as the VLM’s frame of reference for calculating "The Window View" and solar efficiency without the engine providing coordinate math to the prompt.

**6. Memory**
* **Constraints** We need to ensure that vlm has history
* **Solution:** We can do two things. send the previous picture that is more expensive or let it write a description of the last layout. So it send with the new one.