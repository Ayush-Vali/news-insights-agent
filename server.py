from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import HTMLResponse,Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request
from pydantic import BaseModel, Field
load_dotenv()

from main import graph  # noqa: E402

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(title="News Search + AI Insights")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")


class SearchRequest(BaseModel):
    query: str = Field(..., min_length=2, max_length=300)

# to show graph
@app.get("/graph")
def show_graph():
    return Response(content=graph.get_graph().draw_mermaid_png(), media_type="image/png")

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
    )


@app.post("/analyze")
async def analyze(request: SearchRequest):
    try:
        result = await graph.ainvoke({"query": request.query.strip()})

        if result.get("error"):
            return {"error": result["error"]}

        return {"insights": result.get("insights", [])}

    except Exception as exc:
        # Keep the app responsive if an unexpected workflow error reaches the API.
        return {"error": f"Analysis failed: {exc}"}
