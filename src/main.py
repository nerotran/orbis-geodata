from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse

from src.config import get_settings
from src.api import nations, territories, export

settings = get_settings()

app = FastAPI(
    title=settings.api_title,
    description=settings.api_description,
    version=settings.api_version,
)

# CORS middleware for Terra and other consumers
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(nations.router, prefix="/api/nations", tags=["Nations"])
app.include_router(territories.router, prefix="/api/territories", tags=["Territories"])
app.include_router(export.router, prefix="/api/export", tags=["Export"])


@app.get("/")
def root():
    return {
        "name": settings.api_title,
        "version": settings.api_version,
        "docs": "/docs",
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/viewer", response_class=HTMLResponse, include_in_schema=False)
def viewer():
    """Local development viewer (gitignored)."""
    viewer_path = Path(__file__).parent / "static" / "viewer.html"
    if viewer_path.exists():
        return HTMLResponse(content=viewer_path.read_text())
    return HTMLResponse(content="<h1>Viewer not found</h1><p>Create src/static/viewer.html</p>")
