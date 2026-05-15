import logging

import httpx

from canary_fabric.config import settings
from canary_fabric.models import SecurityAlert

logger = logging.getLogger(__name__)


class SiemExporter:
    """Push structured alerts to SIEM/SOAR via webhook (Splunk HEC, Sentinel, Elastic, generic)."""

    def __init__(self, webhook_url: str | None = None, token: str | None = None) -> None:
        self.webhook_url = webhook_url or settings.siem_webhook_url
        self.token = token or settings.siem_webhook_token

    async def export(self, alert: SecurityAlert) -> bool:
        if not self.webhook_url:
            logger.debug("SIEM webhook not configured; skipping export for %s", alert.alert_id)
            return False

        payload = self._to_siem_payload(alert)
        headers = {"Content-Type": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(self.webhook_url, json=payload, headers=headers)
            response.raise_for_status()
        return True

    def _to_siem_payload(self, alert: SecurityAlert) -> dict:
        t = alert.tenant
        return {
            "source": "telco-canary-fabric",
            "sourcetype": "canary:touch",
            "event": {
                "alert_id": alert.alert_id,
                "severity": alert.severity.value,
                "confidence": alert.confidence,
                "title": alert.title,
                "summary": alert.summary,
                "canary_id": alert.canary_id,
                "canary_type": alert.canary_type.value,
                "action": alert.action.value,
                "actor_type": alert.actor_type.value,
                "platform_id": alert.platform_id,
                "source_ip": alert.source_ip,
                "source_workload": alert.source_workload,
                "source_principal": alert.source_principal,
                "response_hints": [h.value for h in alert.response_hints],
                "tenant": {
                    "customer_id": t.customer_id,
                    "customer_name": t.customer_name,
                    "region": t.region,
                    "network_slice_id": t.network_slice_id,
                    "private_network_id": t.private_network_id,
                    "kubernetes_cluster": t.kubernetes_cluster,
                    "kubernetes_namespace": t.kubernetes_namespace,
                    "service_domain": t.service_domain,
                },
                "generated_at": alert.generated_at.isoformat(),
            },
        }
