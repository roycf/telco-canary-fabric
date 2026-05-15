# SIEM / SOAR integration

## Webhook export

Set environment variables:

```bash
CANARY_FABRIC_SIEM_WEBHOOK_URL=https://your-siem.example/hooks/canary
CANARY_FABRIC_SIEM_WEBHOOK_TOKEN=your-bearer-token
```

Every `POST /api/v1/events` triggers an async webhook POST with this structure:

```json
{
  "source": "telco-canary-fabric",
  "sourcetype": "canary:touch",
  "event": {
    "alert_id": "...",
    "severity": "critical",
    "confidence": 0.99,
    "title": "...",
    "summary": "...",
    "canary_type": "fake-cloud-key",
    "tenant": {
      "customer_id": "ent-plant-012",
      "region": "eu-west-2",
      "kubernetes_namespace": "enterprise-plant-prod"
    },
    "response_hints": ["isolate_pod", "escalate_telco_ops"]
  }
}
```

## Platform notes

| Platform | Mapping |
|----------|---------|
| **Splunk HEC** | Use HEC URL as webhook; map `event` to indexed JSON |
| **Microsoft Sentinel** | Logic App HTTP trigger → parse `tenant.customer_id` |
| **Elastic** | Ingest as `logs-canary_fabric.touch` with tenant fields as keywords |
| **Generic SOAR** | Route on `canary_type` + `tenant.kubernetes_namespace` |

## Kubernetes audit → events

Forward audit records where `objectRef.resource=secrets` and object name matches decoy labels (`canary-fabric/decoy: "true"`) to `POST /api/v1/events`. Use a small adapter (Falco, OPA gatekeeper export, or Lambda) to map audit JSON to `CanaryTouchEvent`.

## Confidence model

Alerts use fixed high confidence (~0.99) because the invariant is binary: **legitimate production NFs must never touch this resource**. This is stronger than statistical anomaly detection for post-compromise discovery.
