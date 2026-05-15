from canary_fabric.detector import DetectionEngine
from canary_fabric.models import (
    ActorType,
    CanaryDefinition,
    CanaryLayer,
    CanaryTouchEvent,
    CanaryType,
    TenantContext,
    TouchAction,
)
from canary_fabric.registry import registry


def test_process_touch_generates_tenant_aware_alert():
    tenant = TenantContext(
        customer_id="ent-plant-012",
        region="eu-west-2",
        kubernetes_namespace="enterprise-plant-prod",
    )
    registry.register(
        CanaryDefinition(
            canary_id="canary-test-01",
            canary_type=CanaryType.FAKE_CLOUD_KEY,
            layer=CanaryLayer.CLOUD,
            name="test-decoy",
            tenant=tenant,
        )
    )
    event = CanaryTouchEvent(
        canary_id="canary-test-01",
        canary_type=CanaryType.FAKE_CLOUD_KEY,
        tenant=tenant,
        action=TouchAction.CREDENTIAL_USE,
        actor_type=ActorType.WORKLOAD,
        source_ip="10.0.0.1",
        source_workload="test-pod",
    )
    alert = DetectionEngine().process_touch(event)
    assert alert.confidence >= 0.99
    assert "ent-plant-012" in alert.title
    assert "enterprise-plant-prod" in alert.title
    assert alert.tenant.customer_id == "ent-plant-012"
    assert len(alert.response_hints) >= 1
