# News Search + AI Insights (FastAPI)

## Project structure

- `server.py`: FastAPI web server and `/analyze` API endpoint
- `main.py`: existing LangGraph workflow
- `nodes/`: Tavily search, article fetching, and LLM analysis nodes
- `models.py`: Pydantic models and LangGraph state
- `templates/index.html`: page markup
- `static/`: CSS and browser JavaScript

## Run locally

1. Create and activate a virtual environment.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env` and add your real Groq and Tavily API keys.
4. Start the server:

   ```bash
   uvicorn server:app --reload
   ```

5. Open `http://127.0.0.1:8000`.

Do not commit `.env` or publish API keys.

## Render deployment

- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn server:app --host 0.0.0.0 --port $PORT`
- Add `GROQ_API_KEY` and `TAVILY_API_KEY` in Render's Environment settings.

The app serves the frontend and API from one FastAPI service, so a separate React deployment is not required.
