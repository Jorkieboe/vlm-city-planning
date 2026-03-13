# vlm-city-planning

An AI-driven urban planning educator that uses Vision Language Models to evaluate the spatial nuance and sustainability of digital city layouts.

See [concept.md](concept.md) for a detailed breakdown of the application's features, logic, and architecture.

## Getting Started

Follow these steps to get your development environment set up and running.

### 1. Prerequisites

Based on the **Python, FastAPI, Vue.js, and LMstudio** stack, you will need the following tools installed:

- **Git:** For version control.
- **Python 3.11:** The backend runtime.
- **UV:** Fast Python package management.
- **Node.js v18+:** For the Vue.js frontend environment.
- **LMstudio:** To host the local Vision Language Model (Qwen 2.5/3.5-VL).
- **GPU (Recommended):** For acceptable VLM inference speeds.

### 2. Clone and Initialize the Repository

```bash
# Initialize a new local repository
git init
git add .
git commit -m "Initial commit from boilerplate"
```

### 3. Install Dependencies & Run

This project uses a `go.bat` script to streamline common tasks.

To install dependencies and run the application for the first time, simply execute:

```bash
go.bat
```

**What this does:**
- It uses `uv` to create a virtual environment (`.venv`) and install Python dependencies.
- It starts the FastAPI backend.
- Note: You will need to run `npm install` and `npm run dev` separately within the frontend directory (to be created) for the Vue.js interface.

### 4. VLM Configuration
1. Open **LMstudio**.
2. Search for and download a `Qwen2.5-VL` or `Qwen3.5-36b-A3B` GGUF model.
3. Start the **Local Server** on `http://localhost:1234`.
4. Ensure the Vision model is loaded into memory.

Once running:
- The FastAPI Backend will be available at `http://localhost:8000`.
- The Vue.js Frontend will be available at `http://localhost:5173`.

See the `go.bat` script for other available commands like `build` or `release`.