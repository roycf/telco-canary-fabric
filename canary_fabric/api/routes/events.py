import uuid

from fastapi import APIRouter, HTTPException

from canary_fabric.alerts.siem import SiemExporter
from canary_fabric.alerts.store import alert_store
from canary_fabric.detector import DetectionEngine
from canary_fabric.models import CanaryTouchEvent, SecurityAlert
from canary_fabric.registry import registry

router = APIRouter()
engine = DetectionEngine()
siem = SiemExporter()


@router.post("/events", response_model=SecurityAlert, status_code=201)
async def ingest_touch_event(event: CanaryTouchEvent):
    if not event.event_id:
        event.event_id = str(uuid.uuid4())

    if not registry.get(event.canary_id):
        raise HTTPException(
            status_code=404,
            detail=f"Unknown canary_id '{event.canary_id}'. Register the canary first.",
        )

    alert = engine.process_touch(event)
    alert_store.save(alert)

    try:
        exported = await siem.export(alert)
        alert.siem_exported = exported
    except Exception:
        alert.siem_exported = False

    return alert
