"""
AquaPredict FastAPI Application Entrypoint
Satellite-Assisted AI-Based Water Availability Forecasting & Geospatial Scarcity System
GNITS – NRSC Hackathon 2026
"""

import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.config.settings import settings
from app.api.endpoints import router as api_router

app = FastAPI(
    title="AquaPredict Intelligence API",
    description="Satellite-Assisted AI-Based Water Availability Forecasting and Geospatial Scarcity Assessment System (GNITS - NRSC Hackathon 2026)",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Enable CORS for local React/Vite development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API Router
app.include_router(api_router, prefix=settings.API_V1_STR)

# Mount static plots directory if available
plots_dir = os.path.join(settings.REPORTS_DIR, "plots")
if os.path.exists(plots_dir):
    app.mount("/plots", StaticFiles(directory=plots_dir), name="plots")

# Mount frontend built assets if available
frontend_dist = os.path.join(settings.BASE_DIR, "frontend", "dist")
frontend_assets = os.path.join(frontend_dist, "assets")

from fastapi.responses import FileResponse

if os.path.exists(frontend_assets):
    app.mount("/assets", StaticFiles(directory=frontend_assets), name="assets")

@app.get("/")
def serve_index():
    if os.path.exists(frontend_dist):
        return FileResponse(os.path.join(frontend_dist, "index.html"))
    return {
        "message": "Welcome to AquaPredict Intelligence API",
        "documentation": "/docs",
        "health": "/api/health",
        "study_region": "Telangana, India"
    }

@app.get("/{full_path:path}")
def serve_spa(full_path: str):
    # Pass through API or docs requests if not matched
    if full_path.startswith("api") or full_path.startswith("plots") or full_path in ["docs", "redoc", "openapi.json"]:
        return {"detail": "Endpoint not found"}
    
    file_candidate = os.path.join(frontend_dist, full_path)
    if os.path.isfile(file_candidate):
        return FileResponse(file_candidate)
        
    index_path = os.path.join(frontend_dist, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
        
    return {"detail": "Resource not found"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host=settings.HOST, port=settings.PORT, reload=True)
