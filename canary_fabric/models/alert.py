from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, Field

from canary_fabric.models.canary import CanaryType
from canary_fabric.models.event import ActorType, TouchAction
from canary_fabric.models.tenant import TenantContext


class AlertSeverity(StrEnum):
    CRITICAL = "critical"
    HIGH = "high"


class ResponseHint(StrEnum):
    ISOLATE_POD = "isolate_pod"
    DISABLE_SERVICE_ACCOUNT = "disable_service_account"
    ROTATE_CREDENTIALS = "rotate_credentials"
    BLOCK_IP = "block_ip"
    QUARANTINE_NODE = "quarantine_node"
    PAUSE_CI_TOKEN = "pause_ci_token"
    ESCALATE_TELCO_OPS = "escalate_telco_ops"


class SecurityAlert(BaseModel):
    """High-confidence SOC alert with full tenant and infrastructure context."""

    alert_id: str
    generated_at: datetime
    severity: AlertSeverity = AlertSeverity.CRITICAL
    title: str
    summary: str
    confidence: float = Field(0.99, ge=0.0, le=1.0)
    canary_id: str
    canary_type: CanaryType
    tenant: TenantContext
    action: TouchAction
    actor_type: ActorType
    source_ip: str | None = None
    source_workload: str | None = None
    source_principal: str | None = None
    platform_id: str
    response_hints: list[ResponseHint] = Field(default_factory=list)
    siem_exported: bool = False
    raw_event: dict = Field(default_factory=dict)
