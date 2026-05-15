import uuid
from datetime import UTC, datetime

from canary_fabric.config import settings
from canary_fabric.models import (
    ActorType,
    AlertSeverity,
    CanaryTouchEvent,
    ResponseHint,
    SecurityAlert,
)
from canary_fabric.models.event import TouchAction
from canary_fabric.registry import registry


class DetectionEngine:
    """Converts canary touch events into high-confidence, tenant-aware alerts."""

    def process_touch(self, event: CanaryTouchEvent) -> SecurityAlert:
        canary = registry.get(event.canary_id)
        tenant_label = self._tenant_label(event)
        canary_name = canary.name if canary else event.canary_id

        title = (
            f"Canary touched: {event.canary_type.value} "
            f"— {tenant_label}"
        )
        ns = event.tenant.kubernetes_namespace
        ns_part = f", namespace {ns}" if ns else ""
        workload_part = f" from {event.source_workload}" if event.source_workload else ""
        ip_part = f" ({event.source_ip})" if event.source_ip else ""
        summary = (
            f"A resource that legitimate 5G workloads must never use was accessed. "
            f"Canary '{canary_name}' ({event.canary_type.value}) in "
            f"{event.tenant.region}{ns_part} was touched via {event.action.value}"
            f"{workload_part}{ip_part}."
        )

        alert = SecurityAlert(
            alert_id=str(uuid.uuid4()),
            generated_at=datetime.now(UTC),
            severity=AlertSeverity.CRITICAL,
            title=title,
            summary=summary,
            canary_id=event.canary_id,
            canary_type=event.canary_type,
            tenant=event.tenant,
            action=event.action,
            actor_type=event.actor_type,
            source_ip=event.source_ip,
            source_workload=event.source_workload,
            source_principal=event.source_principal,
            platform_id=settings.platform_id,
            response_hints=self._response_hints(event),
            raw_event=event.model_dump(mode="json"),
        )
        return alert

    def _tenant_label(self, event: CanaryTouchEvent) -> str:
        t = event.tenant
        parts = [t.customer_id, t.region]
        if t.kubernetes_namespace:
            parts.append(t.kubernetes_namespace)
        if t.network_slice_id:
            parts.append(f"slice:{t.network_slice_id}")
        return " / ".join(parts)

    def _response_hints(self, event: CanaryTouchEvent) -> list[ResponseHint]:
        hints: list[ResponseHint] = [ResponseHint.ESCALATE_TELCO_OPS]
        if event.actor_type == ActorType.WORKLOAD:
            hints.extend([
                ResponseHint.ISOLATE_POD,
                ResponseHint.DISABLE_SERVICE_ACCOUNT,
                ResponseHint.QUARANTINE_NODE,
            ])
        if event.actor_type == ActorType.CI_CD_RUNNER:
            hints.append(ResponseHint.PAUSE_CI_TOKEN)
        if event.source_ip:
            hints.append(ResponseHint.BLOCK_IP)
        if event.action in (TouchAction.CREDENTIAL_USE, TouchAction.SECRET_READ):
            hints.append(ResponseHint.ROTATE_CREDENTIALS)
        return list(dict.fromkeys(hints))
