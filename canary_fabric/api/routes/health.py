from fastapi import APIRouter

from canary_fabric import __version__

router = APIRouter()


@router.get("/health")
async def health():
    return {"status": "ok", "service": "telco-canary-fabric", "version": __version__}


@router.get("/ready")
async def ready():
    return {"ready": True}
