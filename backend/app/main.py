"""GrowthLab FastAPI application entry point."""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from . import config
from .api import (
    health,
    datasets,
    ab_testing,
    customers,
    ml,
    prediction,
    shap,
    optimizer,
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger("growthlab")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    logger.info("GrowthLab API starting up...")
    logger.info(f"Data directory: {config.DATA_DIR}")
    logger.info(f"Docs directory: {config.DOCS_DIR}")
    yield
    logger.info("GrowthLab API shutting down...")


app = FastAPI(
    title=config.API_TITLE,
    description=config.API_DESCRIPTION,
    version=config.API_VERSION,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files for SHAP visualizations
from pathlib import Path
SHAP_STATIC_DIR = Path(__file__).resolve().parents[3] / "docs" / "shap_validated"
if SHAP_STATIC_DIR.exists():
    app.mount("/static/shap", StaticFiles(directory=SHAP_STATIC_DIR), name="shap")

# Include routers
app.include_router(health.router)
app.include_router(datasets.router)
app.include_router(ab_testing.router)
app.include_router(customers.router)
app.include_router(ml.router)
app.include_router(prediction.router)
app.include_router(shap.router)
app.include_router(optimizer.router)


@app.get("/", include_in_schema=False)
async def root() -> dict[str, str]:
    """Root endpoint with API info."""
    return {
        "name": "GrowthLab API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health",
    }
