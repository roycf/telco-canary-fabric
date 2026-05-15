from fastapi import APIRouter, HTTPException

from canary_fabric.models import CanaryDefinition
from canary_fabric.registry import registry

router = APIRouter()


@router.get("/canaries", response_model=list[CanaryDefinition])
async def list_canaries(active_only: bool = True):
    return registry.list_all(active_only=active_only)


@router.get("/canaries/{canary_id}", response_model=CanaryDefinition)
async def get_canary(canary_id: str):
    canary = registry.get(canary_id)
    if not canary:
        raise HTTPException(status_code=404, detail="Canary not found")
    return canary


@router.post("/canaries", response_model=CanaryDefinition, status_code=201)
async def register_canary(canary: CanaryDefinition):
    return registry.register(canary)


@router.delete("/canaries/{canary_id}", status_code=204)
async def delete_canary(canary_id: str):
    if not registry.unregister(canary_id):
        raise HTTPException(status_code=404, detail="Canary not found")
