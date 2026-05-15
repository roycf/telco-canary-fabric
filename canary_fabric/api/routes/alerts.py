from fastapi import APIRouter, HTTPException

from canary_fabric.alerts.store import alert_store
from canary_fabric.models import SecurityAlert

router = APIRouter()


@router.get("/alerts", response_model=list[SecurityAlert])
async def list_alerts(limit: int = 100):
    return alert_store.list_recent(limit=min(limit, 500))


@router.get("/alerts/{alert_id}", response_model=SecurityAlert)
async def get_alert(alert_id: str):
    alert = alert_store.get(alert_id)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    return alert
