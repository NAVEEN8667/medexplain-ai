"""
MedExplain AI – FastAPI Application Entry Point
Registers routes, configures CORS, and initialises the temp upload directory.
"""

import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Load environment variables before importing route modules
load_dotenv()

from routes.health import router as health_router
from routes.upload import router as upload_router
from routes.analyze import router as analyze_router

# ---------------------------------------------------------------------------
# Lifespan – startup / shutdown logic
# ---------------------------------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create temp directory on startup and clean it on shutdown."""
    temp_dir = os.getenv("TEMP_DIR", "./temp_uploads")
    os.makedirs(temp_dir, exist_ok=True)
    print(f"[MedExplain AI] Temp directory ready: {temp_dir}")
    yield
    # Optional: purge temp files on shutdown
    # shutil.rmtree(temp_dir, ignore_errors=True)

# ---------------------------------------------------------------------------
# Application factory
# ---------------------------------------------------------------------------

app = FastAPI(
    title="MedExplain AI",
    description="AI-powered medical report interpretation API",
    version="1.0.0",
    lifespan=lifespan,
)

# ---------------------------------------------------------------------------
# CORS – allow frontend dev server and production origins
# ---------------------------------------------------------------------------

raw_origins = os.getenv(
    "ALLOWED_ORIGINS", "http://localhost:5173,http://localhost:3000"
)
allowed_origins = [o.strip() for o in raw_origins.split(",")]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Route registration
# ---------------------------------------------------------------------------

app.include_router(health_router, prefix="/api", tags=["Health"])
app.include_router(upload_router, prefix="/api", tags=["Upload"])
app.include_router(analyze_router, prefix="/api", tags=["Analyze"])


from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import os

frontend_dist = os.path.join(os.path.dirname(__file__), "../frontend/dist")
if os.path.isdir(os.path.join(frontend_dist, "assets")):
    app.mount("/assets", StaticFiles(directory=os.path.join(frontend_dist, "assets")), name="assets")

@app.get("/{full_path:path}", tags=["Root"])
async def serve_spa(full_path: str):
    if full_path.startswith("api/"):
        return {"error": "Not found"}
    file_path = os.path.join(frontend_dist, full_path)
    if full_path and os.path.isfile(file_path):
        return FileResponse(file_path)
    return FileResponse(os.path.join(frontend_dist, "index.html"))
