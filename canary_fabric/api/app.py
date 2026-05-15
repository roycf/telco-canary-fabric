import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI

from canary_fabric.api.routes import alerts, canaries, events, health
from canary_fabric.tenant.loader import seed_canaries_from_config

logger = logging.getLogger(__name__)

CONFIG_DIR = Path(__file__).resolve().parents[2] / "config"


@asynccontextmanager
async def lifespan(app: FastAPI):
    count = seed_canaries_from_config(CONFIG_DIR)
    logger.info("Seeded %d canaries from %s", count, CONFIG_DIR)
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title="Telco Canary Fabric",
        description=(
            "Tenant-aware canary deception control plane for cloud-native 5G platforms. "
            "Registers decoys, ingests touch events, and emits high-confidence SOC alerts."
        ),
        version="0.1.0",
        lifespan=lifespan,
    )
    app.include_router(health.router, tags=["health"])
    app.include_router(canaries.router, prefix="/api/v1", tags=["canaries"])
    app.include_router(events.router, prefix="/api/v1", tags=["events"])
    app.include_router(alerts.router, prefix="/api/v1", tags=["alerts"])
    return app


app = create_app()
