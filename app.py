from pathlib import Path
from fastapi import FastAPI, Query
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from recommender import ToolFinder

ROOT = Path(__file__).parent
finder = ToolFinder()
app = FastAPI(title="AI Tool Finder", version="0.1.0")

@app.get("/api/tools")
def catalog():
    return {"tools": finder.tools, "categories": sorted({t["category"] for t in finder.tools})}

@app.get("/api/recommend")
def recommend(q: str = Query(..., min_length=2, max_length=500),
              category: str | None = None, limit: int = Query(5, ge=1, le=10)):
    return {"results": finder.recommend(q, category or None, limit)}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/", include_in_schema=False)
def home():
    return FileResponse(ROOT / "static" / "index.html")

app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")
